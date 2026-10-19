// Error guardrails
process.on("uncaughtException", (err) => console.error("Uncaught Exception:", err));
process.on("unhandledRejection", (reason, p) => console.error("Unhandled Rejection:", reason));

const express = require('express');
const cors = require('cors');
const path = require('path');
const { execSync } = require('child_process');
require('dotenv').config();

const UsageDB = require('./usage.db');
const AntigravityTracker = require('./antigravity.tracker');

const app = express();
const PORT = process.env.PORT || 3030;
const OLLAMA_HOST = process.env.OLLAMA_HOST || 'http://127.0.0.1:11434';
const CLOUD_GATEWAY_URL = process.env.CLOUD_GATEWAY_URL || 'http://localhost:8008/v1/chat/completions';
const OMNIROUTE_URL = process.env.OMNIROUTE_URL || 'http://127.0.0.1:20128/api/v1/chat/completions';

app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

function getValidServerKey() {
  const k = process.env.GEMINI_API_KEY;
  if (!k || typeof k !== 'string') return null;
  const trimmed = k.trim();
  if (trimmed.length < 10 || trimmed.includes('your_gemini_api_key')) return null;
  return trimmed;
}

// Live system telemetry helper
function getLiveSystemContext(userMsg) {
  const lower = userMsg.toLowerCase();
  if (lower.includes('health') || lower.includes('disk') || lower.includes('ram') || lower.includes('memory') || lower.includes('uptime') || lower.includes('load') || lower.includes('status')) {
    try {
      const out = execSync(
        '/home/upc/every_thing_claude/local_telegram_agent/venv/bin/python -c "import sys; sys.path.insert(0, \'/home/upc/every_thing_claude/master_agent\'); from tools import get_system_health; print(get_system_health())"',
        { timeout: 4000, encoding: 'utf-8' }
      );
      return '\n[LIVE SYSTEM TELEMETRY]:\n' + out;
    } catch (e) {
      return '';
    }
  }
  if (lower.includes('service') || lower.includes('daemon') || lower.includes('running')) {
    try {
      const out = execSync(
        '/home/upc/every_thing_claude/local_telegram_agent/venv/bin/python -c "import sys; sys.path.insert(0, \'/home/upc/every_thing_claude/master_agent\'); from tools import list_running_services; print(list_running_services())"',
        { timeout: 4000, encoding: 'utf-8' }
      );
      return '\n[ACTIVE SERVICES]:\n' + out;
    } catch (e) {
      return '';
    }
  }
  return '';
}

// Check available local Ollama models
async function getOllamaModels() {
  try {
    const res = await fetch(`${OLLAMA_HOST}/api/tags`);
    if (res.ok) {
      const data = await res.json();
      return (data.models || []).map(m => m.name);
    }
  } catch (e) {
    // Ollama not responding
  }
  return [];
}

// Cloud Model Catalog
const CLOUD_CATALOG = [
  { id: 'claude-sonnet', name: 'Claude Sonnet 4.6 (Anthropic)', provider: 'cloud', speed: 'Smart & Fast' },
  { id: 'claude-haiku', name: 'Claude Haiku 4.5 (Anthropic)', provider: 'cloud', speed: 'Ultra-Fast' },
  { id: 'claude-opus', name: 'Claude Opus 4.8 (Anthropic)', provider: 'cloud', speed: 'Deep Reasoning' },
  { id: 'claude-fable-5', name: 'Claude Fable 5 (Anthropic)', provider: 'cloud', speed: 'Mythos-Class Frontier' },
  { id: 'claude-fable-5.1', name: 'Claude Fable 5.1 (Anthropic)', provider: 'cloud', speed: 'Mythos-Class Frontier' },
  { id: 'gpt-4o', name: 'OpenAI GPT-4o', provider: 'cloud', speed: 'Flagship' },
  { id: 'gpt-4o-mini', name: 'OpenAI GPT-4o Mini', provider: 'cloud', speed: 'Fast' },
  { id: 'gpt-6-astra', name: 'ChatGPT Astra (GPT-6 Astra)', provider: 'cloud', speed: 'Reasoning Flagship' },
  { id: 'grok-4.6', name: 'xAI Grok 4.6', provider: 'cloud', speed: 'Real-time' },
  { id: 'gemini-2.5-flash', name: 'Google Gemini 2.5 Flash', provider: 'gemini', speed: 'Ultra-Fast Voice' },
  { id: 'gemini-2.5-pro', name: 'Google Gemini 2.5 Pro', provider: 'gemini', speed: 'Deep Multimodal' }
];

