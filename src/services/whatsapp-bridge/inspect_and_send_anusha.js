const { Client, LocalAuth } = require("whatsapp-web.js");
const path = require("path");
const fs = require("fs");

const SESSION_DIR = path.join(__dirname, ".wwebjs_auth");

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
    console.log("ERROR: QR code generated, not authenticated!");
    process.exit(1);
});

client.on("ready", async () => {
    console.log("=== WHATSAPP CLIENT READY ===");
    const myNumber = client.info && client.info.wid ? client.info.wid.user : "unknown";
    console.log("Connected WhatsApp Number:", myNumber);

    const targetPhone = "919963128065";
    console.log("\n1. Checking getNumberId for " + targetPhone + "...");
    try {
        const numId = await client.getNumberId(targetPhone);
        console.log("getNumberId result:", JSON.stringify(numId, null, 2));
    } catch (e) {
        console.log("getNumberId error:", e.message);
    }

    console.log("\n2. Checking isRegisteredUser for " + targetPhone + "@c.us...");
    try {
        const isReg = await client.isRegisteredUser(targetPhone + "@c.us");
        console.log("isRegisteredUser result:", isReg);
    } catch (e) {
        console.log("isRegisteredUser error:", e.message);
    }

    console.log("\n3. Listing recent 10 chats...");
    try {
        const chats = await client.getChats();
        console.log("Total chats:", chats.length);
        for (let i = 0; i < Math.min(10, chats.length); i++) {
            const c = chats[i];
            console.log(`Chat ${i+1}: ${c.name || 'Unknown'} | id: ${c.id._serialized} | unread: ${c.unreadCount}`);
            if (c.lastMessage) {
                console.log(`   Last msg: ${c.lastMessage.body ? c.lastMessage.body.substring(0, 50) : ''}... | fromMe: ${c.lastMessage.fromMe} | ack: ${c.lastMessage.ack}`);
            }
        }
    } catch (e) {
        console.log("getChats error:", e.message);
    }

    const message = 
`Hello!

This is Pradeep Thallapelly from Shaadi.com.

You can view my complete profile here:
🔗 https://my.shaadi.com/profile?profileid=MSHj5543545

Thank you so much for your kind response and for suggesting we take the conversation forward. Reaching out directly here on WhatsApp as messages on the portal can often experience delays.

I am a Senior Data Engineer based in Hyderabad (working remotely). Would be delighted to share any additional details you or your family might need, or arrange a convenient time for an introductory call.

Looking forward to speaking with you and your family!

Warm regards,
Pradeep Thallapelly`;

    console.log("\n4. Dispatching message to " + targetPhone + "@c.us...");
    try {
        const result = await client.sendMessage(targetPhone + "@c.us", message);
        console.log("sendMessage returned:");
        console.log("  id:", result.id ? result.id._serialized : "none");
        console.log("  ack:", result.ack);
        console.log("  fromMe:", result.fromMe);
        console.log("  to:", result.to);
        console.log("  body length:", result.body ? result.body.length : 0);
    } catch (e) {
        console.log("sendMessage error:", e.message);
    }

    console.log("\n5. Taking screenshot of WhatsApp Web...");
    try {
        const screenshotPath = "/home/upc/.gemini/antigravity-ide/brain/8326398e-2d41-4c94-989f-962e335b3a8c/whatsapp_anusha_sent.png";
        await client.pupPage.screenshot({ path: screenshotPath });
        console.log("Saved screenshot to:", screenshotPath);
    } catch (e) {
        console.log("Screenshot error:", e.message);
    }

    await new Promise(r => setTimeout(r, 5000));
    console.log("\n=== COMPLETED DIAGNOSTIC & SEND ===");
    await client.destroy();
    process.exit(0);
});

client.initialize();
