import puppeteer from "puppeteer-core";
import fs from "fs";

async function main() {
  console.log("=== STARTING ARCHITECTURAL VERIFICATION AND IMAGE CAPTURE ===");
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

  console.log("Navigating to http://127.0.0.1:5174/...");
  await page.goto("http://127.0.0.1:5174/", { waitUntil: "networkidle2", timeout: 10000 }).catch(() => {});
  
  await new Promise(r => setTimeout(r, 2000));

  const diag = await page.evaluate(() => {
    return window.app ? window.app.diagnostics.runAllTests() : null;
  });
  console.log("DIAGNOSTICS_SUCCESS:", diag ? diag.success : false);
  console.log("DIAGNOSTICS_SUMMARY:", diag ? diag.summary : "App unavailable");

  // 1. Capture 3D Dollhouse
  const img1 = await page.evaluate(() => {
    return window.app.renderer.domElement.toDataURL("image/png");
  });
  if (img1) {
    const b64 = img1.replace(/^data:image\/png;base64,/, "");
    fs.writeFileSync("public/assets/test_dollhouse_view.png", Buffer.from(b64, "base64"));
    console.log("✓ Generated test_dollhouse_view.png");
  }

  // 2. Capture Night Mode
  await page.evaluate(() => {
    window.app.lighting.setPreset("night");
  });
  await new Promise(r => setTimeout(r, 500));
  const img2 = await page.evaluate(() => {
    return window.app.renderer.domElement.toDataURL("image/png");
  });
  if (img2) {
    const b64 = img2.replace(/^data:image\/png;base64,/, "");
    fs.writeFileSync("public/assets/test_night_lighting.png", Buffer.from(b64, "base64"));
    console.log("✓ Generated test_night_lighting.png");
  }

  // 3. Capture Blueprint Plan Mode
  await page.evaluate(() => {
    window.app.cameraManager.setMode("plan");
    window.app.camera.position.set(-0.5, 26, 0.501);
    window.app.camera.lookAt(-0.5, 0, 0.5);
  });
  await new Promise(r => setTimeout(r, 500));
  const img3 = await page.evaluate(() => {
    return window.app.renderer.domElement.toDataURL("image/png");
  });
  if (img3) {
    const b64 = img3.replace(/^data:image\/png;base64,/, "");
    fs.writeFileSync("public/assets/test_blueprint_plan.png", Buffer.from(b64, "base64"));
    console.log("✓ Generated test_blueprint_plan.png");
  }

  await browser.close();
  console.log("=== COMPLETED SUCCESSFUL RUN! ===");
}

main().catch(err => {
  console.error("Error:", err);
  process.exit(1);
});