// Configuration status endpoint
app.get('/api/config', async (req, res) => {
  const serverKey = getValidServerKey();
  const ollamaModels = await getOllamaModels();
  
  res.json({
    hasServerKey: Boolean(serverKey),
    ollamaAvailable: ollamaModels.length > 0,
    ollamaModels: ollamaModels,
    cloudModels: CLOUD_CATALOG,
    defaultModel: ollamaModels.includes('llama3.2:latest') ? 'llama3.2:latest' : (ollamaModels[0] || 'llama3.2:latest'),
    defaultProvider: 'ollama'
  });
});

// --- Usage tracking helpers ---
// Extracts token counts from upstream responses.
// Returns { promptTokens, completionTokens, totalTokens, reported, source }
// - reported = true ONLY if both promptTokens and completionTokens were provided by upstream
// - If upstream omits usage, returns null values with reported=false (never invents numbers)
function extractUsage(data, provider, model) {
  if (!data || typeof data !== 'object') {
    return { promptTokens: null, completionTokens: null, totalTokens: null, reported: false, source: provider };
  }

  let promptTokens = null;
  let completionTokens = null;
  let totalTokens = null;
  let source = provider;

  // OpenAI-style responses (cloud gateway, OmniRoute)
  if (data.usage && typeof data.usage === 'object') {
    promptTokens = typeof data.usage.prompt_tokens === 'number' ? data.usage.prompt_tokens : null;
    completionTokens = typeof data.usage.completion_tokens === 'number' ? data.usage.completion_tokens : null;
    totalTokens = typeof data.usage.total_tokens === 'number' ? data.usage.total_tokens : null;
    source = provider;
  }

  // Ollama response
  if (data.prompt_eval_count !== undefined && typeof data.prompt_eval_count === 'number') {
    promptTokens = data.prompt_eval_count;
    source = 'ollama';
  }
  if (data.eval_count !== undefined && typeof data.eval_count === 'number') {
    completionTokens = data.eval_count;
    source = 'ollama';
  }

  // Gemini response
  if (data.usageMetadata && typeof data.usageMetadata === 'object') {
    promptTokens = typeof data.usageMetadata.promptTokenCount === 'number' ? data.usageMetadata.promptTokenCount : null;
    completionTokens = typeof data.usageMetadata.candidatesTokenCount === 'number' ? data.usageMetadata.candidatesTokenCount : null;
    totalTokens = typeof data.usageMetadata.totalTokenCount === 'number' ? data.usageMetadata.totalTokenCount : null;
    source = 'gemini';
  }

  // Determine if reported: both prompt and completion must be present
  const reported = promptTokens !== null && completionTokens !== null;

  return { promptTokens, completionTokens, totalTokens, reported, source };
}

function recordUsage(provider, model, usageData) {
  if (!provider || !model) return;
  try {
    UsageDB.record({
      provider,
      model,
      promptTokens: usageData.promptTokens,
      completionTokens: usageData.completionTokens,
      totalTokens: usageData.totalTokens,
      reported: usageData.reported,
      source: usageData.source || provider
    });
  } catch (err) {
    console.error('Failed to record usage:', err);
  }
}

