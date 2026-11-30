#!/usr/bin/env node
const { Client, LocalAuth } = require("whatsapp-web.js");
const qrcode = require("qrcode-terminal");
const QRCode = require("qrcode");
const fs = require("fs");
const path = require("path");

const SESSION_DIR = path.join(__dirname, ".wwebjs_auth");
const STATUS_FILE = path.join(__dirname, "status.json");
const LOG_FILE = path.join(__dirname, "whatsapp_bridge.log");
const REGISTRY_FILE = path.join(__dirname, "whatsapp_sent_registry.json");
const MASTER_BACKUP_FILE = path.join(__dirname, "whatsapp_sent_registry_master_backup.json");

// In-memory set of phones/PIDs processed in the current process lifecycle
const sentSessionSet = new Set();

process.on("unhandledRejection", (reason, promise) => {
    log("[Global] Unhandled Rejection: " + (reason && reason.stack ? reason.stack : reason));
});
process.on("uncaughtException", (err) => {
    log("[Global] Uncaught Exception: " + (err && err.stack ? err.stack : err));
});

function log(msg) {
    const ts = new Date().toISOString().replace("T", " ").substring(0, 19);
    const line = "[" + ts + "] " + msg;
    console.log(line);
    try {
        fs.appendFileSync(LOG_FILE, line + "\n", "utf-8");
    } catch (e) {}
}

function atomicWriteJson(filepath, data) {
    try {
        const dir = path.dirname(filepath);
        if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
        const tmpPath = filepath + ".tmp." + process.pid + "." + Date.now() + "." + Math.random().toString(36).slice(2);
        fs.writeFileSync(tmpPath, JSON.stringify(data, null, 2), "utf-8");
        fs.renameSync(tmpPath, filepath);
    } catch (e) {
        log("[AtomicWrite Error] " + filepath + ": " + e.message);
    }
}

// -------------------------------------------------------------
// STRICT ONCE-ONLY SENT REGISTRY (FAIL-CLOSED ENGINE)
// -------------------------------------------------------------
function loadSentRegistry() {
    const candidatePaths = [
        REGISTRY_FILE,
        MASTER_BACKUP_FILE,
        "/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry.json",
        "/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry.json",
        "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json",
        "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json",
        "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry_master_backup.json",
        "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry_master_backup.json"
    ];
    for (const cp of candidatePaths) {
        if (fs.existsSync(cp)) {
            try {
                const raw = fs.readFileSync(cp, "utf-8").trim();
                if (raw) {
                    const parsed = JSON.parse(raw);
                    if (parsed && parsed.phones && Object.keys(parsed.phones).length > 0) {
                        return parsed;
                    }
                }
            } catch (e) {
                log("[Registry Load Warning] Error reading " + cp + ": " + e.message);
            }
        }
    }
    log("🚨 [REGISTRY CRITICAL] No valid sent registry found on disk! FAILING CLOSED TO PREVENT DUPLICATES.");
    throw new Error("FAIL CLOSED: WhatsApp sent registry is missing or corrupt. Refusing all sends to prevent duplicate messaging.");
}

function saveSentRegistry(registry) {
    if (!registry || !registry.phones) return;

    // Safety guard: Never shrink the registry
    try {
        const existing = loadSentRegistry();
        const existingCount = Object.keys(existing.phones || {}).length;
        const newCount = Object.keys(registry.phones || {}).length;
        if (existingCount > 50 && newCount < existingCount) {
            log("🚨 [Registry Safety Guard] Attempted registry reduction from " + existingCount + " to " + newCount + "! Merging instead.");
            registry.phones = Object.assign({}, existing.phones, registry.phones);
            registry.profile_ids = Object.assign({}, existing.profile_ids, registry.profile_ids);
        }
    } catch (e) {}

    registry.updated_at = new Date().toISOString();

    const targetPaths = [
        REGISTRY_FILE,
        MASTER_BACKUP_FILE,
        path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json"),
        path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/whatsapp_sent_registry_master_backup.json"),
        "/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry.json",
        "/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry_master_backup.json",
        "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json",
        "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry_master_backup.json",
        "/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry.json",
        "/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry_master_backup.json",
        "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json",
        "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry_master_backup.json"
    ];

    const uniquePaths = Array.from(new Set(targetPaths));
    for (const tp of uniquePaths) {
        atomicWriteJson(tp, registry);
    }
}

