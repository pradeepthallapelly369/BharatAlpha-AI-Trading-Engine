#!/usr/bin/env node
const { Client, LocalAuth } = require("whatsapp-web.js");
const qrcode = require("qrcode-terminal");
const fs = require("fs");
const path = require("path");

const SESSION_DIR = path.join(__dirname, ".wwebjs_auth");
const STATUS_FILE = path.join(__dirname, "status.json");
const LOG_FILE = path.join(__dirname, "whatsapp_bridge.log");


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

const args = process.argv.slice(2);
const isStatusCheck = args.includes("--status");
const isSendMode = args.includes("--send");
const isDaemonMode = args.includes("--daemon");

let targetPhone = null;
let targetMessage = null;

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
}

const client = new Client({
    authStrategy: new LocalAuth({
        dataPath: SESSION_DIR
    }),
    puppeteer: {
        executablePath: "/usr/bin/google-chrome",
        headless: true,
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

client.on("qr", (qr) => {
    log(">>> WhatsApp QR Code generated. Link a Device in WhatsApp Settings:");
    qrcode.generate(qr, { small: true });
    
    fs.writeFileSync(path.join(__dirname, "latest_qr.txt"), qr);
    fs.writeFileSync(STATUS_FILE, JSON.stringify({
        authenticated: false,
        status: "awaiting_qr_scan",
        updated_at: new Date().toISOString()
    }, null, 2));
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

        let cleanPhone = targetPhone;
        if (cleanPhone.length === 10) {
            cleanPhone = "91" + cleanPhone;
        }

        log("Resolving WhatsApp recipient ID for +" + cleanPhone + "...");

        try {
            const numberDetails = await client.getNumberId(cleanPhone);
            const targetId = cleanPhone + "@c.us"; // ALWAYS send to phone@c.us, NEVER @lid
            
            log("Sending autonomous message to +" + cleanPhone + " (target ID: " + targetId + ")...");
            const sendResult = await client.sendMessage(targetId, targetMessage);
            const msgId = sendResult && sendResult.id ? sendResult.id._serialized : "sent_ok";
            log("Message successfully dispatched to +" + cleanPhone + "! (ID: " + msgId + ")");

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
    setInterval(async () => {
        if (!fs.existsSync(queueFile)) return;
        try {
            const raw = fs.readFileSync(queueFile, "utf-8");
            const queue = JSON.parse(raw);
            if (Array.isArray(queue) && queue.length > 0) {
                const item = queue.shift();
                fs.writeFileSync(queueFile, JSON.stringify(queue, null, 2));

                const { phone, message, candidate_id, name } = item;
                let cleanPhone = (phone || "").replace(/[^0-9]/g, "");
                if (cleanPhone.length === 10) cleanPhone = "91" + cleanPhone;

                if (cleanPhone && message) {
                    log("[Daemon] Resolving recipient ID for " + (name || candidate_id) + " (+" + cleanPhone + ")...");
                    try {
                        const numberDetails = await client.getNumberId(cleanPhone);
                        const targetId = cleanPhone + "@c.us"; // ALWAYS send to phone@c.us, NEVER @lid
                        log("[Daemon] Dispatched to +" + cleanPhone + " (target: " + targetId + ")...");
                        await client.sendMessage(targetId, message);
                        log("[Daemon] Dispatched to +" + cleanPhone + " successfully.");
                    } catch (e) {
                        log("[Daemon] Error sending to +" + cleanPhone + ": " + e.message);
                    }
                }
            }
        } catch (e) {
            log("[Daemon] Queue processing error: " + e.message);
        }
    }, 10000);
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
