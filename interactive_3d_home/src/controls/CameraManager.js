import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";

/**
 * CameraManager
 * Manages OrbitControls (Dollhouse), First-Person Walkthrough (FPS), and Plan View.
 */
export class CameraManager {
  constructor(camera, domElement, houseBuilder, soundCtrl) {
    this.camera = camera;
    this.domElement = domElement;
    this.houseBuilder = houseBuilder;
    this.sound = soundCtrl;

    this.mode = "orbit"; // "orbit" | "fps" | "plan"
    this.orbitControls = null;
    
    // FPS state
    this.fpsPos = new THREE.Vector3(-1.5, 1.65, 4.2); // Start at front entrance porch
    this.fpsYaw = 0;
    this.fpsPitch = 0;
    this.isPointerLocked = false;
    this.keys = { w: false, a: false, s: false, d: false, Shift: false };
    this.moveSpeed = 3.2; // meters per second
    this.footstepTimer = 0;

    // Camera animation state (tweening)
    this.isTweening = false;
    this.tweenStartPos = new THREE.Vector3();
    this.tweenEndPos = new THREE.Vector3();
    this.tweenStartTarget = new THREE.Vector3();
    this.tweenEndTarget = new THREE.Vector3();
    this.tweenProgress = 0;
    this.tweenDuration = 1.2;

    this.initOrbit();
    this.initEventListeners();
  }

  initOrbit() {
    this.orbitControls = new OrbitControls(this.camera, this.domElement);
    this.orbitControls.enableDamping = true;
    this.orbitControls.dampingFactor = 0.08;
    this.orbitControls.maxPolarAngle = Math.PI / 2 - 0.02; // Prevent going beneath ground
    this.orbitControls.minDistance = 2.0;
    this.orbitControls.maxDistance = 50.0;
    this.orbitControls.target.set(-0.5, 1.2, 0.5);

    // Initial architectural isometric viewpoint
    this.camera.position.set(-6, 16, 18);
    this.orbitControls.update();
  }

  initEventListeners() {
    // Keyboard for FPS
    window.addEventListener("keydown", (e) => {
      const key = e.key.toLowerCase();
      if (this.keys.hasOwnProperty(key)) this.keys[key] = true;
      if (e.key === "Shift") this.keys.Shift = true;
    });

    window.addEventListener("keyup", (e) => {
      const key = e.key.toLowerCase();
      if (this.keys.hasOwnProperty(key)) this.keys[key] = false;
      if (e.key === "Shift") this.keys.Shift = false;
    });

    // Pointer lock for FPS mouse look
    this.domElement.addEventListener("click", () => {
      if (this.mode === "fps" && !this.isPointerLocked) {
        this.domElement.requestPointerLock?.();
      }
    });

    document.addEventListener("pointerlockchange", () => {
      this.isPointerLocked = document.pointerLockElement === this.domElement;
    });

    document.addEventListener("mousemove", (e) => {
      if (this.mode === "fps" && this.isPointerLocked) {
        const sens = 0.0022;
        this.fpsYaw -= e.movementX * sens;
        this.fpsPitch -= e.movementY * sens;
        this.fpsPitch = Math.max(-Math.PI / 2.2, Math.min(Math.PI / 2.2, this.fpsPitch));
      }
    });
  }

  setMode(newMode) {
    if (this.mode === newMode) return;
    this.mode = newMode;

    if (newMode === "orbit") {
      if (document.pointerLockElement) document.exitPointerLock?.();
      this.orbitControls.enabled = true;
      this.houseBuilder.setCutawayMode(true);
      this.tweenTo(new THREE.Vector3(-6, 16, 18), new THREE.Vector3(-0.5, 1.2, 0.5));
    } else if (newMode === "fps") {
      this.orbitControls.enabled = false;
      this.houseBuilder.setCutawayMode(false); // full walls for walkthrough!
      this.fpsYaw = 0;
      this.fpsPitch = 0;
      this.fpsPos.set(-1.5, 1.65, 4.2); // Start at front porch
      this.camera.position.copy(this.fpsPos);
      this.camera.rotation.set(0, 0, 0);
    } else if (newMode === "plan") {
      if (document.pointerLockElement) document.exitPointerLock?.();
      this.orbitControls.enabled = true;
      this.houseBuilder.setCutawayMode(true);
      // Top down blueprint angle
      this.tweenTo(new THREE.Vector3(-0.5, 26, 0.501), new THREE.Vector3(-0.5, 0, 0.5));
    }
  }

