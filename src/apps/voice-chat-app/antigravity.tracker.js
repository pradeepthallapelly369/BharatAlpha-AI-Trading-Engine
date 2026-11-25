const Database = require('better-sqlite3');
const fs = require('fs');
const path = require('path');

/**
 * Lightweight Protobuf Decoder for Antigravity gen_metadata blobs.
 * Wire types: 0 (varint), 1 (64-bit), 2 (length-delimited), 5 (32-bit).
 */
function parseProto(buf) {
  let pos = 0;
  const fields = [];
  while (pos < buf.length) {
    let key = 0;
    let shift = 0;
    while (true) {
      if (pos >= buf.length) return fields;
      const b = buf[pos++];
      key |= (b & 0x7f) << shift;
      shift += 7;
      if (!(b & 0x80)) break;
    }
    const fieldNum = key >> 3;
    const wireType = key & 0x7;

    if (wireType === 0) { // Varint
      let val = 0n;
      let s = 0n;
      while (true) {
        if (pos >= buf.length) break;
        const b = BigInt(buf[pos++]);
        val |= (b & 0x7fn) << s;
        s += 7n;
        if (!(b & 0x80n)) break;
      }
      fields.push({ fieldNum, wireType: 'varint', val: Number(val) });
    } else if (wireType === 2) { // Length-delimited (string / sub-message)
      let len = 0;
      let s = 0;
      while (true) {
        if (pos >= buf.length) break;
        const b = buf[pos++];
        len |= (b & 0x7f) << s;
        s += 7;
        if (!(b & 0x80)) break;
      }
      const sub = buf.subarray(pos, pos + len);
      pos += len;
      fields.push({ fieldNum, wireType: 'bytes', val: sub });
    } else if (wireType === 1) { // 64-bit
      pos += 8;
    } else if (wireType === 5) { // 32-bit
      pos += 4;
    } else {
      break;
    }
  }
  return fields;
}

/**
 * Extracts clean user request / prompt from transcript.jsonl
 */
