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

// -------------------------------------------------------------
// STRICT ONCE-ONLY SENT REGISTRY
// -------------------------------------------------------------
function loadSentRegistry() {
    try {
        if (fs.existsSync(REGISTRY_FILE)) {
            const raw = fs.readFileSync(REGISTRY_FILE, "utf-8");
            return JSON.parse(raw);
        }
    } catch (e) {
        log("[Registry] Error reading sent registry: " + e.message);
    }
    return { phones: {}, profile_ids: {}, updated_at: new Date().toISOString() };
}

function saveSentRegistry(registry) {
    try {
        registry.updated_at = new Date().toISOString();
        const jsonStr = JSON.stringify(registry, null, 2);
        fs.writeFileSync(REGISTRY_FILE, jsonStr, "utf-8");

        // Sync to auxiliary locations across workspaces
        const altPaths = [
            path.join(__dirname, "../../apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json"),
            "/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry.json",
            "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json",
            "/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry.json",
            "/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json"
        ];
        for (const ap of altPaths) {
            try {
                if (fs.existsSync(path.dirname(ap))) {
                    fs.writeFileSync(ap, jsonStr, "utf-8");
                }
            } catch (err) {}
        }
    } catch (e) {
        log("[Registry] Error saving sent registry: " + e.message);
    }
}

function isAlreadySent(phone, candidateId) {
    const registry = loadSentRegistry();
    const digits = (phone || "").replace(/\D/g, "");
    const phone10 = digits.slice(-10);
    const phone12 = digits.length === 10 ? "91" + digits : digits;

    if (phone10 && registry.phones && (registry.phones[phone10] || registry.phones[phone12])) {
        return true;
    }

    if (candidateId) {
        const pidClean = String(candidateId).trim();
        const pidDigits = pidClean.replace(/\D/g, "");
        if (registry.profile_ids) {
            if (registry.profile_ids[pidClean]) return true;
            if (pidDigits && pidDigits.length >= 6 && registry.profile_ids[pidDigits]) return true;
        }
    }

    return false;
}

function recordSent(phone, candidateId, name, msgId) {
    const registry = loadSentRegistry();
    if (!registry.phones) registry.phones = {};
    if (!registry.profile_ids) registry.profile_ids = {};

    const digits = (phone || "").replace(/\D/g, "");
    const phone10 = digits.slice(-10);
    const phone12 = "91" + phone10;
    const nowIso = new Date().toISOString();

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
        if (!phone10 || phone10.length !== 10) return;
        const phone12 = "91" + phone10;
        const nowIso = new Date().toISOString();

        // 1. Direct synchronous update of shaadi_phone_directory.json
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

        const existing = phoneDir[phone10] || {};
        phoneDir[phone10] = {
            phone: phone10,
            full_phone: "+91 " + phone10,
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

        const phoneDirStr = JSON.stringify(phoneDir, null, 2);
        for (const p of phoneDirPaths) {
            try {
                if (fs.existsSync(path.dirname(p))) {
                    fs.writeFileSync(p, phoneDirStr, "utf-8");
                }
            } catch (e) {}
        }

        // 2. Spawn python crm sync in background to enrich with master and rebuild portal
        const syncScript = "/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/scripts/whatsapp_crm_sync.py";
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
        if (cleanPhone.length === 10 && !rawPhone.startsWith("+") && !cleanPhone.startsWith("65")) {
            cleanPhone = "91" + cleanPhone;
        }

        // STRICT ONCE-ONLY DEDUPLICATION CHECK
        if (isAlreadySent(cleanPhone, targetCandidateId)) {
            log("🛑 [STRICT DEDUPLICATION FIREWALL] BLOCKED duplicate WhatsApp send to +" + cleanPhone + " / PID " + (targetCandidateId || 'N/A') + ". A message was ALREADY sent in history. Aborting send.");
            console.log(JSON.stringify({
                success: true,
                duplicate_blocked: true,
                phone: cleanPhone,
                candidate_id: targetCandidateId,
                reason: "Already sent in history (Strict deduplication policy: once sent, never send again)"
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
        log("Daemon mode active. Listening for outbound requests in queue...");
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
                fs.writeFileSync(queueFile, JSON.stringify(queue, null, 2));

                const { phone, message, candidate_id, name } = item;
                const rawPhone = String(phone || "").trim();
                let cleanPhone = rawPhone.replace(/[^0-9]/g, "");
                if (cleanPhone.length === 10 && !rawPhone.startsWith("+") && !cleanPhone.startsWith("65")) {
                    cleanPhone = "91" + cleanPhone;
                }

                if (!cleanPhone || cleanPhone.length < 10 || !message) {
                    log("[Daemon] Skipping invalid queue item: " + JSON.stringify(item));
                    isProcessing = false;
                    return;
                }

                // STRICT ONCE-ONLY DEDUPLICATION FIREWALL
                if (isAlreadySent(cleanPhone, candidate_id)) {
                    log("🛑 [STRICT DEDUPLICATION FIREWALL] BLOCKED duplicate WhatsApp send to +" + cleanPhone + " / PID " + (candidate_id || 'N/A') + " (" + (name || 'Unknown') + "). A message was ALREADY sent in history. Dropping item permanently.");
                    isProcessing = false;
                    return;
                }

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

log("Starting WhatsApp Web client initialization...");
client.initialize();