  tweenTo(endPos, endTarget, duration = 1.0) {
    this.isTweening = true;
    this.tweenProgress = 0;
    this.tweenDuration = duration;
    this.tweenStartPos.copy(this.camera.position);
    this.tweenEndPos.copy(endPos);
    this.tweenStartTarget.copy(this.orbitControls.target);
    this.tweenEndTarget.copy(endTarget);
  }

  teleportToRoom(room) {
    if (this.mode === "fps") {
      this.fpsPos.set(room.center.x, 1.65, room.center.z + 1.2);
      this.camera.position.copy(this.fpsPos);
      this.fpsYaw = 0;
      this.fpsPitch = 0;
    } else {
      this.tweenTo(
        new THREE.Vector3(room.center.x, 6.5, room.center.z + 6.0),
        new THREE.Vector3(room.center.x, 1.2, room.center.z),
        1.1
      );
    }
  }

  update(delta) {
    if (this.isTweening) {
      this.tweenProgress += delta / this.tweenDuration;
      if (this.tweenProgress >= 1.0) {
        this.tweenProgress = 1.0;
        this.isTweening = false;
      }
      // Smooth cubic ease out
      const t = 1 - Math.pow(1 - this.tweenProgress, 3);
      this.camera.position.lerpVectors(this.tweenStartPos, this.tweenEndPos, t);
      this.orbitControls.target.lerpVectors(this.tweenStartTarget, this.tweenEndTarget, t);
      this.orbitControls.update();
      return;
    }

    if (this.mode === "orbit" || this.mode === "plan") {
      this.orbitControls.update();
    } else if (this.mode === "fps") {
      this.updateFPS(delta);
    }
  }

  updateFPS(delta) {
    // Calculate movement vector from WASD
    const speed = this.keys.Shift ? this.moveSpeed * 1.6 : this.moveSpeed;
    const moveDir = new THREE.Vector3();

    if (this.keys.w) moveDir.z -= 1;
    if (this.keys.s) moveDir.z += 1;
    if (this.keys.a) moveDir.x -= 1;
    if (this.keys.d) moveDir.x += 1;

    let isMoving = moveDir.lengthSq() > 0;
    if (isMoving) {
      moveDir.normalize();

      // Rotate movement by yaw
      const forward = new THREE.Vector3(0, 0, -1).applyAxisAngle(new THREE.Vector3(0, 1, 0), this.fpsYaw);
      const right = new THREE.Vector3(1, 0, 0).applyAxisAngle(new THREE.Vector3(0, 1, 0), this.fpsYaw);

      const deltaMove = new THREE.Vector3()
        .addScaledVector(forward, -moveDir.z)
        .addScaledVector(right, moveDir.x)
        .multiplyScalar(speed * delta);

      // Collision detection with house walls
      const nextPos = this.fpsPos.clone().add(deltaMove);
      const radius = 0.35; // Player collision radius

      let collisionX = false;
      let collisionZ = false;

      for (const col of this.houseBuilder.colliders) {
        // Expand bounding box by player radius
        const minX = col.x - col.w / 2 - radius;
        const maxX = col.x + col.w / 2 + radius;
        const minZ = col.z - col.d / 2 - radius;
        const maxZ = col.z + col.d / 2 + radius;

        if (nextPos.x >= minX && nextPos.x <= maxX && this.fpsPos.z >= minZ && this.fpsPos.z <= maxZ) {
          collisionX = true;
        }
        if (this.fpsPos.x >= minX && this.fpsPos.x <= maxX && nextPos.z >= minZ && nextPos.z <= maxZ) {
          collisionZ = true;
        }
      }

      if (!collisionX) this.fpsPos.x = nextPos.x;
      if (!collisionZ) this.fpsPos.z = nextPos.z;

      // Keep within plot boundary
      this.fpsPos.x = Math.max(-13, Math.min(10, this.fpsPos.x));
      this.fpsPos.z = Math.max(-7, Math.min(9, this.fpsPos.z));

      // Footstep sound cadence
      this.footstepTimer += delta;
      const interval = this.keys.Shift ? 0.32 : 0.48;
      if (this.footstepTimer >= interval) {
        this.footstepTimer = 0;
        this.sound.playFootstep("marble");
      }
    }

    // Apply rotation and position to camera
    const euler = new THREE.Euler(this.fpsPitch, this.fpsYaw, 0, "YXZ");
    this.camera.quaternion.setFromEuler(euler);
    this.camera.position.copy(this.fpsPos);
  }
}