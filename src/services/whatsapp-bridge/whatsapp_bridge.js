#!/usr/bin/env node
const { Client, LocalAuth } = require("whatsapp-web.js");
const qrcode = require("qrcode-terminal");
const fs = require("fs");
const path = require("path");

const SESSION_DIR = path.join(__dirname, ".wwebjs_auth");
const STATUS_FILE = path.join(__dirname, "status.json");
const LOG_FILE = path.join(__dirname, "whatsapp_bridge.log");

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

        const chatId = cleanPhone + "@c.us";
        log("Checking if +" + cleanPhone + " is registered on WhatsApp...");

        try {
            const isRegistered = await client.isRegisteredUser(chatId);
            if (!isRegistered) {
                log("Warning: +" + cleanPhone + " is not registered on WhatsApp.");
                console.log(JSON.stringify({ success: false, error: "number_not_registered", phone: cleanPhone }));
                await client.destroy();
                process.exit(2);
            }

            log("Sending autonomous message to +" + cleanPhone + "...");
            const sendResult = await client.sendMessage(chatId, targetMessage);
            log("Message successfully dispatched to +" + cleanPhone + "! (ID: " + sendResult.id._serialized + ")");

            console.log(JSON.stringify({
                success: true,
                phone: cleanPhone,
                message_id: sendResult.id._serialized,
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
                    log("[Daemon] Sending message to " + (name || candidate_id) + " (+" + cleanPhone + ")...");
                    const chatId = cleanPhone + "@c.us";
                    try {
                        const isReg = await client.isRegisteredUser(chatId);
                        if (isReg) {
                            await client.sendMessage(chatId, message);
                            log("[Daemon] Dispatched to +" + cleanPhone + " successfully.");
                        } else {
                            log("[Daemon] +" + cleanPhone + " is not on WhatsApp.");
                        }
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

log("Starting WhatsApp Web client initialization...");
client.initialize();