// -------------------------------------------------------------
// MULTI-LAYERED STRICT ONCE-ONLY DEDUPLICATION FIREWALL
// -------------------------------------------------------------
function isAlreadySent(phone, candidateId) {
    const rawDigits = (phone || "").replace(/\D/g, "");
    const phone10 = rawDigits.slice(-10);
    const phone12 = rawDigits.length === 10 ? "91" + rawDigits : rawDigits;
    const pidClean = candidateId ? String(candidateId).trim() : "";
    const pidDigits = pidClean.replace(/\D/g, "");

    // Check Layer 0: Permanent Blacklist & Opt-Out Registry (Strict Never Contact)
    const blacklistPaths = [
        path.join(__dirname, "permanent_blacklist.json"),
        path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/permanent_blacklist.json"),
        "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/permanent_blacklist.json",
        "/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/permanent_blacklist.json",
        "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/permanent_blacklist.json"
    ];
    for (const bp of blacklistPaths) {
        if (fs.existsSync(bp)) {
            try {
                const bdata = JSON.parse(fs.readFileSync(bp, "utf-8"));
                const bpids = bdata.blacklisted_pids || {};
                const bphones = bdata.blacklisted_phones || {};

                if (pidClean && bpids[pidClean]) {
                    const info = bpids[pidClean];
                    return "PERMANENT BLACKLIST BLOCK: PID " + pidClean + " is blacklisted (" + (info.name || 'N/A') + ": " + (info.reason || 'Opted out') + ")";
                }
                if (pidDigits && pidDigits.length >= 6) {
                    for (const [k, v] of Object.entries(bpids)) {
                        if (k.includes(pidDigits)) {
                            return "PERMANENT BLACKLIST BLOCK: PID digits " + pidDigits + " match blacklisted PID " + k + " (" + (v.name || 'N/A') + ": " + (v.reason || 'Opted out') + ")";
                        }
                    }
                }
                if (phone10 && bphones[phone10]) {
                    const info = bphones[phone10];
                    return "PERMANENT BLACKLIST BLOCK: Phone +" + phone10 + " is blacklisted (" + (info.name || 'N/A') + ": " + (info.reason || 'Opted out') + ")";
                }
                if (phone12 && bphones[phone12]) {
                    const info = bphones[phone12];
                    return "PERMANENT BLACKLIST BLOCK: Phone +" + phone12 + " is blacklisted (" + (info.name || 'N/A') + ": " + (info.reason || 'Opted out') + ")";
                }
                if (phone10) {
                    for (const [k, v] of Object.entries(bphones)) {
                        if (k.slice(-10) === phone10) {
                            return "PERMANENT BLACKLIST BLOCK: Phone " + phone10 + " matches blacklisted phone +" + k + " (" + (v.name || 'N/A') + ": " + (v.reason || 'Opted out') + ")";
                        }
                    }
                }
            } catch (e) {}
        }
    }


    // Check Layer 1: In-memory session tracking
    if (phone10 && sentSessionSet.has(phone10)) {
        return "In-memory session set contains phone " + phone10;
    }
    if (phone12 && sentSessionSet.has(phone12)) {
        return "In-memory session set contains phone " + phone12;
    }
    if (pidClean && sentSessionSet.has(pidClean)) {
        return "In-memory session set contains PID " + pidClean;
    }

    // Check Layer 2: Sent Registry
    try {
        const registry = loadSentRegistry();
        const isDeliveredEntry = (e) => {
            if (!e) return false;
            const st = String(e.status || "").toLowerCase();
            if (st === "queued_for_dispatch" || st === "queued") return false;
            if (e.message_id === "not_on_whatsapp" || e.status === "not_on_whatsapp") return false;
            return true;
        };

        if (registry && registry.phones) {
            if (phone10 && registry.phones[phone10] && isDeliveredEntry(registry.phones[phone10])) {
                const sentAt = registry.phones[phone10].first_sent_at || registry.phones[phone10].last_sent_at || "previously";
                return "Found in sent registry under 10-digit " + phone10 + " (sent at " + sentAt + ")";
            }
            if (phone12 && registry.phones[phone12] && isDeliveredEntry(registry.phones[phone12])) {
                const sentAt = registry.phones[phone12].first_sent_at || registry.phones[phone12].last_sent_at || "previously";
                return "Found in sent registry under 12-digit " + phone12 + " (sent at " + sentAt + ")";
            }
        }
        if (registry && registry.profile_ids) {
            const checkPid = (p) => {
                const assocPhone = registry.profile_ids[p];
                if (!assocPhone) return false;
                const pe = registry.phones ? (registry.phones[assocPhone] || registry.phones["91" + assocPhone]) : null;
                return isDeliveredEntry(pe);
            };

            if (pidClean && registry.profile_ids[pidClean] && checkPid(pidClean)) {
                return "Found in sent registry under PID " + pidClean;
            }
            if (pidDigits && pidDigits.length >= 6 && registry.profile_ids[pidDigits] && checkPid(pidDigits)) {
                return "Found in sent registry under PID digits " + pidDigits;
            }
        }
    } catch (e) {
        // If registry throws, fail closed!
        return "Registry load failed: " + e.message;
    }

    // Check Layer 3: whatsapp_dispatched.json (Ignore entries that are merely queued)
    const wdPaths = [
        path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/whatsapp_dispatched.json"),
        "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_dispatched.json",
        "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_dispatched.json"
    ];
    for (const wp of wdPaths) {
        if (fs.existsSync(wp)) {
            try {
                const wd = JSON.parse(fs.readFileSync(wp, "utf-8"));
                const isSentStatus = (st) => {
                    const s = String(st || "").toLowerCase();
                    if (!s || s === "queued" || s === "queued_for_dispatch" || s === "pending" || s === "not_on_whatsapp" || s === "failed") return false;
                    return true;
                };

                if (pidClean && wd[pidClean] && isSentStatus(wd[pidClean].status)) {
                    const st = wd[pidClean].status || "dispatched";
                    return "Found in whatsapp_dispatched.json (PID " + pidClean + ", status: " + st + ")";
                }
                if (pidDigits && pidDigits.length >= 6) {
                    for (const [k, v] of Object.entries(wd)) {
                        if (k.includes(pidDigits) && isSentStatus(v.status)) {
                            return "Found in whatsapp_dispatched.json (PID digits " + pidDigits + " under " + k + ")";
                        }
                    }
                }
                if (phone10) {
                    for (const [k, v] of Object.entries(wd)) {
                        const dp = String(v.phone || "").replace(/\D/g, "");
                        if (dp.slice(-10) === phone10 && isSentStatus(v.status)) {
                            return "Found in whatsapp_dispatched.json (phone " + phone10 + " under " + k + ")";
                        }
                    }
                }
            } catch (e) {}
        }
    }

    // Check Layer 4: shaadi_phone_directory.json (Ignore entries that are merely queued)
    const pdPaths = [
        path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json"),
        "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json",
        "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json"
    ];
    for (const pp of pdPaths) {
        if (fs.existsSync(pp)) {
            try {
                const pd = JSON.parse(fs.readFileSync(pp, "utf-8"));
                const isDeliveredStatus = (st, p10Key) => {
                    const s = String(st || "").toLowerCase();
                    if (!s || s === "queued" || s === "queued_for_dispatch" || s === "pending") return false;
                    try {
                        const reg = loadSentRegistry();
                        const pEntry = reg && reg.phones ? (reg.phones[p10Key] || reg.phones["91" + p10Key]) : null;
                        if (pEntry && (pEntry.status === "queued_for_dispatch" || pEntry.status === "queued")) return false;
                    } catch (e) {}
                    return ["whatsapp dispatched", "replied", "sent", "inbound whatsapp lead"].includes(s);
                };

                if (phone10 && pd[phone10]) {
                    const st = String(pd[phone10].status || "");
                    if (isDeliveredStatus(st, phone10)) {
                        return "Found in shaadi_phone_directory.json (phone " + phone10 + ", status: " + st + ")";
                    }
                }
                if (pidClean) {
                    for (const [k, v] of Object.entries(pd)) {
                        if (v.pid === pidClean) {
                            const st = String(v.status || "");
                            const p10Match = String(v.phone || k).slice(-10);
                            if (isDeliveredStatus(st, p10Match)) {
                                return "Found in shaadi_phone_directory.json (PID " + pidClean + ", status: " + st + ")";
                            }
                        }
                    }
                }
            } catch (e) {}
        }
    }

    // Check Layer 5: Historical log tail inspection
    if (phone10) {
        try {
            if (fs.existsSync(LOG_FILE)) {
                const logTail = fs.readFileSync(LOG_FILE, "utf-8").slice(-2000000);
                if (logTail.includes("Dispatched to +" + phone10) || logTail.includes("Dispatched to +91" + phone10)) {
                    return "Found previous dispatch record for phone " + phone10 + " in whatsapp_bridge.log";
                }
            }
        } catch (e) {}
    }

    return false;
}

