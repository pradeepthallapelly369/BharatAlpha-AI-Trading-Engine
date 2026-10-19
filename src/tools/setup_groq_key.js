#!/usr/bin/env node
const { createCipheriv, randomBytes, scryptSync } = require('crypto');
const sqlite3 = require('/home/upc/every_thing_claude/OmniRoute/node_modules/better-sqlite3');

const groqKey = process.argv[2]?.trim();
if (!groqKey || !groqKey.startsWith('gsk_')) {
  console.error("Usage: node setup_groq_key.js gsk_your_key_here");
  process.exit(1);
}

const db = sqlite3('/home/upc/.omniroute/storage.sqlite');
const secret = 'b7b27c93e46a14109ab1ddd6245b92bb7722ac82b470b22ad4637ef227ef9624';
const salt = 'omniroute-field-encryption-v1';
const key = scryptSync(secret, salt, 32);

function encrypt(text) {
  const iv = randomBytes(16);
  const cipher = createCipheriv('aes-256-gcm', key, iv);
  const encrypted = Buffer.concat([cipher.update(text, 'utf8'), cipher.final()]);
  const tag = cipher.getAuthTag();
  return `enc:v1:${iv.toString('hex')}:${encrypted.toString('hex')}:${tag.toString('hex')}`;
}

const ciphertext = encrypt(groqKey);

// Update or insert Groq connection
const existing = db.prepare("SELECT id FROM provider_connections WHERE provider = 'groq'").get();
if (existing) {
  db.prepare(`
    UPDATE provider_connections 
    SET api_key = ?, is_active = 1, test_status = 'active', error_code = NULL, last_error = NULL, rate_limited_until = NULL, last_tested = datetime('now'), updated_at = datetime('now')
    WHERE id = ?
  `).run(ciphertext, existing.id);
  console.log(`Updated existing Groq connection (${existing.id})`);
} else {
  const id = require('crypto').randomUUID();
  db.prepare(`
    INSERT INTO provider_connections (id, provider, auth_type, name, is_active, priority, test_status, api_key, created_at, updated_at)
    VALUES (?, 'groq', 'apikey', 'Groq', 1, 1, 'active', ?, datetime('now'), datetime('now'))
  `).run(id, ciphertext);
  console.log(`Created new Groq connection (${id})`);
}

// Update routing rules in OmniRoute to point to groq/llama-3.3-70b-versatile
const defaultTarget = 'groq/llama-3.3-70b-versatile';
db.prepare(`UPDATE reasoning_routing_rules SET target_model = ? WHERE enabled = 1`).run(defaultTarget);

const rules = [
  ['rule_fable_groq', '*fable*', defaultTarget, 50],
  ['rule_opus_groq', '*opus*', defaultTarget, 50],
  ['rule_sonnet_groq', '*sonnet*', defaultTarget, 50],
  ['rule_haiku_groq', '*haiku*', 'groq/llama-3.1-8b-instant', 50],
  ['rule_claude_groq', '*claude*', defaultTarget, 40],
  ['rule_gpt_groq', '*gpt*', defaultTarget, 40],
  ['rule_astra_groq', '*astra*', defaultTarget, 50],
  ['rule_grok_groq', '*grok*', defaultTarget, 50],
  ['rule_catchall_groq', '*', defaultTarget, -100]
];

for (const [rid, pattern, target, prio] of rules) {
  db.prepare(`
    INSERT OR REPLACE INTO reasoning_routing_rules 
    (id, name, description, scope, model_pattern, source_effort, request_tags, tag_match_mode, effort_mode, target_kind, target_model, budget_action, priority, enabled, created_at, updated_at)
    VALUES (?, ?, ?, 'model', ?, 'any', '[]', 'any', 'inherit', 'model', ?, 'preserve', ?, 1, datetime('now'), datetime('now'))
  `).run(rid, rid, rid, pattern, target, prio);
}

console.log("OmniRoute routing rules updated to Groq (llama-3.3-70b-versatile).");