// Clean text for speech synthesis
function cleanForSpeech(raw) {
  return raw
    .replace(/<think>[\s\S]*?<\/think>/gi, '') // Strip reasoning tags
    .replace(/[*_~`#]/g, '')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
}

// Chat endpoint supporting Local Ollama, Cloud Gateways (Claude/GPT/Grok/Astra), and Gemini
app.post('/api/chat', async (req, res) => {
  try {
    const { 
      message, 
      history = [], 
      provider = 'auto', 
      apiKey: clientApiKey, 
      model: requestedModel = 'llama3.2:latest', 
      persona = 'helpful' 
    } = req.body;

    if (!message || typeof message !== 'string' || message.trim().length === 0) {
      return res.status(400).json({ error: 'Message cannot be empty.' });
    }

    const clientKey = clientApiKey && typeof clientApiKey === 'string' ? clientApiKey.trim() : null;
    const geminiKey = clientKey || getValidServerKey();
    
    // Check if Ollama is available
    const ollamaModels = await getOllamaModels();
    const isOllamaUsable = ollamaModels.length > 0;

    // Detect provider based on model selection
    let activeProvider = provider;
    if (activeProvider === 'auto') {
      if (requestedModel.startsWith('gemini-')) {
        activeProvider = 'gemini';
      } else if (CLOUD_CATALOG.some(c => c.id === requestedModel)) {
        activeProvider = 'cloud';
      } else {
        activeProvider = 'ollama';
      }
    }

    // Persona instructions optimized for voice speech output
    const personaInstructions = {
      helpful: 'You are Aura, an intelligent and friendly voice AI assistant. Keep responses natural, conversational, and direct (1 to 3 short sentences by default). Never output markdown formatting, asterisks, bullet points, headers, or emojis, because your response will be read aloud.',
      concise: 'You are Aura, an ultra-concise voice assistant. Answer in 1 to 2 direct, clear, spoken sentences without preamble or formatting.',
      casual: 'You are Aura, a warm, enthusiastic voice companion. Talk casually like a good friend on a voice call.',
      technical: 'You are Aura, a sharp technical software engineer. Provide accurate, clear spoken explanations without unnecessary fluff.'
    };
    
    const liveContext = getLiveSystemContext(message);
    const systemInstruction = (personaInstructions[persona] || personaInstructions.helpful) + liveContext;

    // --- Provider 1: Cloud Models (Claude / GPT / Grok / Astra via FastAPI Gateway / OmniRoute) ---
    if (activeProvider === 'cloud') {
      try {
        const messages = [{ role: 'system', content: systemInstruction }];
        if (Array.isArray(history)) {
          for (const turn of history.slice(-8)) {
            if (turn.role && turn.text) {
              messages.push({
                role: turn.role === 'user' ? 'user' : 'assistant',
                content: turn.text
              });
            }
          }
        }
        messages.push({ role: 'user', content: message });

        const cloudRes = await fetch(CLOUD_GATEWAY_URL, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA'
          },
          body: JSON.stringify({
            model: requestedModel,
            messages: messages,
            max_tokens: 250
          })
        });

        const cloudData = await cloudRes.json();
        
        if (cloudRes.ok && cloudData.choices?.[0]?.message?.content) {
          const raw = cloudData.choices[0].message.content;

          // Record usage from cloud gateway response
          const usage = extractUsage(cloudData, 'cloud', requestedModel);
          recordUsage('cloud', requestedModel, usage);

          return res.json({
            success: true,
            reply: cleanForSpeech(raw),
            model: requestedModel,
            provider: 'cloud'
          });
        }

        // If cloud returns 429 or cooldown, failover gracefully to local model
        if (cloudData.error && cloudData.error.code === 'model_cooldown') {
          console.log(`Cloud model ${requestedModel} is on cooldown. Failing over to local Ollama...`);
          if (isOllamaUsable) {
            const fallbackModel = ollamaModels.includes('llama3.2:latest') ? 'llama3.2:latest' : ollamaModels[0];
            const fallbackRes = await fetch(`${OLLAMA_HOST}/api/chat`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                model: fallbackModel,
                messages: [{ role: 'system', content: systemInstruction }, { role: 'user', content: message }],
                stream: false,
                options: { temperature: 0.7, num_predict: 150 }
              })
            });
            const fallbackData = await fallbackRes.json();
            const reply = cleanForSpeech(fallbackData.message?.content || "I'm sorry, I couldn't generate a response.");
            return res.json({
              success: true,
              reply: `Cloud gateway is currently cooling down on the free tier. Answering via Local Llama: ${reply}`,
              model: fallbackModel,
              provider: 'ollama (Auto-failover)'
            });
          }
        }

        return res.status(cloudRes.status || 500).json({ error: cloudData.error?.message || 'Cloud provider error' });

      } catch (cloudErr) {
        console.warn('Cloud gateway unreachable, attempting local fallback:', cloudErr.message);
        activeProvider = 'ollama'; // Fallback
      }
    }

    // --- Provider 2: Google Gemini (Cloud API) ---
    if (activeProvider === 'gemini') {
      if (!geminiKey) {
        return res.status(401).json({
          error: 'No Gemini API key provided. Add your key in Settings or choose a Local Ollama model.'
        });
      }

      const model = requestedModel.startsWith('gemini-') ? requestedModel : 'gemini-2.5-flash';
      const contents = [];

      if (Array.isArray(history)) {
        for (const turn of history.slice(-8)) {
          if (turn.role && turn.text) {
            contents.push({
              role: turn.role === 'user' ? 'user' : 'model',
              parts: [{ text: turn.text }]
            });
          }
        }
      }

      contents.push({ role: 'user', parts: [{ text: message }] });

      const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(geminiKey)}`;

      const geminiResponse = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          system_instruction: { parts: [{ text: systemInstruction }] },
          contents: contents,
          generationConfig: {
            temperature: 0.7,
            topP: 0.95,
            maxOutputTokens: 200
          }
        })
      });

      if (!geminiResponse.ok) {
        const errorData = await geminiResponse.json().catch(() => ({}));
        return res.status(geminiResponse.status).json({
          error: errorData.error?.message || `Gemini API error: HTTP ${geminiResponse.status}`
        });
      }

      const data = await geminiResponse.json();
      const rawReply = data.candidates?.[0]?.content?.parts?.[0]?.text || "I'm sorry, I couldn't generate a response.";
      const reply = cleanForSpeech(rawReply);

      // Record usage from Gemini response
      const usage = extractUsage(data, 'gemini', model);
      recordUsage('gemini', model, usage);

      return res.json({
        success: true,
        reply: reply,
        model: model,
        provider: 'gemini'
      });
    }

    // --- Provider 3: Local Ollama (100% Free, Private, Local) ---
    if (activeProvider === 'ollama') {
      if (!isOllamaUsable) {
        return res.status(503).json({ 
          error: 'Local Ollama is not running. Please start Ollama or switch to Cloud in Settings.' 
        });
      }

      const activeModel = requestedModel && ollamaModels.includes(requestedModel)
        ? requestedModel
        : (ollamaModels.includes('llama3.2:latest') ? 'llama3.2:latest' : ollamaModels[0]);

      const messages = [
        { role: 'system', content: systemInstruction }
      ];

      if (Array.isArray(history)) {
        for (const turn of history.slice(-8)) {
          if (turn.role && turn.text) {
            messages.push({
              role: turn.role === 'user' ? 'user' : 'assistant',
              content: turn.text
            });
          }
        }
      }

      messages.push({ role: 'user', content: message });

      const ollamaRes = await fetch(`${OLLAMA_HOST}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: activeModel,
          messages: messages,
          stream: false,
          options: {
            temperature: 0.7,
            num_predict: 150
          }
        })
      });

      if (!ollamaRes.ok) {
        const errText = await ollamaRes.text().catch(() => '');
        return res.status(ollamaRes.status).json({ error: `Ollama error: ${errText}` });
      }

      const ollamaData = await ollamaRes.json();
      const reply = cleanForSpeech(ollamaData.message?.content || "I'm sorry, I couldn't generate a response.");

      // Record usage from Ollama response
      const usage = extractUsage(ollamaData, 'ollama', activeModel);
      recordUsage('ollama', activeModel, usage);

      return res.json({
        success: true,
        reply: reply,
        model: activeModel,
        provider: 'ollama (Local)'
      });
    }

  } catch (err) {
    console.error('Server error during chat:', err);
    res.status(500).json({ error: 'Internal error: ' + err.message });
  }
});

// Usage tracking endpoints
app.post('/api/usage/record', (req, res) => {
  try {
    const {
      provider,
      model,
      promptTokens,
      completionTokens,
      totalTokens,
      reported,
      source
    } = req.body;

    if (!provider || !model) {
      return res.status(400).json({ error: 'Provider and model are required' });
    }

    UsageDB.record({
      provider,
      model,
      promptTokens: promptTokens !== null && promptTokens !== undefined ? promptTokens : null,
      completionTokens: completionTokens !== null && completionTokens !== undefined ? completionTokens : null,
      totalTokens: totalTokens !== null && totalTokens !== undefined ? totalTokens : null,
      reported: !!reported,
      source: source || 'unknown'
    });

    res.json({ success: true });
  } catch (err) {
    console.error('Error recording usage:', err);
    res.status(500).json({ error: 'Failed to record usage' });
  }
});

app.get('/api/usage/history', (req, res) => {
  try {
    const {
      since,
      until,
      provider,
      model,
      limit,
      offset
    } = req.query;

    const options = {};
    if (since) options.since = parseInt(since, 10);
    if (until) options.until = parseInt(until, 10);
    if (provider) options.provider = provider;
    if (model) options.model = model;
    if (limit) options.limit = parseInt(limit, 10);
    if (offset) options.offset = parseInt(offset, 10);

    const history = UsageDB.history(options);
    res.json({ success: true, data: history });
  } catch (err) {
    console.error('Error fetching usage history:', err);
    res.status(500).json({ error: 'Failed to fetch usage history' });
  }
});

app.get('/api/antigravity/usage', (req, res) => {
  try {
    const force = req.query.refresh === 'true';
    const stats = AntigravityTracker.getStats(force);
    res.json({ success: true, data: stats });
  } catch (err) {
    console.error('Error fetching Antigravity usage stats:', err);
    res.status(500).json({ error: 'Failed to fetch Antigravity stats' });
  }
});

app.get('/api/usage/stats', (req, res) => {
  try {
    const force = req.query.refresh === 'true';
    const auraVoiceStats = UsageDB.stats();
    const antigravityStats = AntigravityTracker.getStats(force);

    const avTokens = auraVoiceStats.totals.totalTokens || 0;
    const agTokens = antigravityStats.available ? (antigravityStats.totalTokens || 0) : 0;
    const totalMachineTokens = avTokens + agTokens;

    res.json({
      success: true,
      data: {
        auraVoice: auraVoiceStats,
        antigravity: antigravityStats,
        machineTotals: {
          totalTokens: totalMachineTokens,
          totalWireTokens: (antigravityStats.totalWireTokens || 0) + avTokens,
          totalNetFreshTokens: (antigravityStats.totalNetFreshTokens || 0) + avTokens,
          totalPeakContext: (antigravityStats.totalPeakContext || 0),
          totalOutputTokens: (antigravityStats.totalOutputTokens || 0) + (auraVoiceStats.totals.totalCompletionTokens || 0),
          totalCachedTokens: antigravityStats.totalCachedTokens || 0,
          cacheHitRate: antigravityStats.cacheHitRate || 0,
          auraVoiceTokens: avTokens,
          antigravityTokens: agTokens,
          auraVoicePercent: totalMachineTokens > 0 ? ((avTokens / totalMachineTokens) * 100).toFixed(2) : 0,
          antigravityPercent: totalMachineTokens > 0 ? ((agTokens / totalMachineTokens) * 100).toFixed(2) : 0
        },
        // Legacy backward compatibility for older frontends:
        totals: auraVoiceStats.totals,
        byProvider: auraVoiceStats.byProvider,
        bySource: auraVoiceStats.bySource
      }
    });
  } catch (err) {
    console.error('Error fetching usage stats:', err);
    res.status(500).json({ error: 'Failed to fetch usage stats' });
  }
});

app.get('/api/gateways/status', async (req, res) => {
  const checkService = async (url) => {
    try {
      const controller = new AbortController();
      const id = setTimeout(() => controller.abort(), 1500);
      const resp = await fetch(url, { signal: controller.signal });
      clearTimeout(id);
      return { online: true, status: resp.status };
    } catch (e) {
      return { online: false, error: e.name === 'AbortError' ? 'timeout' : 'unreachable' };
    }
  };

  try {
    const [ollama, cloudGateway, omniroute] = await Promise.all([
      checkService(`${OLLAMA_HOST}/api/tags`),
      checkService(CLOUD_GATEWAY_URL),
      checkService('http://127.0.0.1:20128/api/usage/history')
    ]);

    res.json({
      success: true,
      gateways: {
        ollama: { url: OLLAMA_HOST, ...ollama },
        cloudGateway: { url: CLOUD_GATEWAY_URL, ...cloudGateway },
        omniroute: { url: 'http://127.0.0.1:20128', ...omniroute }
      }
    });
  } catch (err) {
    res.status(500).json({ error: 'Failed to check gateway status' });
  }
});

// Clean friendly aliases for HTML dashboard pages
app.get('/machine-usage', (req, res) => res.sendFile(path.join(__dirname, 'public', 'machine-usage.html')));
app.get('/usage-dashboard', (req, res) => res.sendFile(path.join(__dirname, 'public', 'usage-dashboard.html')));
app.get('/real-tokens', (req, res) => res.sendFile(path.join(__dirname, 'public', 'real-tokens.html')));

app.listen(PORT, '0.0.0.0', () => {
  console.log(`🎙️ AuraVoice Live Voice Assistant is running on http://localhost:${PORT}`);
});