function recordSent(phone, candidateId, name, msgId) {
    const digits = (phone || "").replace(/\D/g, "");
    const phone10 = digits.slice(-10);
    const phone12 = digits.length > 10 ? digits : ("91" + phone10);
    const nowIso = new Date().toISOString();

    if (phone10) sentSessionSet.add(phone10);
    if (phone12) sentSessionSet.add(phone12);
    if (candidateId) sentSessionSet.add(String(candidateId).trim());

    let registry;
    try {
        registry = loadSentRegistry();
    } catch (e) {
        registry = { phones: {}, profile_ids: {}, updated_at: nowIso };
    }

    if (!registry.phones) registry.phones = {};
    if (!registry.profile_ids) registry.profile_ids = {};

    const existing = registry.phones[phone10] || registry.phones[phone12] || {};
    const entry = {
        phone10: phone10,
        full_phone: phone12,
        profile_id: candidateId || existing.profile_id || "unknown",
        name: name || existing.name || "Unknown",
        first_sent_at: existing.first_sent_at || nowIso,
        last_sent_at: nowIso,
        send_count: (existing.send_count || 0) + 1,
        message_id: msgId || "sent_ok"
    };

    if (phone10) registry.phones[phone10] = entry;
    if (phone12) registry.phones[phone12] = entry;

    if (candidateId) {
        const pidClean = String(candidateId).trim();
        const pidDigits = pidClean.replace(/\D/g, "");

    // Check Layer 0: Permanent Blacklist & Opt-Out Registry (Strict Never Contact)
    const blacklistPaths = [
        path.join(__dirname, "permanent_blacklist.json"),
        path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/permanent_blacklist.json"),
        "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/permanent_blacklist.json",
        "/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/permanent_blacklist.json",
        "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/permanent_blacklist.json"
    ];
    for (const bp of blacklistPaths) {
        if (fs.existsSync(bp)) {
            try {
                const bdata = JSON.parse(fs.readFileSync(bp, "utf-8"));
                const bpids = bdata.blacklisted_pids || {};
                const bphones = bdata.blacklisted_phones || {};

                if (pidClean && bpids[pidClean]) {
                    const info = bpids[pidClean];
                    return "PERMANENT BLACKLIST BLOCK: PID " + pidClean + " is blacklisted (" + (info.name || 'N/A') + ": " + (info.reason || 'Opted out') + ")";
                }
                if (pidDigits && pidDigits.length >= 6) {
                    for (const [k, v] of Object.entries(bpids)) {
                        if (k.includes(pidDigits)) {
                            return "PERMANENT BLACKLIST BLOCK: PID digits " + pidDigits + " match blacklisted PID " + k + " (" + (v.name || 'N/A') + ": " + (v.reason || 'Opted out') + ")";
                        }
                    }
                }
                if (phone10 && bphones[phone10]) {
                    const info = bphones[phone10];
                    return "PERMANENT BLACKLIST BLOCK: Phone +" + phone10 + " is blacklisted (" + (info.name || 'N/A') + ": " + (info.reason || 'Opted out') + ")";
                }
                if (phone12 && bphones[phone12]) {
                    const info = bphones[phone12];
                    return "PERMANENT BLACKLIST BLOCK: Phone +" + phone12 + " is blacklisted (" + (info.name || 'N/A') + ": " + (info.reason || 'Opted out') + ")";
                }
                if (phone10) {
                    for (const [k, v] of Object.entries(bphones)) {
                        if (k.slice(-10) === phone10) {
                            return "PERMANENT BLACKLIST BLOCK: Phone " + phone10 + " matches blacklisted phone +" + k + " (" + (v.name || 'N/A') + ": " + (v.reason || 'Opted out') + ")";
                        }
                    }
                }
            } catch (e) {}
        }
    }

        registry.profile_ids[pidClean] = phone10;
        if (pidDigits && pidDigits.length >= 6) {
            registry.profile_ids[pidDigits] = phone10;
        }
    }

    saveSentRegistry(registry);
    log("[Registry] Logged sent confirmation for " + (name || 'Lead') + " (+" + phone12 + " / PID: " + (candidateId || 'N/A') + ")");
    syncToWhatsAppCRM(phone10, candidateId, name, msgId, "WhatsApp Dispatched");
}

