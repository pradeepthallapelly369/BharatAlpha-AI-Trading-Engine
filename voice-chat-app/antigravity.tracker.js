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

class AntigravityTracker {
  constructor(baseDir = '/home/upc/.gemini/antigravity') {
    this.baseDir = baseDir;
    this.convDir = path.join(baseDir, 'conversations');
    this.summaryDbPath = path.join(baseDir, 'conversation_summaries.db');
  }

  /**
   * Fetches conversation titles and metadata from conversation_summaries.db
   */
  getConversationSummaries() {
    const map = new Map();
    if (!fs.existsSync(this.summaryDbPath)) return map;

    try {
      const db = new Database(this.summaryDbPath, { readonly: true, fileMustExist: true });
      const rows = db.prepare('SELECT conversation_id, title, last_modified_time, step_count FROM conversation_summaries').all();
      for (const r of rows) {
        map.set(r.conversation_id, {
          title: r.title || 'Untitled Session',
          lastModified: r.last_modified_time,
          recordedSteps: r.step_count
        });
      }
      db.close();
    } catch (e) {
      console.error('Failed reading conversation_summaries.db:', e.message);
    }
    return map;
  }

  /**
   * Reads and parses all conversation databases to get exact token utilization.
   */
  getStats() {
    if (!fs.existsSync(this.convDir)) {
      return { available: false, error: 'Antigravity directory not found' };
    }

    const summaries = this.getConversationSummaries();
    const files = fs.readdirSync(this.convDir).filter(f => f.endsWith('.db') && !f.includes('-journal'));

    let totalPrompt = 0;
    let totalCached = 0;
    let totalOutput = 0;
    let totalThinking = 0;
    let totalSteps = 0;
    const conversations = [];

    for (const file of files) {
      const dbPath = path.join(this.convDir, file);
      const cid = file.replace('.db', '');
      const meta = summaries.get(cid) || { title: cid.slice(0, 8), lastModified: null, recordedSteps: 0 };

      try {
        const db = new Database(dbPath, { readonly: true, fileMustExist: true });
        const rows = db.prepare('SELECT idx, data FROM gen_metadata ORDER BY idx').all();

        let cPrompt = 0;
        let cCached = 0;
        let cOutput = 0;
        let cThinking = 0;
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
                  cPrompt += tags[2] || 0;
                  cCached += tags[5] || 0;
                  cOutput += tags[3] || 0;
                  cThinking += tags[9] || 0;
                }
              }
            }
          }
        }
        db.close();

        const cTotalPrompt = cPrompt + cCached;
        const cTotalTokens = cTotalPrompt + cOutput;

        conversations.push({
          conversationId: cid,
          title: meta.title,
          lastModified: meta.lastModified,
          steps: rows.length,
          model: model.replace('-control', ''),
          promptTokens: cTotalPrompt,
          cachedTokens: cCached,
          uncachedTokens: cPrompt,
          outputTokens: cOutput,
          thinkingTokens: cThinking,
          totalTokens: cTotalTokens
        });

        totalPrompt += cTotalPrompt;
        totalCached += cCached;
        totalOutput += cOutput;
        totalThinking += cThinking;
        totalSteps += rows.length;
      } catch (err) {
        console.error(`Error reading Antigravity DB ${file}:`, err.message);
      }
    }

    // Sort by lastModified desc or totalTokens desc
    conversations.sort((a, b) => (b.totalTokens || 0) - (a.totalTokens || 0));

    return {
      available: true,
      source: 'Antigravity Local Telemetry (SQLite)',
      totalSteps,
      totalTokens: totalPrompt + totalOutput,
      totalPromptTokens: totalPrompt,
      totalCachedTokens: totalCached,
      totalUncachedTokens: totalPrompt - totalCached,
      totalOutputTokens: totalOutput,
      totalThinkingTokens: totalThinking,
      conversations
    };
  }
}

module.exports = new AntigravityTracker();
