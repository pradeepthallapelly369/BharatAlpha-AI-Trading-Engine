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
    console.log("=== CLIENT READY ===");
    const page = client.pupPage;

    // 1. Check for modal and click Continue
    const clicked = await page.evaluate(() => {
        const buttons = Array.from(document.querySelectorAll('button, div[role="button"]'));
        for (const b of buttons) {
            if (b.innerText && b.innerText.trim().toLowerCase() === 'continue') {
                b.click();
                return 'Clicked Continue';
            }
        }
        const closeBtn = document.querySelector('span[data-icon="x"]');
        if (closeBtn) {
            closeBtn.closest('button, div[role="button"]')?.click();
            return 'Clicked X button';
        }
        return 'No button found';
    });
    console.log("Evaluate result:", clicked);

    await new Promise(r => setTimeout(r, 2000));

    // Screenshot after dismiss
    const screenshotPath = "/home/upc/.gemini/antigravity-ide/brain/8326398e-2d41-4c94-989f-962e335b3a8c/whatsapp_after_modal.png";
    await page.screenshot({ path: screenshotPath });
    console.log("Saved after-modal screenshot to:", screenshotPath);

    await client.destroy();
    process.exit(0);
});

client.initialize();