function syncToWhatsAppCRM(phone, candidateId, name, msgId, status = "WhatsApp Dispatched") {
    try {
        const digits = (phone || "").replace(/\D/g, "");
        const phone10 = digits.slice(-10);
        if (!phone10 || phone10.length < 8) return;
        const phone12 = digits.length > 10 ? digits : ("91" + phone10);
        const fullDisplayPhone = digits.length > 10 ? ("+" + digits) : ("+91 " + phone10);
        const nowIso = new Date().toISOString();

        // 1. Direct synchronous atomic update of shaadi_phone_directory.json
        const phoneDirPaths = [
            path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json"),
            "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json",
            "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json"
        ];

        let phoneDir = {};
        for (const p of phoneDirPaths) {
            if (fs.existsSync(p)) {
                try {
                    phoneDir = JSON.parse(fs.readFileSync(p, "utf-8"));
                    break;
                } catch (e) {}
            }
        }

        const existing = phoneDir[phone10] || phoneDir[digits] || {};
        phoneDir[phone10] = {
            phone: digits,
            full_phone: fullDisplayPhone,
            name: name || existing.name || (candidateId ? candidateId : "Lead " + phone10),
            pid: candidateId || existing.pid || "",
            email: existing.email || "",
            source: "whatsapp_bridge",
            status: status,
            sent_at: existing.sent_at || nowIso,
            last_activity: nowIso,
            message_id: msgId || existing.message_id || "sent_ok",
            profile_url: (candidateId && !String(candidateId).startsWith("inbound_")) ? ("https://my.shaadi.com/profile?profileid=" + candidateId) : (existing.profile_url || "https://my.shaadi.com")
        };

        for (const p of phoneDirPaths) {
            atomicWriteJson(p, phoneDir);
        }

        // Also update whatsapp_dispatched.json synchronously
        const wdPaths = [
            path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/whatsapp_dispatched.json"),
            "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_dispatched.json",
            "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_dispatched.json"
        ];
        let wd = {};
        for (const p of wdPaths) {
            if (fs.existsSync(p)) {
                try {
                    wd = JSON.parse(fs.readFileSync(p, "utf-8"));
                    break;
                } catch (e) {}
            }
        }
        const dKey = candidateId || phone10;
        if (dKey) {
            if (!wd[dKey]) {
                wd[dKey] = {
                    name: name || "Unknown",
                    phone: phone12,
                    email: "",
                    profile_id: candidateId || "",
                    queued_at: nowIso,
                    sent_at: nowIso,
                    status: status,
                    message_id: msgId || "sent_ok"
                };
            } else {
                wd[dKey].status = status;
                wd[dKey].sent_at = nowIso;
                if (candidateId) wd[dKey].profile_id = candidateId;
            }
            for (const p of wdPaths) {
                atomicWriteJson(p, wd);
            }
        }

        // 2. Spawn python crm sync in background to enrich with master and rebuild portal
        const syncScript = "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/scripts/whatsapp_crm_sync.py";
        if (fs.existsSync(syncScript)) {
            const { spawn } = require("child_process");
            const syncArgs = ["--phone=" + phone10];
            if (candidateId) syncArgs.push("--pid=" + candidateId);
            if (name) syncArgs.push("--name=" + name);
            if (status) syncArgs.push("--status=" + status);
            const child = spawn("python3", [syncScript, ...syncArgs], {
                detached: true,
                stdio: "ignore"
            });
            child.unref();
            log("[CRM Auto-Sync] Triggered live CRM sync and portal rebuild for +91 " + phone10);
        }
    } catch (e) {
        log("[CRM Sync Error] " + e.message);
    }
}

