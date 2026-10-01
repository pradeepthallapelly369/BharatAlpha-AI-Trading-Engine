import * as THREE from "three";

/**
 * Procedural PBR Texture Synthesizer
 * Generates photorealistic architectural materials matching the reference render.
 */
export class TextureGenerator {
  constructor() {
    this.cache = new Map();
  }

  createMarbleTexture() {
    if (this.cache.has("marble")) return this.cache.get("marble");
    const canvas = document.createElement("canvas");
    canvas.width = 1024;
    canvas.height = 1024;
    const ctx = canvas.getContext("2d");

    // Warm Crema Marfil base
    ctx.fillStyle = "#f3eee5";
    ctx.fillRect(0, 0, 1024, 1024);

    // Subtle stone cloud variations
    for (let i = 0; i < 60; i++) {
      const grad = ctx.createRadialGradient(
        Math.random() * 1024, Math.random() * 1024, 10,
        Math.random() * 1024, Math.random() * 1024, 250 + Math.random() * 300
      );
      grad.addColorStop(0, "rgba(224, 215, 198, 0.35)");
      grad.addColorStop(0.5, "rgba(240, 234, 222, 0.15)");
      grad.addColorStop(1, "rgba(255, 255, 255, 0)");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 1024, 1024);
    }

    // Elegant organic marble veins
    ctx.strokeStyle = "rgba(185, 168, 142, 0.4)";
    ctx.lineWidth = 2.5;
    for (let v = 0; v < 8; v++) {
      ctx.beginPath();
      let x = Math.random() * 1024;
      let y = 0;
      ctx.moveTo(x, y);
      while (y < 1024) {
        y += 15 + Math.random() * 25;
        x += (Math.random() - 0.5) * 40;
        ctx.lineTo(x, y);
      }
      ctx.stroke();
    }

    // Delicate sub-veins
    ctx.strokeStyle = "rgba(205, 190, 165, 0.25)";
    ctx.lineWidth = 1.0;
    for (let v = 0; v < 15; v++) {
      ctx.beginPath();
      let x = Math.random() * 1024;
      let y = Math.random() * 1024;
      ctx.moveTo(x, y);
      for (let s = 0; s < 6; s++) {
        x += (Math.random() - 0.45) * 60;
        y += (Math.random() - 0.45) * 60;
        ctx.lineTo(x, y);
      }
      ctx.stroke();
    }

