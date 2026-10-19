import puppeteer from "puppeteer-core";
import fs from "fs";

async function runTest() {
  console.log("=== STARTING ARCHITECTURAL VALIDATION & CANVAS CAPTURE ===");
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
  const client = await page.target().createCDPSession();
  await client.send("Page.navigate", { url: "http://127.0.0.1:5174/" });

  await new Promise(r => setTimeout(r, 2500));

  // Run the Senior Architect & IT Diagnostic suite
  const report = await page.evaluate(() => {
    if (!window.app) return null;
    return window.app.diagnostics.runAllTests();
  });
  console.log("Diagnostic Results:", JSON.stringify(report, null, 2));

  // Capture canvas pixels directly via toDataURL
  const dollhouseBase64 = await page.evaluate(() => {
    window.app.renderer.render(window.app.scene, window.app.camera);
    return window.app.renderer.domElement.toDataURL("image/png");
  });
  if (dollhouseBase64 && dollhouseBase64.startsWith("data:image/png;base64,")) {
    const data = dollhouseBase64.replace(/^data:image\/png;base64,/, "");
    fs.writeFileSync("public/assets/test_dollhouse_view.png", Buffer.from(data, "base64"));
    console.log("✓ Successfully saved test_dollhouse_view.png (Size:", fs.statSync("public/assets/test_dollhouse_view.png").size, "bytes)");
  }

  // Switch to Night Lighting
  await page.evaluate(() => {
    window.app.lighting.setPreset("night");
    window.app.renderer.render(window.app.scene, window.app.camera);
  });
  const nightBase64 = await page.evaluate(() => {
    return window.app.renderer.domElement.toDataURL("image/png");
  });
  if (nightBase64 && nightBase64.startsWith("data:image/png;base64,")) {
    const data = nightBase64.replace(/^data:image\/png;base64,/, "");
    fs.writeFileSync("public/assets/test_night_lighting.png", Buffer.from(data, "base64"));
    console.log("✓ Successfully saved test_night_lighting.png (Size:", fs.statSync("public/assets/test_night_lighting.png").size, "bytes)");
  }

  // Switch to Blueprint Plan View
  await page.evaluate(() => {
    window.app.cameraManager.setMode("plan");
    window.app.camera.position.set(-0.5, 26, 0.501);
    window.app.camera.lookAt(-0.5, 0, 0.5);
    window.app.renderer.render(window.app.scene, window.app.camera);
  });
  const planBase64 = await page.evaluate(() => {
    return window.app.renderer.domElement.toDataURL("image/png");
  });
  if (planBase64 && planBase64.startsWith("data:image/png;base64,")) {
    const data = planBase64.replace(/^data:image\/png;base64,/, "");
    fs.writeFileSync("public/assets/test_blueprint_plan.png", Buffer.from(data, "base64"));
    console.log("✓ Successfully saved test_blueprint_plan.png (Size:", fs.statSync("public/assets/test_blueprint_plan.png").size, "bytes)");
  }

  await browser.close();
  console.log("=== COMPLETED ALL ARCHITECTURAL TESTS AND VALIDATIONS! ===");
}

runTest().catch(e => {
  console.error("Test error:", e);
  process.exit(1);
});