const args = process.argv.slice(2);
const isStatusCheck = args.includes("--status");
const isSendMode = args.includes("--send");
const isDaemonMode = args.includes("--daemon");

let targetPhone = null;
let targetMessage = null;
let targetCandidateId = null;
let targetName = null;

for (let i = 0; i < args.length; i++) {
    if (args[i].startsWith("--phone=")) {
        targetPhone = args[i].split("=")[1].replace(/[^0-9]/g, "");
    } else if (args[i] === "--phone" && args[i + 1]) {
        targetPhone = args[i + 1].replace(/[^0-9]/g, "");
    }
    if (args[i].startsWith("--message=")) {
        targetMessage = args[i].substring("--message=".length);
    } else if (args[i] === "--message" && args[i + 1]) {
        targetMessage = args[i + 1];
    }
    if (args[i].startsWith("--candidate-id=")) {
        targetCandidateId = args[i].split("=")[1].trim();
    } else if (args[i] === "--candidate-id" && args[i + 1]) {
        targetCandidateId = args[i + 1].trim();
    }
    if (args[i].startsWith("--name=")) {
        targetName = args[i].split("=")[1].trim();
    } else if (args[i] === "--name" && args[i + 1]) {
        targetName = args[i + 1].trim();
    }
}

const client = new Client({
    authStrategy: new LocalAuth({
        dataPath: SESSION_DIR
    }),
    puppeteer: {
        executablePath: "/usr/bin/google-chrome",
        headless: true,
        protocolTimeout: 180000,
        timeout: 180000,
        args: [
            "--no-sandbox",
            "--disable-setuid-sandbox",
            "--disable-dev-shm-usage",
            "--disable-accelerated-2d-canvas",
            "--no-first-run",
            "--no-zygote",
            "--disable-gpu"
        ]
    }
});

