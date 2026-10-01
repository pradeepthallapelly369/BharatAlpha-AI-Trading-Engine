import * as THREE from "three";
import { ARCHITECTURAL_PROJECT } from "../core/ArchitecturalSpecs.js";

export class LightingSystem {
  constructor(scene) {
    this.scene = scene;
    this.roomLights = new Map();
    this.ambientLight = null;
    this.sunLight = null;
    this.hemiLight = null;
    this.currentPreset = "day";
    this.allLightsOn = true;

    this.init();
  }

  init() {
    // Hemispheric Ambient Light (Sky / Ground gradient)
    this.hemiLight = new THREE.HemisphereLight(0xffffff, 0x444444, 0.6);
    this.hemiLight.position.set(0, 50, 0);
    this.scene.add(this.hemiLight);

    // Directional Sunlight with PCF Shadows
    this.sunLight = new THREE.DirectionalLight(0xfff7e6, 1.4);
    this.sunLight.position.set(18, 30, 15);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.width = 2048;
    this.sunLight.shadow.mapSize.height = 2048;
    this.sunLight.shadow.camera.near = 0.5;
    this.sunLight.shadow.camera.far = 70;
    this.sunLight.shadow.camera.left = -20;
    this.sunLight.shadow.camera.right = 20;
    this.sunLight.shadow.camera.top = 20;
    this.sunLight.shadow.camera.bottom = -20;
    this.sunLight.shadow.bias = -0.0005;
    this.scene.add(this.sunLight);

    // Create interior fixtures for every room
    this.createRoomLights();
  }

  createRoomLights() {
    ARCHITECTURAL_PROJECT.rooms.forEach(room => {
      const group = new THREE.Group();
      group.name = `light_group_${room.id}`;

      // Primary ceiling downlight
      const ceilingLight = new THREE.PointLight(
        room.lighting.color,
        room.lighting.intensity * 0.9,
        7.5,
        1.5
      );
      ceilingLight.position.set(room.center.x, 2.7, room.center.z);
      ceilingLight.castShadow = false; // avoid shadow map explosion on WebGL
      group.add(ceilingLight);

      // Subtle ceiling glow mesh (recessed cove lamp look)
      const fixtureGeo = new THREE.CylinderGeometry(0.12, 0.12, 0.03, 16);
      const fixtureMat = new THREE.MeshBasicMaterial({ color: 0xfff9e6 });
      const fixtureMesh = new THREE.Mesh(fixtureGeo, fixtureMat);
      fixtureMesh.position.set(room.center.x, 2.85, room.center.z);
      group.add(fixtureMesh);

      // If room has attached bath or multi-zone, add accent
      if (room.bathCenter) {
        const bathLight = new THREE.PointLight(0xffffff, 0.8, 4.5, 1.6);
        bathLight.position.set(room.bathCenter.x, 2.6, room.bathCenter.z);
        group.add(bathLight);
      }

      this.scene.add(group);
      this.roomLights.set(room.id, {
        group,
        primaryLight: ceilingLight,
        fixture: fixtureMesh,
        originalIntensity: room.lighting.intensity,
        state: true
      });
    });
  }

  setPreset(preset) {
    this.currentPreset = preset;
    switch (preset) {
      case "day":
        this.scene.background = new THREE.Color(0xdce7f0);
        this.scene.fog = new THREE.FogExp2(0xdce7f0, 0.015);
        this.hemiLight.color.setHex(0xffffff);
        this.hemiLight.groundColor.setHex(0x555555);
        this.hemiLight.intensity = 0.65;
        this.sunLight.color.setHex(0xfff7e6);
        this.sunLight.intensity = 1.4;
        this.sunLight.position.set(18, 30, 15);
        this.setAllInteriorIntensity(0.5);
        break;

      case "golden_hour":
        this.scene.background = new THREE.Color(0xdf986c);
        this.scene.fog = new THREE.FogExp2(0xdf986c, 0.018);
        this.hemiLight.color.setHex(0xffd1a4);
        this.hemiLight.groundColor.setHex(0x422615);
        this.hemiLight.intensity = 0.45;
        this.sunLight.color.setHex(0xff8d45);
        this.sunLight.intensity = 1.6;
        this.sunLight.position.set(28, 12, 10);
        this.setAllInteriorIntensity(0.9);
        break;

      case "night":
        this.scene.background = new THREE.Color(0x0a0e17);
        this.scene.fog = new THREE.FogExp2(0x0a0e17, 0.02);
        this.hemiLight.color.setHex(0x1a2638);
        this.hemiLight.groundColor.setHex(0x080c12);
        this.hemiLight.intensity = 0.25;
        this.sunLight.color.setHex(0x38557a);
        this.sunLight.intensity = 0.25;
        this.sunLight.position.set(-15, 25, -15);
        this.setAllInteriorIntensity(1.6);
        break;

      case "midnight":
        this.scene.background = new THREE.Color(0x040609);
        this.scene.fog = new THREE.FogExp2(0x040609, 0.025);
        this.hemiLight.color.setHex(0x0d141e);
        this.hemiLight.groundColor.setHex(0x020305);
        this.hemiLight.intensity = 0.15;
        this.sunLight.intensity = 0.08;
        this.setAllInteriorIntensity(1.9);
        break;
    }
  }

  setAllInteriorIntensity(multiplier) {
    this.roomLights.forEach(item => {
      if (item.state) {
        item.primaryLight.intensity = item.originalIntensity * multiplier;
      }
    });
  }

  toggleRoomLight(roomId) {
    const item = this.roomLights.get(roomId);
    if (!item) return false;
    item.state = !item.state;
    item.primaryLight.visible = item.state;
    item.fixture.material.color.setHex(item.state ? 0xfff9e6 : 0x444444);
    return item.state;
  }

  toggleAllLights() {
    this.allLightsOn = !this.allLightsOn;
    this.roomLights.forEach((item, id) => {
      item.state = this.allLightsOn;
      item.primaryLight.visible = this.allLightsOn;
      item.fixture.material.color.setHex(this.allLightsOn ? 0xfff9e6 : 0x444444);
    });
    return this.allLightsOn;
  }
}