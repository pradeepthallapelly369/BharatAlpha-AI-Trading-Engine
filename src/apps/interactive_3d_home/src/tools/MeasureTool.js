import * as THREE from "three";
import { mToFt } from "../core/ArchitecturalSpecs.js";

/**
 * Architectural Measurement Tool
 * Allows clicking two points in 3D space to calculate exact distance in ft/inches and meters.
 */
export class MeasureTool {
  constructor(scene, camera, domElement) {
    this.scene = scene;
    this.camera = camera;
    this.domElement = domElement;

    this.isActive = false;
    this.points = [];
    this.raycaster = new THREE.Raycaster();
    this.mouse = new THREE.Vector2();

    this.toolGroup = new THREE.Group();
    this.toolGroup.name = "MeasureToolGroup";
    this.scene.add(this.toolGroup);

    this.lineMesh = null;
    this.markerA = this.createMarker(0x00ffff);
    this.markerB = this.createMarker(0xffcc00);
    this.toolGroup.add(this.markerA);
    this.toolGroup.add(this.markerB);
    this.markerA.visible = false;
    this.markerB.visible = false;

    this.onMeasureCallback = null;
  }

  createMarker(color) {
    const geo = new THREE.SphereGeometry(0.08, 16, 16);
    const mat = new THREE.MeshBasicMaterial({ color, depthTest: false });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.renderOrder = 999;
    return mesh;
  }

  activate(callback) {
    this.isActive = true;
    this.onMeasureCallback = callback;
    this.clear();
    this.domElement.style.cursor = "crosshair";
  }

  deactivate() {
    this.isActive = false;
    this.clear();
    this.domElement.style.cursor = "default";
  }

  clear() {
    this.points = [];
    this.markerA.visible = false;
    this.markerB.visible = false;
    if (this.lineMesh) {
      this.toolGroup.remove(this.lineMesh);
      this.lineMesh.geometry.dispose();
      this.lineMesh = null;
    }
  }

  handleClick(e, intersectObjects) {
    if (!this.isActive) return;

    const rect = this.domElement.getBoundingClientRect();
    this.mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    this.mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

    this.raycaster.setFromCamera(this.mouse, this.camera);
    const intersects = this.raycaster.intersectObjects(intersectObjects, true);

    if (intersects.length > 0) {
      const hitPoint = intersects[0].point;

      if (this.points.length === 0) {
        this.points.push(hitPoint.clone());
        this.markerA.position.copy(hitPoint);
        this.markerA.visible = true;
        if (this.onMeasureCallback) {
          this.onMeasureCallback({ status: "point_a_selected", pointA: hitPoint });
        }
      } else if (this.points.length === 1) {
        this.points.push(hitPoint.clone());
        this.markerB.position.copy(hitPoint);
        this.markerB.visible = true;

        // Draw dimension line
        const p1 = this.points[0];
        const p2 = this.points[1];
        const distM = p1.distanceTo(p2);
        const distFt = mToFt(distM);

        const geo = new THREE.BufferGeometry().setFromPoints([p1, p2]);
        const mat = new THREE.LineDashedMaterial({
          color: 0x00ffff,
          dashSize: 0.15,
          gapSize: 0.08,
          depthTest: false
        });
        this.lineMesh = new THREE.Line(geo, mat);
        this.lineMesh.computeLineDistances();
        this.lineMesh.renderOrder = 998;
        this.toolGroup.add(this.lineMesh);

        if (this.onMeasureCallback) {
          this.onMeasureCallback({
            status: "measured",
            distanceM: distM.toFixed(2),
            distanceFt: distFt,
            pointA: p1,
            pointB: p2
          });
        }
      } else {
        // Reset and start new measurement
        this.clear();
        this.points.push(hitPoint.clone());
        this.markerA.position.copy(hitPoint);
        this.markerA.visible = true;
      }
    }
  }
}