client.on("qr", async (qr) => {
    log(">>> WhatsApp QR Code generated. Link a Device in WhatsApp Settings:");
    qrcode.generate(qr, { small: true });

    fs.writeFileSync(path.join(__dirname, "latest_qr.txt"), qr);
    fs.writeFileSync(STATUS_FILE, JSON.stringify({
        authenticated: false,
        status: "awaiting_qr_scan",
        updated_at: new Date().toISOString()
    }, null, 2));

    try {
        const qrPaths = [
            path.join(__dirname, "whatsapp_qr.png"),
            "/home/upc/Documents/whatsapp_qr.png",
            "/home/upc/shaadi-worktree/whatsapp_qr.png"
        ];
        for (const qp of qrPaths) {
            QRCode.toFile(qp, qr, { width: 380, margin: 2 }, () => {});
        }
        const svgStr = await QRCode.toString(qr, { type: 'svg', width: 380, margin: 2 });
        const svgPaths = [
            path.join(__dirname, "whatsapp_qr.svg"),
            "/home/upc/Documents/whatsapp_qr.svg",
            "/home/upc/shaadi-worktree/whatsapp_qr.svg"
        ];
        for (const sp of svgPaths) {
            fs.writeFileSync(sp, svgStr, "utf-8");
        }
    } catch (e) {
        log("[QR] Error exporting QR asset: " + e.message);
    }
});

async function resolvePhoneFromMsg(targetJid, msg) {
    if (!targetJid) return null;
    if (targetJid.endsWith("@c.us")) {
        const raw = targetJid.replace("@c.us", "").replace(/\D/g, "");
        const p10 = raw.slice(-10);
        if (p10.length === 10) return p10;
    }
    try {
        const contact = await msg.getContact();
        if (contact && contact.number) {
            const raw = contact.number.replace(/\D/g, "");
            const p10 = raw.slice(-10);
            if (p10.length === 10) return p10;
        }
    } catch (e) {}

    try {
        if (client && client.pupPage) {
            const lidFull = targetJid.includes("@lid") ? targetJid : (targetJid + "@lid");
            const pn = await client.pupPage.evaluate(async (targetLid) => {
                return new Promise((resolve) => {
                    const req = indexedDB.open("model-storage");
                    req.onsuccess = (e) => {
                        const db = e.target.result;
                        const tx = db.transaction("contact", "readonly");
                        const store = tx.objectStore("contact");
                        const getReq = store.get(targetLid);
                        getReq.onsuccess = () => {
                            const res = getReq.result;
                            if (res && res.phoneNumber) {
                                resolve(res.phoneNumber.replace("@c.us", "").replace(/\D/g, "").slice(-10));
                            } else {
                                resolve(null);
                            }
                        };
                        getReq.onerror = () => resolve(null);
                    };
                    req.onerror = () => resolve(null);
                });
            }, lidFull);
            if (pn && pn.length === 10) return pn;
        }
    } catch (e) {}

    return null;
}

client.on("message_create", async (msg) => {
    try {
        if (!msg.fromMe) return;
        if (!msg.to || msg.to.endsWith("@g.us") || msg.to.endsWith("@newsletter") || msg.to.includes("status@broadcast")) return;

        const phone10 = await resolvePhoneFromMsg(msg.to, msg);
        if (phone10 && phone10.length === 10) {
            if (sentSessionSet.has(phone10)) return; // Already recorded by dispatch engine
            log("[Auto CRM] Outbound WhatsApp message detected to +91 " + phone10 + ". Auto-registering in WhatsApp CRM...");
            recordSent(phone10, null, null, msg.id ? msg.id._serialized : "manual_send");
        }
    } catch (e) {
        log("[Auto CRM Message Error]: " + e.message);
    }
});

client.on("message", async (msg) => {
    try {
        if (msg.fromMe) return;
        if (!msg.from || msg.from.endsWith("@g.us") || msg.from.endsWith("@newsletter")) return;

        const phone10 = await resolvePhoneFromMsg(msg.from, msg);
        if (phone10 && phone10.length === 10) {
            log("[Auto CRM] Inbound WhatsApp reply from +91 " + phone10 + ". Updating CRM status to 'Replied'...");
            syncToWhatsAppCRM(phone10, null, null, msg.id ? msg.id._serialized : "reply", "Replied");
        }
    } catch (e) {
        log("[Auto CRM Inbound Error]: " + e.message);
    }
});

client.on("loading_screen", (percent, message) => {
    log("[WhatsApp Loading] " + percent + "% - " + message);
});

client.on("change_state", (state) => {
    log("[WhatsApp State Change] State: " + state);
});
client.on("authenticated", () => {
    log("WhatsApp authentication successful!");
});

client.on("disconnected", (reason) => {
    log("WhatsApp disconnected: " + reason);
    fs.writeFileSync(STATUS_FILE, JSON.stringify({
        authenticated: false,
        status: "disconnected",
        reason: reason,
        updated_at: new Date().toISOString()
    }, null, 2));
    process.exit(1);
});

