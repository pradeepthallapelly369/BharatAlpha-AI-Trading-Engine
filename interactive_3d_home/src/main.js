import * as THREE from "three";
import { ARCHITECTURAL_PROJECT } from "./core/ArchitecturalSpecs.js";
import { SoundController } from "./audio/SoundController.js";
import { LightingSystem } from "./scene/LightingSystem.js";
import { HouseBuilder } from "./scene/HouseBuilder.js";
import { CameraManager } from "./controls/CameraManager.js";
import { MeasureTool } from "./tools/MeasureTool.js";
import { MaterialCustomizer } from "./tools/MaterialCustomizer.js";
import { PanoramaTour } from "./tour/PanoramaTour.js";
import { DiagnosticSuite } from "./testing/DiagnosticSuite.js";

class LuxeHomeApp {
  constructor() {
    this.container = document.getElementById("canvas-container");
    this.activeRoom = ARCHITECTURAL_PROJECT.rooms[0];
    this.lastTime = performance.now();

    this.initThree();
    this.initSystems();
    this.initUI();
    this.initMinimap();
    this.initRaycasting();
    this.runInitialDiagnostics();
    this.animate();
  }

  initThree() {
    // 1. Scene
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0xdce7f0);
    this.scene.fog = new THREE.FogExp2(0xdce7f0, 0.015);

    // 2. Camera
    this.camera = new THREE.PerspectiveCamera(
      45,
      window.innerWidth / window.innerHeight,
      0.1,
      200
    );