function extractPromptFromTranscript(brainDir, cid) {
  const tPath = path.join(brainDir, cid, '.system_generated', 'logs', 'transcript.jsonl');
  if (!fs.existsSync(tPath)) return null;

  try {
    const content = fs.readFileSync(tPath, 'utf-8');
    const lines = content.split('\n');
    for (const line of lines) {
      if (!line.trim()) continue;
      const obj = JSON.parse(line);
      if (obj.type === 'USER_INPUT' && obj.content) {
        const match = obj.content.match(/<USER_REQUEST>([\s\S]*?)<\/USER_REQUEST>/);
        const raw = match ? match[1].trim() : obj.content.trim();
        const clean = raw.replace(/[#*`_]/g, '').replace(/\s+/g, ' ').trim();
        if (clean.length > 0) {
          return {
            title: clean.length > 75 ? clean.slice(0, 72) + '...' : clean,
            createdAt: obj.created_at || null
          };
        }
      }
    }
  } catch (e) {
    // ignore parse error and fall back
  }
  return null;
}

class AntigravityTracker {
  constructor(candidateDirs = null) {
    this.candidateDirs = candidateDirs || [
      process.env.ANTIGRAVITY_IDE_DIR || '/home/upc/.gemini/antigravity-ide',
      process.env.ANTIGRAVITY_HOME || '/home/upc/.gemini/antigravity'
    ];
    this.cache = null;
    this.lastCacheTime = 0;
    this.cacheTTL = 30000; // 30 seconds in-memory cache
  }

  /**
   * Reads conversation titles and metadata from all available conversation_summaries.db
   */
  getConversationSummaries() {
    const map = new Map();
    for (const baseDir of this.candidateDirs) {
      const summaryDbPath = path.join(baseDir, 'conversation_summaries.db');
      if (!fs.existsSync(summaryDbPath)) continue;

      try {
        const db = new Database(summaryDbPath, { readonly: true, fileMustExist: true });
        const rows = db.prepare('SELECT conversation_id, title, last_modified_time, step_count FROM conversation_summaries').all();
        for (const r of rows) {
          if (r.title && r.title.trim() && !map.has(r.conversation_id)) {
            map.set(r.conversation_id, {
              title: r.title.trim(),
              lastModified: r.last_modified_time,
              recordedSteps: r.step_count
            });
          }
        }
        db.close();
      } catch (e) {
        // Continue to other databases
      }
    }
    return map;
  }

  /**
   * Scans all conversation databases and extracts exact token utilization metrics.
   */
  getStats(forceRefresh = false) {
    const now = Date.now();
    if (!forceRefresh && this.cache && (now - this.lastCacheTime < this.cacheTTL)) {
      return this.cache;
    }

    const summaries = this.getConversationSummaries();
    const convMap = new Map();
    const activeSources = [];

    for (const baseDir of this.candidateDirs) {
      const convDir = path.join(baseDir, 'conversations');
      const brainDir = path.join(baseDir, 'brain');
      if (!fs.existsSync(convDir)) continue;

      activeSources.push(convDir);

      let files = [];
      try {
        files = fs.readdirSync(convDir).filter(f => f.endsWith('.db') && !f.includes('-journal'));
      } catch (e) {
        continue;
      }

      for (const file of files) {
        const dbPath = path.join(convDir, file);
        const cid = file.replace('.db', '');

        try {
          const stat = fs.statSync(dbPath);
          const db = new Database(dbPath, { readonly: true, fileMustExist: true });
          const rows = db.prepare('SELECT idx, data FROM gen_metadata ORDER BY idx').all();

          let cPrompt = 0;
          let cCached = 0;
          let cOutput = 0;
          let cThinking = 0;
          let maxStepContext = 0;
          let model = 'gemini-3.8-flash';

          for (const row of rows) {
            const top = parseProto(row.data);
            for (const f of top) {
              if (f.fieldNum === 1 && f.wireType === 'bytes') {
                const sub = parseProto(f.val);
                for (const sf of sub) {
                  if (sf.fieldNum === 19 && sf.wireType === 'bytes') {
                    const mName = sf.val.toString('utf-8');
                    if (mName) model = mName;
                  } else if (sf.fieldNum === 4 && sf.wireType === 'bytes') {
                    const s4 = parseProto(sf.val);
                    const tags = {};
                    for (const item of s4) {
                      if (item.wireType === 'varint') tags[item.fieldNum] = item.val;
                    }
                    const uncached = tags[2] || 0;
                    const cached = tags[5] || 0;
                    const output = tags[3] || 0;
                    const thinking = tags[9] || 0;

                    const stepContext = uncached + cached;
                    if (stepContext > maxStepContext) maxStepContext = stepContext;

                    cPrompt += uncached;
                    cCached += cached;
                    cOutput += output;
                    cThinking += thinking;
                  }
                }
              }
            }
          }
          db.close();

          // Deduplicate if session exists in multiple directories: pick version with more steps
          const existing = convMap.get(cid);
          if (existing && existing.steps >= rows.length) {
            continue;
          }

          // Extract human-friendly title
          let title = null;
          let createdAt = null;

          // 1. Try transcript for full user prompt
          const transcriptData = extractPromptFromTranscript(brainDir, cid);
          if (transcriptData && transcriptData.title) {
            title = transcriptData.title;
            createdAt = transcriptData.createdAt;
          }

          // 2. Try summaries DB
          if (!title && summaries.has(cid)) {
            title = summaries.get(cid).title;
          }

          // 3. Fallback
          if (!title) {
            title = `Session ${cid.slice(0, 8)}`;
          }

          const lastModified = summaries.has(cid) && summaries.get(cid).lastModified
            ? summaries.get(cid).lastModified
            : stat.mtime.toISOString();

          const cTotalPrompt = cPrompt + cCached;
          const cTotalTokens = cTotalPrompt + cOutput;
          const netFreshTokens = cPrompt + cOutput;
          const sessionCacheHitRate = cTotalPrompt > 0 ? Number(((cCached / cTotalPrompt) * 100).toFixed(2)) : 0;

          convMap.set(cid, {
            conversationId: cid,
            title,
            createdAt: createdAt || lastModified,
            lastModified,
            steps: rows.length,
            model: model.replace('-control', ''),
            peakContextTokens: maxStepContext,
            netFreshTokens,
            promptTokens: cTotalPrompt,
            cachedTokens: cCached,
            uncachedTokens: cPrompt,
            outputTokens: cOutput,
            thinkingTokens: cThinking,
            totalTokens: cTotalTokens,
            cacheHitRate: sessionCacheHitRate,
            sourceDir: baseDir
          });
        } catch (err) {
          // Skip unreadable or corrupted DB
        }
      }
    }

    if (convMap.size === 0) {
      return { available: false, error: 'No Antigravity conversations found in candidate locations' };
    }

    const conversations = Array.from(convMap.values());
    // Sort by lastModified desc by default
    conversations.sort((a, b) => new Date(b.lastModified) - new Date(a.lastModified));

    let totalPrompt = 0;
    let totalCached = 0;
    let totalOutput = 0;
    let totalThinking = 0;
    let totalSteps = 0;
    let totalPeakContext = 0;

    for (const c of conversations) {
      totalPrompt += c.promptTokens;
      totalCached += c.cachedTokens;
      totalOutput += c.outputTokens;
      totalThinking += c.thinkingTokens;
      totalSteps += c.steps;
      totalPeakContext += c.peakContextTokens;
    }

    const totalWireTokens = totalPrompt + totalOutput;
    const totalUncached = totalPrompt - totalCached;
    const totalNetFreshTokens = totalUncached + totalOutput;
    const cacheHitRate = totalPrompt > 0 ? Number(((totalCached / totalPrompt) * 100).toFixed(2)) : 0;

    // 24-Hour Scope Calculation
    const nowUtc = Date.now();
    const cutoff24h = nowUtc - (24 * 60 * 60 * 1000);
    const todayConvs = conversations.filter(c => {
      try {
        const t = new Date(c.lastModified).getTime();
        return t >= cutoff24h;
      } catch (e) {
        return false;
      }
    });

    let todayPrompt = 0, todayCached = 0, todayOutput = 0, todayThinking = 0, todaySteps = 0, todayPeakContext = 0;
    for (const c of todayConvs) {
      todayPrompt += c.promptTokens;
      todayCached += c.cachedTokens;
      todayOutput += c.outputTokens;
      todayThinking += c.thinkingTokens;
      todaySteps += c.steps;
      todayPeakContext += c.peakContextTokens;
    }
    const todayWireTokens = todayPrompt + todayOutput;
    const todayUncached = todayPrompt - todayCached;
    const todayNetFreshTokens = todayUncached + todayOutput;
    const todayCacheHitRate = todayPrompt > 0 ? Number(((todayCached / todayPrompt) * 100).toFixed(2)) : 0;

    const todayStats = {
      sessions: todayConvs.length,
      steps: todaySteps,
      totalTokens: todayWireTokens,
      totalWireTokens: todayWireTokens,
      totalNetFreshTokens: todayNetFreshTokens,
      totalCachedTokens: todayCached,
      totalUncachedTokens: todayUncached,
      totalOutputTokens: todayOutput,
      totalThinkingTokens: todayThinking,
      totalPeakContext: todayPeakContext,
      cacheHitRate: todayCacheHitRate
    };

    const activeSession = conversations.length > 0 ? conversations[0] : null;

    this.cache = {
      available: true,
      source: 'Antigravity IDE & CLI SQLite Telemetry',
      activeSources,
      totalSessions: conversations.length,
      totalSteps,
      // Cumulative Wire traffic across all multi-turn API calls:
      totalTokens: totalWireTokens,
      totalWireTokens,
      // Net Fresh Tokens actually processed and generated:
      totalNetFreshTokens,
      totalPeakContext,
      totalPromptTokens: totalPrompt,
      totalCachedTokens: totalCached,
      totalUncachedTokens: totalUncached,
      totalOutputTokens: totalOutput,
      totalThinkingTokens: totalThinking,
      cacheHitRate,
      today: todayStats,
      activeSession,
      conversations
    };
    this.lastCacheTime = now;

    return this.cache;
  }
}

module.exports = new AntigravityTracker();