client.on("auth_failure", (msg) => {
    log("WhatsApp authentication failure: " + msg);
    fs.writeFileSync(STATUS_FILE, JSON.stringify({
        authenticated: false,
        status: "auth_failure",
        error: msg,
        updated_at: new Date().toISOString()
    }, null, 2));
    process.exit(1);
});

client.on("ready", async () => {
    log("WhatsApp client is ready and connected!");
    const myNumber = client.info && client.info.wid ? client.info.wid.user : "unknown";

    fs.writeFileSync(STATUS_FILE, JSON.stringify({
        authenticated: true,
        status: "ready",
        my_number: myNumber,
        updated_at: new Date().toISOString()
    }, null, 2));

    if (isStatusCheck) {
        console.log("STATUS: READY (Connected as +" + myNumber + ")");
        await client.destroy();
        process.exit(0);
    }

    if (isSendMode) {
        if (!targetPhone || !targetMessage) {
            log("Error: --send requires --phone and --message arguments.");
            await client.destroy();
            process.exit(1);
        }

        const rawPhone = String(targetPhone || "").trim();
        let cleanPhone = rawPhone.replace(/[^0-9]/g, "");
        if (cleanPhone.length === 10 && !rawPhone.startsWith("+") && !cleanPhone.startsWith("65") && !cleanPhone.startsWith("60") && !cleanPhone.startsWith("1")) {
            cleanPhone = "91" + cleanPhone;
        }

        // STRICT ONCE-ONLY DEDUPLICATION FIREWALL
        const sentReason = isAlreadySent(cleanPhone, targetCandidateId);
        if (sentReason) {
            log("🛑 [STRICT DEDUPLICATION FIREWALL] BLOCKED duplicate WhatsApp send to +" + cleanPhone + " / PID " + (targetCandidateId || 'N/A') + ". Reason: " + sentReason + ". Aborting send.");
            console.log(JSON.stringify({
                success: true,
                duplicate_blocked: true,
                phone: cleanPhone,
                candidate_id: targetCandidateId,
                reason: sentReason
            }));
            await client.destroy();
            process.exit(0);
        }

        log("Resolving WhatsApp recipient ID for +" + cleanPhone + "...");

        try {
            const numberDetails = await client.getNumberId(cleanPhone);
            if (!numberDetails) {
                log("Failed: +" + cleanPhone + " is not registered on WhatsApp.");
                console.log(JSON.stringify({ success: false, not_on_whatsapp: true, phone: cleanPhone }));
                await client.destroy();
                process.exit(1);
            }
            const targetId = numberDetails._serialized;

            // Final pre-flight check right before dispatch
            const finalCheck = isAlreadySent(cleanPhone, targetCandidateId);
            if (finalCheck) {
                log("🛑 [FINAL PRE-FLIGHT BLOCK] Detected prior dispatch right before send: " + finalCheck + ". Aborting send!");
                await client.destroy();
                process.exit(0);
            }

            log("Sending autonomous message to +" + cleanPhone + " (target ID: " + targetId + ")...");
            const sendResult = await client.sendMessage(targetId, targetMessage);
            const msgId = sendResult && sendResult.id ? sendResult.id._serialized : "sent_ok";
            log("Message successfully dispatched to +" + cleanPhone + "! (ID: " + msgId + ")");

            recordSent(cleanPhone, targetCandidateId, targetName, msgId);

            console.log(JSON.stringify({
                success: true,
                phone: cleanPhone,
                message_id: msgId,
                timestamp: new Date().toISOString()
            }));

            await new Promise(r => setTimeout(r, 3000));
            await client.destroy();
            process.exit(0);
        } catch (err) {
            log("Failed to send message to +" + cleanPhone + ": " + err.message);
            console.log(JSON.stringify({ success: false, error: err.message, phone: cleanPhone }));
            await client.destroy();
            process.exit(1);
        }
    }

    if (isDaemonMode) {
        log("Daemon mode active. Listening for outbound requests in queue with STRICT ONCE-ONLY FIREWALL...");
        startQueuePoller();
    }
});

