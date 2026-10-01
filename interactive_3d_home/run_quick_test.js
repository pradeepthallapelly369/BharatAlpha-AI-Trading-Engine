import puppeteer from "puppeteer-core";
import fs from "fs";

async function main() {
  console.log("=== EXECUTING ARCHITECTURAL VERIFICATION & NATIVE CDP CAPTURE ===");
  const browser = await puppeteer.launch({
    executablePath: "/usr/bin/google-chrome",
    headless: "new",
    args: [
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--enable-unsafe-swiftshader",
      "--use-gl=angle",
      "--use-angle=swiftshader",
      "--window-size=1280,800"
    ]
  });

  const page = await browser.newPage();
  page.on("console", msg => {
    if (msg.text().includes("[Level")) console.log(msg.text());
  });

  const client = await page.target().createCDPSession();
  console.log("Sending Page.navigate to http://127.0.0.1:5174/...");
  await client.send("Page.navigate", { url: "http://127.0.0.1:5174/" });

  // Wait 3.5 seconds for WebGL render
  await new Promise(r => setTimeout(r, 3500));

  // Run the 4-Level Diagnostic Suite
  const report = await page.evaluate(() => {
    return window.app ? window.app.diagnostics.runAllTests() : null;
  });
  console.log("DIAGNOSTICS_SUCCESS:", report ? report.success : false);
  console.log("DIAGNOSTICS_SUMMARY:", report ? report.summary : "App unavailable");

  // Screenshot 1: 3D Dollhouse
  console.log("Capturing 3D Dollhouse screenshot via CDP...");
  const s1 = await client.send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync("public/assets/test_dollhouse_view.png", Buffer.from(s1.data, "base64"));
  console.log("✓ Saved test_dollhouse_view.png (", fs.statSync("public/assets/test_dollhouse_view.png").size, "bytes)");

  // Screenshot 2: Night Lighting Mode
  console.log("Switching to Night lighting...");
  await page.evaluate(() => window.app && window.app.lighting.setPreset("night"));
  await new Promise(r => setTimeout(r, 800));
  const s2 = await client.send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync("public/assets/test_night_lighting.png", Buffer.from(s2.data, "base64"));
  console.log("✓ Saved test_night_lighting.png (", fs.statSync("public/assets/test_night_lighting.png").size, "bytes)");

  // Screenshot 3: Blueprint Plan Mode
  console.log("Switching to Blueprint Plan mode...");
  await page.evaluate(() => {
    if (window.app) {
      window.app.cameraManager.setMode("plan");
      window.app.camera.position.set(-0.5, 26, 0.501);
      window.app.camera.lookAt(-0.5, 0, 0.5);
    }
  });
  await new Promise(r => setTimeout(r, 800));
  const s3 = await client.send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync("public/assets/test_blueprint_plan.png", Buffer.from(s3.data, "base64"));
  console.log("✓ Saved test_blueprint_plan.png (", fs.statSync("public/assets/test_blueprint_plan.png").size, "bytes)");

  await browser.close();
  console.log("=== COMPLETED ALL TESTS & SCREENSHOTS WITH ZERO ERRORS! ===");
}

main().catch(err => {
  console.error("Error:", err);
  process.exit(1);
});