    // 3. Renderer with ACES Filmic Tone Mapping & PCF Soft Shadows
    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      preserveDrawingBuffer: true,
      powerPreference: "high-performance"
    });
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.15;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.container.appendChild(this.renderer.domElement);

    // Window resize
    window.addEventListener("resize", () => {
      this.camera.aspect = window.innerWidth / window.innerHeight;
      this.camera.updateProjectionMatrix();
      this.renderer.setSize(window.innerWidth, window.innerHeight);
    });
  }

  initSystems() {
    this.sound = new SoundController();
    this.lighting = new LightingSystem(this.scene);
    this.house = new HouseBuilder(this.scene, this.sound);
    this.cameraManager = new CameraManager(this.camera, this.renderer.domElement, this.house, this.sound);
    this.measureTool = new MeasureTool(this.scene, this.camera, this.renderer.domElement);
    this.materialCustomizer = new MaterialCustomizer(this.house);
    
    this.tour = new PanoramaTour(document.body, (selectedRoom) => {
      this.setActiveRoom(selectedRoom);
    });

    this.diagnostics = new DiagnosticSuite(this);
  }

  initUI() {
    // Mode Switcher Tabs
    const tabOrbit = document.getElementById("tabOrbit");
    const tabFPS = document.getElementById("tabFPS");
    const tabPlan = document.getElementById("tabPlan");
    const tabTour = document.getElementById("tabTour");
    const fpsInstructions = document.getElementById("fpsInstructions");

    const clearActiveTabs = () => {
      [tabOrbit, tabFPS, tabPlan, tabTour].forEach(t => t.classList.remove("active"));
    };

    tabOrbit.addEventListener("click", () => {
      clearActiveTabs();
      tabOrbit.classList.add("active");
      fpsInstructions.style.display = "none";
      this.cameraManager.setMode("orbit");
    });

    tabFPS.addEventListener("click", () => {
      clearActiveTabs();
      tabFPS.classList.add("active");
      fpsInstructions.style.display = "flex";
      this.cameraManager.setMode("fps");
    });

    tabPlan.addEventListener("click", () => {
      clearActiveTabs();
      tabPlan.classList.add("active");
      fpsInstructions.style.display = "none";
      this.cameraManager.setMode("plan");
    });

    tabTour.addEventListener("click", () => {
      this.tour.openRoom(this.activeRoom);
    });

    // Room Quick Selector Dropdown
    const select = document.getElementById("roomQuickSelect");
    ARCHITECTURAL_PROJECT.rooms.forEach(room => {
      const opt = document.createElement("option");
      opt.value = room.id;
      opt.textContent = `${room.number}. ${room.name}`;
      select.appendChild(opt);
    });

    select.addEventListener("change", (e) => {
      const room = ARCHITECTURAL_PROJECT.rooms.find(r => r.id === e.target.value);
      if (room) {
        this.setActiveRoom(room);
        this.cameraManager.teleportToRoom(room);
      }
    });

    // Lighting Atmosphere buttons
    document.querySelectorAll("[data-light]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-light]").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        this.lighting.setPreset(btn.dataset.light);
      });
    });

    // Wall toggles
    const btnCutaway = document.getElementById("btnCutaway");
    const btnFullWalls = document.getElementById("btnFullWalls");
    const btnCeiling = document.getElementById("btnCeiling");

    btnCutaway.addEventListener("click", () => {
      btnCutaway.classList.add("active");
      btnFullWalls.classList.remove("active");
      btnCeiling.classList.remove("active");
      this.house.setCutawayMode(true);
    });

    btnFullWalls.addEventListener("click", () => {
      btnFullWalls.classList.add("active");
      btnCutaway.classList.remove("active");
      this.house.setCutawayMode(false);
    });

    btnCeiling.addEventListener("click", () => {
      const shown = this.house.toggleCeiling();
      btnCeiling.classList.toggle("active", shown);
    });

    // Room HUD buttons
    document.getElementById("btnEnterRoomFPS").addEventListener("click", () => {
      clearActiveTabs();
      tabFPS.classList.add("active");
      fpsInstructions.style.display = "flex";
      this.cameraManager.setMode("fps");
      this.cameraManager.teleportToRoom(this.activeRoom);
    });

    document.getElementById("btnOpenPhotoTour").addEventListener("click", () => {
      this.tour.openRoom(this.activeRoom);
    });

    // Measure Tool
    const btnMeasure = document.getElementById("btnMeasure");
    const measureHud = document.getElementById("measureHud");
    const measureStatus = document.getElementById("measureStatus");
    const measureResult = document.getElementById("measureResult");
    const measureClearBtn = document.getElementById("measureClearBtn");

    btnMeasure.addEventListener("click", () => {
      const active = !this.measureTool.isActive;
      btnMeasure.classList.toggle("active", active);
      measureHud.style.display = active ? "block" : "none";

      if (active) {
        this.measureTool.activate((res) => {
          if (res.status === "point_a_selected") {
            measureStatus.textContent = "Point A recorded. Now click Point B to calculate distance.";
            measureResult.textContent = "-- ' -- \"";
          } else if (res.status === "measured") {
            measureStatus.textContent = "Dimension measured:";
            measureResult.textContent = `${res.distanceFt} (${res.distanceM} m)`;
          }
        });
      } else {
        this.measureTool.deactivate();
      }
    });

    measureClearBtn.addEventListener("click", () => {
      this.measureTool.clear();
      measureStatus.textContent = "Click two points in 3D to measure exact distance.";
      measureResult.textContent = "-- ' -- \" (0.00 m)";
    });

    // Material Studio Drawer
    const btnMaterials = document.getElementById("btnMaterials");
    const materialDrawer = document.getElementById("materialDrawer");
    const closeMaterialDrawer = document.getElementById("closeMaterialDrawer");

    btnMaterials.addEventListener("click", () => {
      materialDrawer.classList.toggle("hidden");
      btnMaterials.classList.toggle("active", !materialDrawer.classList.contains("hidden"));
    });

    closeMaterialDrawer.addEventListener("click", () => {
      materialDrawer.classList.add("hidden");
      btnMaterials.classList.remove("active");
    });

    document.querySelectorAll("[data-floor]").forEach(card => {
      card.addEventListener("click", () => {
        document.querySelectorAll("[data-floor]").forEach(c => c.classList.remove("active"));
        card.classList.add("active");
        this.materialCustomizer.setFloorMaterial(card.dataset.floor);
      });
    });

    document.querySelectorAll("[data-color]").forEach(swatch => {
      swatch.addEventListener("click", () => {
        document.querySelectorAll("[data-color]").forEach(s => s.classList.remove("active"));
        swatch.classList.add("active");
        this.materialCustomizer.setWallColor(parseInt(swatch.dataset.color));
      });
    });

    // Master Light Toggle
    const btnMasterLight = document.getElementById("btnMasterLight");
    btnMasterLight.addEventListener("click", () => {
      const on = this.lighting.toggleAllLights();
      this.sound.playSwitch();
      btnMasterLight.classList.toggle("active", on);
    });

    // Audio Ambient Toggle
    const btnAudio = document.getElementById("btnAudio");
    btnAudio.addEventListener("click", () => {
      const playing = this.sound.toggleAmbient();
      btnAudio.classList.toggle("active", playing);
    });

    // Diagnostics Modal
    const btnDiagnostics = document.getElementById("btnDiagnostics");
    const diagModal = document.getElementById("diagModal");
    const closeDiagBtn = document.getElementById("closeDiagBtn");
    const diagBackdrop = document.getElementById("diagBackdrop");
    const btnReRunDiag = document.getElementById("btnReRunDiag");

    const openDiag = () => {
      diagModal.classList.remove("hidden");
      this.renderDiagnosticsReport();
    };

    btnDiagnostics.addEventListener("click", openDiag);
    closeDiagBtn.addEventListener("click", () => diagModal.classList.add("hidden"));
    diagBackdrop.addEventListener("click", () => diagModal.classList.add("hidden"));
    btnReRunDiag.addEventListener("click", () => this.renderDiagnosticsReport());

    // Update Room HUD Initially
    this.updateRoomHud();
  }

  setActiveRoom(room) {
    this.activeRoom = room;
    document.getElementById("roomQuickSelect").value = room.id;
    this.updateRoomHud();
  }

  updateRoomHud() {
    const room = this.activeRoom;
    document.getElementById("roomHudBadge").textContent = `ROOM ${room.number}`;
    document.getElementById("roomHudTitle").textContent = room.name;
    document.getElementById("roomHudDims").textContent = `${room.dimensionsFt} • ${room.areaSqFt} Sq.Ft (${(room.areaSqFt * 0.0929).toFixed(1)} m²)`;
    document.getElementById("roomHudDesc").textContent = room.description;

    const tags = document.getElementById("roomHudTags");
    tags.innerHTML = room.features.map(f => `<span class="room-hud-tag">${f}</span>`).join("");
  }

  initRaycasting() {
    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();

    this.renderer.domElement.addEventListener("click", (e) => {
      if (this.measureTool.isActive) {
        this.measureTool.handleClick(e, [this.house.floorsGroup, this.house.wallsGroup]);
        return;
      }

      const rect = this.renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouse, this.camera);

      // Check if clicking an interactive door
      const doorHits = raycaster.intersectObjects(this.house.doorsGroup.children, true);
      if (doorHits.length > 0) {
        let current = doorHits[0].object;
        while (current.parent && current.parent !== this.house.doorsGroup) {
          current = current.parent;
        }
        if (current.userData?.pivot) {
          this.house.interactDoor(current);
          return;
        }
      }

      // Check if clicking a floor
      const floorHits = raycaster.intersectObjects(this.house.floorsGroup.children, true);
      if (floorHits.length > 0) {
        const room = floorHits[0].object.userData?.room;
        if (room) {
          this.setActiveRoom(room);
        }
      }
    });
  }

  initMinimap() {
    this.minimapCanvas = document.getElementById("minimap-canvas");
    this.minimapCtx = this.minimapCanvas.getContext("2d");

    // Click on minimap to teleport
    this.minimapCanvas.addEventListener("click", (e) => {
      const rect = this.minimapCanvas.getBoundingClientRect();
      const clickX = e.clientX - rect.left;
      const clickY = e.clientY - rect.top;

      // Transform from canvas pixel to 3D world coord
      const worldX = (clickX - 95) / 7.5;
      const worldZ = (clickY - 75) / 7.5;

      // Find nearest room
      let nearest = null;
      let minDist = Infinity;
      ARCHITECTURAL_PROJECT.rooms.forEach(r => {
        const d = Math.hypot(r.center.x - worldX, r.center.z - worldZ);
        if (d < minDist) {
          minDist = d;
          nearest = r;
        }
      });

      if (nearest) {
        this.setActiveRoom(nearest);
        this.cameraManager.teleportToRoom(nearest);
      }
    });
  }

  updateMinimap() {
    if (!this.minimapCtx) return;
    const ctx = this.minimapCtx;
    const w = this.minimapCanvas.width;
    const h = this.minimapCanvas.height;

    ctx.clearRect(0, 0, w, h);

    // Background
    ctx.fillStyle = "#111622";
    ctx.fillRect(0, 0, w, h);

    // Center offset & scale
    const cx = 95;
    const cy = 75;
    const scale = 7.5;

    // Draw all rooms
    ARCHITECTURAL_PROJECT.rooms.forEach(room => {
      const rx = cx + (room.center.x - room.widthM / 2) * scale;
      const ry = cy + (room.center.z - room.depthM / 2) * scale;
      const rw = room.widthM * scale;
      const rh = room.depthM * scale;

      const isCurrent = this.activeRoom && this.activeRoom.id === room.id;
      ctx.fillStyle = isCurrent ? "rgba(0, 229, 255, 0.25)" : "rgba(255, 255, 255, 0.08)";
      ctx.fillRect(rx, ry, rw, rh);

      ctx.strokeStyle = isCurrent ? "#00e5ff" : "rgba(255, 255, 255, 0.2)";
      ctx.lineWidth = isCurrent ? 1.5 : 1.0;
      ctx.strokeRect(rx, ry, rw, rh);

      // Room number
      ctx.fillStyle = isCurrent ? "#00e5ff" : "#999";
      ctx.font = "bold 9px sans-serif";
      ctx.fillText(room.number, rx + 4, ry + 12);
    });

    // Draw camera position & viewing cone
    const camX = cx + this.camera.position.x * scale;
    const camY = cy + this.camera.position.z * scale;

    // Direction vector
    const dir = new THREE.Vector3();
    this.camera.getWorldDirection(dir);
    const angle = Math.atan2(dir.z, dir.x);

    // Viewing cone
    ctx.fillStyle = "rgba(0, 229, 255, 0.15)";
    ctx.beginPath();
    ctx.moveTo(camX, camY);
    ctx.arc(camX, camY, 24, angle - 0.4, angle + 0.4);
    ctx.closePath();
    ctx.fill();

    // Camera dot
    ctx.fillStyle = "#00e5ff";
    ctx.beginPath();
    ctx.arc(camX, camY, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }

  runInitialDiagnostics() {
    const report = this.diagnostics.runAllTests();
    console.log("Senior Architect & IT Diagnostic Report:", report);
  }

  renderDiagnosticsReport() {
    const report = this.diagnostics.runAllTests();
    const body = document.getElementById("diagResultsBody");
    body.innerHTML = "";

    report.levels.forEach(lvl => {
      const block = document.createElement("div");
      block.className = "diag-level-block";
      block.innerHTML = `
        <div class="diag-level-title">Level ${lvl.level}: ${lvl.name}</div>
        ${lvl.checks.map(c => `
          <div class="diag-check-row">
            <div>
              <strong>${c.name}</strong>
              <div style="font-size: 0.75rem; color: #888;">${c.details}</div>
            </div>
            <span class="diag-badge-pass">${c.passed ? "PASS" : "FAIL"}</span>
          </div>
        `).join("")}
      `;
      body.appendChild(block);
    });
  }

  animate() {
    requestAnimationFrame(() => this.animate());

    const now = performance.now();
    const delta = Math.min((now - this.lastTime) / 1000, 0.1);
    this.lastTime = now;
    this.house.update(delta);
    this.cameraManager.update(delta);
    this.updateMinimap();
    this.renderer.render(this.scene, this.camera);
  }
}

// Bootstrap application on DOM ready
window.addEventListener("DOMContentLoaded", () => {
  window.app = new LuxeHomeApp();
});