    // Tile seams (large format 2ft x 2ft luxury marble slabs)
    const tileSize = 256;
    ctx.strokeStyle = "rgba(170, 155, 130, 0.4)";
    ctx.lineWidth = 1.5;
    for (let i = 0; i <= 1024; i += tileSize) {
      ctx.beginPath();
      ctx.moveTo(i, 0); ctx.lineTo(i, 1024);
      ctx.moveTo(0, i); ctx.lineTo(1024, i);
      ctx.stroke();
    }

    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    this.cache.set("marble", tex);
    return tex;
  }

  createWoodPlankTexture(isDark = false) {
    const key = isDark ? "wood_dark" : "wood_light";
    if (this.cache.has(key)) return this.cache.get(key);

    const canvas = document.createElement("canvas");
    canvas.width = 1024;
    canvas.height = 1024;
    const ctx = canvas.getContext("2d");

    const baseColor = isDark ? "#5c3d2e" : "#b88a58";
    ctx.fillStyle = baseColor;
    ctx.fillRect(0, 0, 1024, 1024);

    const plankHeight = 64;
    for (let y = 0; y < 1024; y += plankHeight) {
      // Individual plank shade variation
      const shade = (Math.random() - 0.5) * 20;
      ctx.fillStyle = isDark
        ? `rgb(${90 + shade}, ${60 + shade * 0.7}, ${45 + shade * 0.5})`
        : `rgb(${185 + shade}, ${140 + shade * 0.8}, ${95 + shade * 0.6})`;
      ctx.fillRect(0, y, 1024, plankHeight);

      // Wood grain lines
      ctx.strokeStyle = isDark ? "rgba(45, 25, 15, 0.3)" : "rgba(120, 80, 45, 0.25)";
      for (let g = 0; g < 12; g++) {
        const gy = y + Math.random() * plankHeight;
        ctx.lineWidth = 0.5 + Math.random() * 1.5;
        ctx.beginPath();
        ctx.moveTo(0, gy);
        ctx.bezierCurveTo(340, gy + (Math.random() - 0.5) * 8, 680, gy + (Math.random() - 0.5) * 8, 1024, gy);
        ctx.stroke();
      }

      // Plank bevel line
      ctx.strokeStyle = "rgba(30, 20, 10, 0.5)";
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(1024, y);
      ctx.stroke();

      // Staggered vertical seams
      const offset = (y / plankHeight) % 2 === 0 ? 0 : 256;
      for (let x = offset; x < 1024; x += 512) {
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x, y + plankHeight);
        ctx.stroke();
      }
    }

    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    this.cache.set(key, tex);
    return tex;
  }

  createTileTexture(color = "#33373b", groutColor = "#222528", size = 128) {
    const key = `tile_${color}_${size}`;
    if (this.cache.has(key)) return this.cache.get(key);

    const canvas = document.createElement("canvas");
    canvas.width = 512;
    canvas.height = 512;
    const ctx = canvas.getContext("2d");

    ctx.fillStyle = groutColor;
    ctx.fillRect(0, 0, 512, 512);

    for (let y = 0; y < 512; y += size) {
      for (let x = 0; x < 512; x += size) {
        ctx.fillStyle = color;
        ctx.fillRect(x + 2, y + 2, size - 4, size - 4);

        // subtle stone texture noise
        ctx.fillStyle = "rgba(255, 255, 255, 0.04)";
        for (let n = 0; n < 30; n++) {
          ctx.fillRect(x + 4 + Math.random() * (size - 8), y + 4 + Math.random() * (size - 8), 2, 2);
        }
      }
    }

    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    this.cache.set(key, tex);
    return tex;
  }

  createPaverTexture() {
    if (this.cache.has("paver")) return this.cache.get("paver");
    const canvas = document.createElement("canvas");
    canvas.width = 512;
    canvas.height = 512;
    const ctx = canvas.getContext("2d");

    ctx.fillStyle = "#4a4c50";
    ctx.fillRect(0, 0, 512, 512);

    const pw = 64;
    const ph = 32;
    for (let y = 0; y < 512; y += ph) {
      const shift = ((y / ph) % 2) * (pw / 2);
      for (let x = -shift; x < 512 + pw; x += pw) {
        const v = Math.floor(Math.random() * 25);
        ctx.fillStyle = `rgb(${140 + v}, ${142 + v}, ${145 + v})`;
        ctx.fillRect(x + 2, y + 2, pw - 4, ph - 4);

        // edge highlight
        ctx.fillStyle = "rgba(255, 255, 255, 0.15)";
        ctx.fillRect(x + 2, y + 2, pw - 4, 1.5);
        ctx.fillRect(x + 2, y + 2, 1.5, ph - 4);
      }
    }

    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    this.cache.set("paver", tex);
    return tex;
  }

  createRoadTexture() {
    if (this.cache.has("road")) return this.cache.get("road");
    const canvas = document.createElement("canvas");
    canvas.width = 512;
    canvas.height = 512;
    const ctx = canvas.getContext("2d");

    // Dark asphalt
    ctx.fillStyle = "#2c2e33";
    ctx.fillRect(0, 0, 512, 512);

    // Asphalt aggregate grit
    for (let i = 0; i < 4000; i++) {
      const v = Math.random() > 0.5 ? 255 : 0;
      ctx.fillStyle = `rgba(${v}, ${v}, ${v}, 0.05)`;
      ctx.fillRect(Math.random() * 512, Math.random() * 512, 1.5, 1.5);
    }

    // Dashed road center divider markings
    ctx.fillStyle = "#ffffff";
    const dashLength = 60;
    const dashGap = 40;
    for (let y = 10; y < 512; y += dashLength + dashGap) {
      ctx.fillRect(250, y, 12, dashLength);
    }

    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    this.cache.set("road", tex);
    return tex;
  }

  createGraniteTexture() {
    if (this.cache.has("granite")) return this.cache.get("granite");
    const canvas = document.createElement("canvas");
    canvas.width = 512;
    canvas.height = 512;
    const ctx = canvas.getContext("2d");

    // Deep black galaxy granite
    ctx.fillStyle = "#151618";
    ctx.fillRect(0, 0, 512, 512);

    // Golden / copper / grey mica flakes
    for (let i = 0; i < 800; i++) {
      const isGold = Math.random() > 0.6;
      ctx.fillStyle = isGold ? "rgba(220, 180, 110, 0.8)" : "rgba(200, 210, 220, 0.6)";
      const s = 1 + Math.random() * 2;
      ctx.fillRect(Math.random() * 512, Math.random() * 512, s, s);
    }

    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    this.cache.set("granite", tex);
    return tex;
  }

  createFabricTexture(color = "#dedcd5") {
    const key = `fabric_${color}`;
    if (this.cache.has(key)) return this.cache.get(key);

    const canvas = document.createElement("canvas");
    canvas.width = 256;
    canvas.height = 256;
    const ctx = canvas.getContext("2d");

    ctx.fillStyle = color;
    ctx.fillRect(0, 0, 256, 256);

    ctx.strokeStyle = "rgba(0, 0, 0, 0.06)";
    ctx.lineWidth = 1;
    for (let i = 0; i < 256; i += 4) {
      ctx.beginPath();
      ctx.moveTo(i, 0); ctx.lineTo(i, 256);
      ctx.moveTo(0, i); ctx.lineTo(256, i);
      ctx.stroke();
    }

    const tex = new THREE.CanvasTexture(canvas);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    this.cache.set(key, tex);
    return tex;
  }
}