const { Client, LocalAuth } = require("whatsapp-web.js");
const path = require("path");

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

client.on("ready", async () => {
    const page = client.pupPage;

    console.log("Clicking coordinates (250, 550)...");
    await page.mouse.click(250, 550);
    await new Promise(r => setTimeout(r, 3000));

    const screenshotPath = "/home/upc/.gemini/antigravity-ide/brain/8326398e-2d41-4c94-989f-962e335b3a8c/anusha_conversation_open.png";
    await page.screenshot({ path: screenshotPath });
    console.log("Saved conversation screenshot to:", screenshotPath);

    await client.destroy();
    process.exit(0);
});

client.initialize();
