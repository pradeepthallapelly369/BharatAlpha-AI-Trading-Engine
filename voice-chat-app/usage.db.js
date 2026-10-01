const Database = require('better-sqlite3');
const path = require('path');

class UsageDB {
  constructor() {
    this.db = new Database(path.join(__dirname, 'usage.sqlite'));
    this.init();
  }

  init() {
    this.db.exec(`
      CREATE TABLE IF NOT EXISTS usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp INTEGER NOT NULL,
        provider TEXT NOT NULL,
        model TEXT NOT NULL,
        prompt_tokens INTEGER,
        completion_tokens INTEGER,
        total_tokens INTEGER,
        reported INTEGER NOT NULL, -- 1 if both prompt and completion tokens were provided by upstream, 0 otherwise
        source TEXT NOT NULL
      );
    `);
    // Create indexes for common queries
    this.db.exec(`
      CREATE INDEX IF NOT EXISTS idx_usage_timestamp ON usage(timestamp);
    `);
    this.db.exec(`
      CREATE INDEX IF NOT EXISTS idx_usage_provider ON usage(provider);
    `);
    this.db.exec(`
      CREATE INDEX IF NOT EXISTS idx_usage_model ON usage(model);
    `);
  }

  /**
   * Record a usage event.
   * @param {Object} event
   * @param {string} event.provider - 'ollama', 'cloud', 'gemini'
   * @param {string} event.model - the model identifier used
   * @param {number|null} event.promptTokens - prompt token count from upstream, or null if not provided
   * @param {number|null} event.completionTokens - completion token count from upstream, or null if not provided
   * @param {number|null} event.totalTokens - total token count from upstream, or null if not provided
   * @param {boolean} event.reported - true if both promptTokens and completionTokens were provided by upstream (i.e., not estimated)
   * @param {string} event.source - string indicating the source of the data (e.g., 'ollama', 'cloud-gateway', 'omnigateway', 'gemini')
   */
  record(event) {
    const { provider, model, promptTokens, completionTokens, totalTokens, reported, source } = event;
    const timestamp = Math.floor(Date.now() / 1000); // seconds

    // Ensure reported is 0 or 1
    const reportedInt = reported ? 1 : 0;

    this.db.prepare(`
      INSERT INTO usage (timestamp, provider, model, prompt_tokens, completion_tokens, total_tokens, reported, source)
      VALUES (@timestamp, @provider, @model, @promptTokens, @completionTokens, @totalTokens, @reported, @source)
    `).run({
      timestamp,
      provider,
      model,
      promptTokens: promptTokens !== null ? promptTokens : null,
      completionTokens: completionTokens !== null ? completionTokens : null,
      totalTokens: totalTokens !== null ? totalTokens : null,
      reported: reportedInt,
      source
    });
  }

  /**
   * Get usage history with optional filters.
   * @param {Object} [options]
   * @param {number} [options.since] - timestamp (seconds) to start from
   * @param {number} [options.until] - timestamp (seconds) to end at
   * @param {string} [options.provider] - filter by provider
   * @param {string} [options.model] - filter by model
   * @param {number} [options.limit] - max number of rows to return
   * @param {number} [options.offset] - offset for pagination
   * @returns {Array} - array of usage rows
   */
  history(options = {}) {
    let query = 'SELECT * FROM usage WHERE 1=1';
    const params = {};

    if (options.since !== undefined) {
      query += ' AND timestamp >= @since';
      params.since = options.since;
    }
    if (options.until !== undefined) {
      query += ' AND timestamp <= @until';
      params.until = options.until;
    }
    if (options.provider) {
      query += ' AND provider = @provider';
      params.provider = options.provider;
    }
    if (options.model) {
      query += ' AND model = @model';
      params.model = options.model;
    }

    query += ' ORDER BY timestamp DESC';

    if (options.limit !== undefined) {
      query += ' LIMIT @limit';
      params.limit = options.limit;
    }
    if (options.offset !== undefined) {
      query += ' OFFSET @offset';
      params.offset = options.offset;
    }

    return this.db.prepare(query).all(params);
  }

  /**
   * Get usage statistics for dashboard (aggregated by day, month, etc.)
   * We'll implement specific aggregation methods as needed.
   */
  // For simplicity, we'll return raw data and let the frontend aggregate.
  // Alternatively, we can add aggregation methods here.
  close() {
    this.db.close();
  }
}

module.exports = new UsageDB();