function startQueuePoller() {
    const queueFile = path.join(__dirname, "whatsapp_outbox_queue.json");
    let isProcessing = false;

    setInterval(async () => {
        if (isProcessing) return;
        if (!fs.existsSync(queueFile)) return;
        try {
            const raw = fs.readFileSync(queueFile, "utf-8");
            const queue = JSON.parse(raw);
            if (Array.isArray(queue) && queue.length > 0) {
                isProcessing = true;
                const item = queue.shift();
                atomicWriteJson(queueFile, queue);

                const { phone, message, candidate_id, name } = item;
                const rawPhone = String(phone || "").trim();
                let cleanPhone = rawPhone.replace(/[^0-9]/g, "");
                if (cleanPhone.length === 10 && !rawPhone.startsWith("+") && !cleanPhone.startsWith("65") && !cleanPhone.startsWith("60") && !cleanPhone.startsWith("1")) {
                    cleanPhone = "91" + cleanPhone;
                }

                if (!cleanPhone || cleanPhone.length < 10 || !message) {
                    log("[Daemon] Skipping invalid queue item: " + JSON.stringify(item));
                    isProcessing = false;
                    return;
                }

                // STRICT ONCE-ONLY DEDUPLICATION FIREWALL
                let sentReason = false;
                try {
                    sentReason = isAlreadySent(cleanPhone, candidate_id);
                } catch (errReg) {
                    log("🛑 [STRICT DEDUPLICATION FIREWALL] Error checking registry: " + errReg.message + ". FAILING CLOSED. Item dropped to protect account.");
                    isProcessing = false;
                    return;
                }

                if (sentReason) {
                    log("🛑 [STRICT DEDUPLICATION FIREWALL] BLOCKED duplicate WhatsApp send to +" + cleanPhone + " / PID " + (candidate_id || 'N/A') + " (" + (name || 'Unknown') + "). Reason: " + sentReason + ". Dropping item permanently.");
                    isProcessing = false;
                    return;
                }

                // Pre-reserve in session set to prevent any microsecond race condition
                sentSessionSet.add(cleanPhone.slice(-10));
                if (candidate_id) sentSessionSet.add(String(candidate_id).trim());

                log("[Daemon] Resolving recipient ID for " + (name || candidate_id) + " (+" + cleanPhone + ")...");
                try {
                    const numberDetails = await client.getNumberId(cleanPhone);
                    if (!numberDetails) {
                        log("[Daemon] Notice: +" + cleanPhone + " is NOT registered on WhatsApp. Skipping send.");
                        recordSent(cleanPhone, candidate_id, name, "not_on_whatsapp");
                        isProcessing = false;
                        return;
                    }
                    const targetId = numberDetails._serialized;

                    // Final pre-flight sanity check
                    const finalCheck = isAlreadySent(cleanPhone, candidate_id);
                    if (finalCheck && !finalCheck.includes("In-memory session set")) {
                        log("🛑 [FINAL PRE-FLIGHT BLOCK] Detected prior dispatch right before send: " + finalCheck + ". Aborting send!");
                        isProcessing = false;
                        return;
                    }

                    log("[Daemon] Dispatched to +" + cleanPhone + " (target: " + targetId + ")...");
                    const sendResult = await client.sendMessage(targetId, message);
                    const msgId = sendResult && sendResult.id ? sendResult.id._serialized : "sent_ok";
                    log("[Daemon] Dispatched to +" + cleanPhone + " successfully. (ID: " + msgId + ")");

                    recordSent(cleanPhone, candidate_id, name, msgId);

                    // Add human jitter pause (12-20s) between messages to protect account from rate-limiting
                    const jitterMs = 12000 + Math.floor(Math.random() * 8000);
                    log("[Daemon] Anti-ban pacing: sleeping " + (jitterMs / 1000).toFixed(1) + "s before next dispatch...");
                    await new Promise(r => setTimeout(r, jitterMs));
                } catch (e) {
                    log("[Daemon] Error sending to +" + cleanPhone + ": " + e.message);
                } finally {
                    isProcessing = false;
                }
            }
        } catch (e) {
            log("[Daemon] Queue processing error: " + e.message);
            isProcessing = false;
        }
    }, 5000);
}

// Clean stale Chromium Singleton locks if any
const sessionPath = path.join(SESSION_DIR, "session");
["SingletonLock", "SingletonCookie", "SingletonSocket"].forEach(f => {
    const lockPath = path.join(sessionPath, f);
    try {
        if (fs.existsSync(lockPath)) fs.unlinkSync(lockPath);
    } catch (e) {}
});

process.on("SIGINT", async () => {
    log("Received SIGINT. Shutting down WhatsApp client...");
    try { await client.destroy(); } catch (e) {}
    process.exit(0);
});
process.on("SIGTERM", async () => {
    log("Received SIGTERM. Shutting down WhatsApp client...");
    try { await client.destroy(); } catch (e) {}
    process.exit(0);
});

module.exports = {
    isAlreadySent,
    loadSentRegistry,
    recordSent,
    atomicWriteJson
};

if (require.main === module) {
    log("Starting WhatsApp Web client initialization with Strict Once-Only Firewall...");
    client.initialize();
}
