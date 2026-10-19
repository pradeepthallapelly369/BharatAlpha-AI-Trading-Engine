import * as THREE from "three";
import { ARCHITECTURAL_PROJECT, ftToM } from "../core/ArchitecturalSpecs.js";
import { TextureGenerator } from "../textures/TextureGenerator.js";

/**
 * Senior Architectural 3D House Builder Engine
 * Builds the complete luxury villa according to CAD specifications.
 */
export class HouseBuilder {
  constructor(scene, soundCtrl) {
    this.scene = scene;
    this.sound = soundCtrl;
    this.texGen = new TextureGenerator();

    this.rootGroup = new THREE.Group();
    this.rootGroup.name = "HouseRoot";
    this.scene.add(this.rootGroup);

    this.wallsGroup = new THREE.Group();
    this.furnitureGroup = new THREE.Group();
    this.doorsGroup = new THREE.Group();
    this.floorsGroup = new THREE.Group();
    this.exteriorGroup = new THREE.Group();
    this.ceilingGroup = new THREE.Group();

    this.rootGroup.add(this.floorsGroup);
    this.rootGroup.add(this.wallsGroup);
    this.rootGroup.add(this.doorsGroup);
    this.rootGroup.add(this.furnitureGroup);
    this.rootGroup.add(this.exteriorGroup);
    this.rootGroup.add(this.ceilingGroup);

    this.interactiveDoors = [];
    this.colliders = []; // Wall and obstacle bounding boxes for FPS mode
    this.isCutaway = true;
    this.showCeiling = false;

    this.initMaterials();
    this.buildAll();
  }

  initMaterials() {
    this.marbleTex = this.texGen.createMarbleTexture();
    this.woodTex = this.texGen.createWoodPlankTexture(false);
    this.darkWoodTex = this.texGen.createWoodPlankTexture(true);
    this.tileTex = this.texGen.createTileTexture("#34383c", "#1e2124", 128);
    this.paverTex = this.texGen.createPaverTexture();
    this.roadTex = this.texGen.createRoadTexture();
    this.graniteTex = this.texGen.createGraniteTexture();
    this.fabricTex = this.texGen.createFabricTexture("#d8d3c7");
    this.sofaFabricTex = this.texGen.createFabricTexture("#cfcbbf");

    this.matMarbleFloor = new THREE.MeshStandardMaterial({
      map: this.marbleTex,
      roughness: 0.15,
      metalness: 0.05
    });

    this.matWoodFloor = new THREE.MeshStandardMaterial({
      map: this.woodTex,
      roughness: 0.35,
      metalness: 0.02
    });

    this.matTileFloor = new THREE.MeshStandardMaterial({
      map: this.tileTex,
      roughness: 0.4,
      metalness: 0.05
    });

    this.matPaverFloor = new THREE.MeshStandardMaterial({
      map: this.paverTex,
      roughness: 0.7,
      metalness: 0.1
    });

    this.matDeckFloor = new THREE.MeshStandardMaterial({
      map: this.tileTex,
      color: 0x909295,
      roughness: 0.55
    });

    this.matWall = new THREE.MeshStandardMaterial({
      color: 0xf3f0e8,
      roughness: 0.85,
      metalness: 0.02
    });

    this.matExteriorWall = new THREE.MeshStandardMaterial({
      color: 0xe0ddd3,
      roughness: 0.9,
      metalness: 0.02
    });

    this.matDarkWood = new THREE.MeshStandardMaterial({
      map: this.darkWoodTex,
      roughness: 0.3,
      metalness: 0.05
    });

    this.matGranite = new THREE.MeshStandardMaterial({
      map: this.graniteTex,
      roughness: 0.18,
      metalness: 0.15
    });

    this.matGlass = new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      transmission: 0.88,
      opacity: 1,
      transparent: true,
      roughness: 0.05,
      ior: 1.5
    });

    this.matChrome = new THREE.MeshStandardMaterial({
      color: 0xcccccc,
      metalness: 0.9,
      roughness: 0.1
    });

    this.matGold = new THREE.MeshStandardMaterial({
      color: 0xd4af37,
      metalness: 0.85,
      roughness: 0.25
    });
  }

  buildAll() {
    this.buildSiteAndRoads();
    this.buildFloors();
    this.buildWalls();
    this.buildDoors();
    this.buildLivingRoom();
    this.buildDiningHall();
    this.buildKitchen();
    this.buildBedrooms();
    this.buildWashrooms();
    this.buildOuterSitting();
    this.buildParkingGarage();
    this.buildRooftopTerrace();
    this.buildCeilingAndRoof();
  }

  buildSiteAndRoads() {
    // Ground site plane (greenery & landscaping)
    const siteGeo = new THREE.PlaneGeometry(60, 50);
    const siteMat = new THREE.MeshStandardMaterial({ color: 0x3d4a36, roughness: 0.9 });
    const siteMesh = new THREE.Mesh(siteGeo, siteMat);
    siteMesh.rotation.x = -Math.PI / 2;
    siteMesh.position.set(0, -0.05, 0);
    siteMesh.receiveShadow = true;
    this.exteriorGroup.add(siteMesh);

    // Front yard concrete driveway / courtyard (left of living room)
    const courtGeo = new THREE.PlaneGeometry(12, 18);
    const courtMat = new THREE.MeshStandardMaterial({ color: 0xccc9c0, roughness: 0.65 });
    const courtMesh = new THREE.Mesh(courtGeo, courtMat);
    courtMesh.rotation.x = -Math.PI / 2;
    courtMesh.position.set(-9.5, 0.01, 2.5);
    courtMesh.receiveShadow = true;
    this.exteriorGroup.add(courtMesh);

    // Roads (marked as "Road" on North, East, South in blueprint)
    // North Road
    const northRoadGeo = new THREE.PlaneGeometry(42, 6);
    const northRoad = new THREE.Mesh(northRoadGeo, new THREE.MeshStandardMaterial({ map: this.roadTex, roughness: 0.8 }));
    northRoad.rotation.x = -Math.PI / 2;
    northRoad.position.set(-2, 0.02, -8.0);
    northRoad.receiveShadow = true;
    this.exteriorGroup.add(northRoad);

    // East Road (Right side)
    const eastRoadGeo = new THREE.PlaneGeometry(6, 36);
    const eastRoad = new THREE.Mesh(eastRoadGeo, new THREE.MeshStandardMaterial({ map: this.roadTex, roughness: 0.8 }));
    eastRoad.rotation.x = -Math.PI / 2;
    eastRoad.position.set(10.5, 0.02, 0.5);
    eastRoad.receiveShadow = true;
    this.exteriorGroup.add(eastRoad);

    // South Road (Bottom side)
    const southRoadGeo = new THREE.PlaneGeometry(42, 6);
    const southRoad = new THREE.Mesh(southRoadGeo, new THREE.MeshStandardMaterial({ map: this.roadTex, roughness: 0.8 }));
    southRoad.rotation.x = -Math.PI / 2;
    southRoad.position.set(-2, 0.02, 9.2);
    southRoad.receiveShadow = true;
    this.exteriorGroup.add(southRoad);

    // Exterior Perimeter Boundary Walls
    this.createWallBox(this.exteriorGroup, -13.0, 0.7, 0.5, 0.25, 1.4, 30); // West boundary
    this.createWallBox(this.exteriorGroup, -2.5, 0.7, -5.3, 21, 1.4, 0.25); // North boundary
    this.createWallBox(this.exteriorGroup, 7.5, 0.7, 0.0, 0.25, 1.4, 18);  // East boundary
    this.createWallBox(this.exteriorGroup, -5.5, 0.7, 6.8, 15, 1.4, 0.25);  // South boundary left

    // Decorative perimeter trees and shrubs
    const treeCoords = [
      { x: -14.5, z: -4 }, { x: -14.5, z: 2 }, { x: -14.5, z: 6 },
      { x: 12.5, z: -5 }, { x: 12.5, z: 2 }, { x: 12.5, z: 8 },
      { x: -11, z: 8.5 }, { x: -6, z: 8.5 }
    ];
    treeCoords.forEach(c => this.addArchitecturalTree(c.x, c.z));
  }

  addArchitecturalTree(x, z) {
    const group = new THREE.Group();
    // Trunk
    const trunk = new THREE.Mesh(
      new THREE.CylinderGeometry(0.12, 0.16, 1.5, 8),
      new THREE.MeshStandardMaterial({ color: 0x543d2b, roughness: 0.9 })
    );
    trunk.position.y = 0.75;
    trunk.castShadow = true;
    group.add(trunk);

    // Foliage canopy
    const foliage = new THREE.Mesh(
      new THREE.DodecahedronGeometry(1.1, 1),
      new THREE.MeshStandardMaterial({ color: 0x2e5c26, roughness: 0.85, flatShading: true })
    );
    foliage.position.y = 2.0;
    foliage.castShadow = true;
    group.add(foliage);

    group.position.set(x, 0, z);
    this.exteriorGroup.add(group);
  }

  buildFloors() {
    ARCHITECTURAL_PROJECT.rooms.forEach(room => {
      let mat = this.matMarbleFloor;
      if (room.floorType === "wood_teak") mat = this.matWoodFloor;
      else if (room.floorType === "tile_anthracite" || room.floorType === "tile_porcelain") mat = this.matTileFloor;
      else if (room.floorType === "concrete_pavers") mat = this.matPaverFloor;
      else if (room.floorType === "deck_stone") mat = this.matDeckFloor;
      else if (room.floorType === "granite_honed") mat = this.matGranite;

      const geo = new THREE.BoxGeometry(room.widthM, 0.1, room.depthM);
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.set(room.center.x, 0.05, room.center.z);
      mesh.receiveShadow = true;
      mesh.name = `floor_${room.id}`;
      mesh.userData = { room };
      this.floorsGroup.add(mesh);

      // If room has attached washroom floor, add it
      if (room.bathCenter) {
        const bathGeo = new THREE.BoxGeometry(room.bathWidthM, 0.1, room.depthM);
        const bathMesh = new THREE.Mesh(bathGeo, this.matTileFloor);
        bathMesh.position.set(room.bathCenter.x, 0.05, room.bathCenter.z);
        bathMesh.receiveShadow = true;
        this.floorsGroup.add(bathMesh);
      }
    });
  }

  buildWalls() {
    const wallH = this.isCutaway ? ARCHITECTURAL_PROJECT.cutawayWallHeightM : ARCHITECTURAL_PROJECT.ceilingHeightM;
    const extT = ARCHITECTURAL_PROJECT.exteriorWallThicknessM;
    const intT = ARCHITECTURAL_PROJECT.interiorWallThicknessM;

    // Outer perimeter walls of the house
    // North wall (Kitchen, Bed 4, Bed 1, Bath 1)
    this.createWallBox(this.wallsGroup, -0.4, wallH / 2, -4.72, 13.6, wallH, extT, true);
    // South wall (Outer Sitting & Car Parking boundary)
    this.createWallBox(this.wallsGroup, 1.0, wallH / 2, 4.02, 11.2, wallH, extT, true);
    this.createWallBox(this.wallsGroup, 3.6, wallH / 2, 6.63, 6.0, wallH, extT, true); // South car park wall
    // East wall (Attached washrooms 1, 2, 3 and Car parking)
    this.createWallBox(this.wallsGroup, 6.25, wallH / 2, 0.5, extT, wallH, 12.4, true);
    // West wall (Living Room & Kitchen west edge)
    this.createWallBox(this.wallsGroup, -6.32, wallH / 2, -0.6, extT, wallH, 8.4, true);

    // Rooftop Terrace Walls (West wing)
    this.createWallBox(this.wallsGroup, -8.8, 0.5, -4.72, 4.2, 1.0, extT, true); // North terrace parapet
    this.createWallBox(this.wallsGroup, -10.63, 0.5, -3.5, extT, 1.0, 2.5, true); // West terrace parapet
    this.createWallBox(this.wallsGroup, -8.8, 0.5, -2.28, 4.2, 1.0, extT, true); // South terrace parapet

    // Interior Partition Walls
    // Wall separating Kitchen & Bed 4 from Living & Dining (Z = -2.28)
    // Left segment (behind Kitchen & Common Wash)
    this.createWallBox(this.wallsGroup, -5.5, wallH / 2, -2.28, 1.8, wallH, intT, true);
    // Middle segment (behind Bed 4)
    this.createWallBox(this.wallsGroup, -1.0, wallH / 2, -2.28, 2.8, wallH, intT, true);

    // Wall separating Kitchen and Bed 4 (X = -3.27)
    this.createWallBox(this.wallsGroup, -3.27, wallH / 2, -3.5, intT, wallH, 2.4, true);

    // Wall separating Bed 4 from Bed 1 (X = 0.1)
    this.createWallBox(this.wallsGroup, 0.1, wallH / 2, -3.5, intT, wallH, 2.4, true);

    // Main Corridor / Wall separating Right Bedroom Wing from Dining Hall (X = 0.66)
    // Runs from Z = -4.7 to Z = 2.8 with door openings
    this.createWallBox(this.wallsGroup, 0.66, wallH / 2, -4.2, intT, wallH, 1.0, true);
    this.createWallBox(this.wallsGroup, 0.66, wallH / 2, -2.1, intT, wallH, 1.4, true);
    this.createWallBox(this.wallsGroup, 0.66, wallH / 2, 0.5, intT, wallH, 1.4, true);

    // Horizontal walls dividing Bedroom 1, 2, 3 and Car Parking:
    // Wall between Bed 1 and Bed 2 (Z = -2.15)
    this.createWallBox(this.wallsGroup, 3.5, wallH / 2, -2.15, 5.6, wallH, intT, true);
    // Wall between Bed 2 and Bed 3 (Z = 0.55)
    this.createWallBox(this.wallsGroup, 3.5, wallH / 2, 0.55, 5.6, wallH, intT, true);
    // Wall between Bed 3 and Car Parking (Z = 2.85)
    this.createWallBox(this.wallsGroup, 3.5, wallH / 2, 2.85, 5.6, wallH, extT, true);

    // Partition wall between Bedrooms and Attached Washrooms (X = 4.63)
    this.createWallBox(this.wallsGroup, 4.63, wallH / 2, -3.5, intT, wallH, 1.5, true); // Bath 1
    this.createWallBox(this.wallsGroup, 4.63, wallH / 2, -0.8, intT, wallH, 1.5, true); // Bath 2
    this.createWallBox(this.wallsGroup, 4.63, wallH / 2, 1.9, intT, wallH, 1.5, true);  // Bath 3

    // Common Washroom walls (between living room and kitchen)
    this.createWallBox(this.wallsGroup, -4.8, wallH / 2, -0.24, 2.4, wallH, intT, true);
    this.createWallBox(this.wallsGroup, -3.87, wallH / 2, -1.26, intT, wallH, 2.0, true);

    // Wall separating Living Hall from Dining Hall (partial low wall / column)
    this.createWallBox(this.wallsGroup, -3.27, wallH / 2, 2.2, intT, wallH * 0.45, 2.6, true);

    // Outer Sitting Area parapet & steps (Front verandah)
    this.createWallBox(this.wallsGroup, -3.45, 0.5, 3.4, intT, 1.0, 1.2, true);
    this.createWallBox(this.wallsGroup, 0.45, 0.5, 3.4, intT, 1.0, 1.2, true);
  }

  createWallBox(parent, x, y, z, w, h, d, isCollider = false) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const mesh = new THREE.Mesh(geo, this.matWall);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    parent.add(mesh);

    if (isCollider) {
      this.colliders.push({
        box: new THREE.Box3().setFromObject(mesh),
        x, z, w, d
      });
    }
    return mesh;
  }

  buildDoors() {
    const doorSpecs = [
      { id: "main_door", x: -0.3, z: 2.8, angle: 0, width: 0.95, label: "Main Entrance Door" },
      { id: "door_bed4", x: -2.3, z: -2.28, angle: 0, width: 0.82, label: "Bedroom 4 Door" },
      { id: "door_kitchen", x: -4.3, z: -2.28, angle: 0, width: 0.82, label: "Kitchen Door" },
      { id: "door_common_wash", x: -3.87, z: -0.8, angle: Math.PI / 2, width: 0.75, label: "Common Washroom Door" },
      { id: "door_bed1", x: 0.66, z: -3.1, angle: Math.PI / 2, width: 0.82, label: "Bedroom 1 Door" },
      { id: "door_bed2", x: 0.66, z: -0.4, angle: Math.PI / 2, width: 0.82, label: "Bedroom 2 Door" },
      { id: "door_bed3", x: 0.66, z: 1.5, angle: Math.PI / 2, width: 0.82, label: "Bedroom 3 Door" },
      { id: "door_terrace", x: -6.32, z: -3.5, angle: Math.PI / 2, width: 0.85, label: "Terrace Balcony Door" }
    ];

    doorSpecs.forEach(spec => {
      const doorGroup = new THREE.Group();
      doorGroup.position.set(spec.x, 0, spec.z);
      doorGroup.rotation.y = spec.angle;

      // Hinge Pivot
      const pivot = new THREE.Group();
      pivot.position.set(-spec.width / 2, 0, 0);

      // Door Leaf
      const leafGeo = new THREE.BoxGeometry(spec.width, 2.1, 0.04);
      const leaf = new THREE.Mesh(leafGeo, this.matDarkWood);
      leaf.position.set(spec.width / 2, 1.05, 0);
      leaf.castShadow = true;
      pivot.add(leaf);

      // Handle
      const handleGeo = new THREE.CylinderGeometry(0.015, 0.015, 0.14, 8);
      const handle = new THREE.Mesh(handleGeo, this.matGold);
      handle.rotation.z = Math.PI / 2;
      handle.position.set(spec.width - 0.08, 1.0, 0.04);
      pivot.add(handle);

      doorGroup.add(pivot);
      doorGroup.name = spec.id;
      doorGroup.userData = {
        spec,
        isOpen: false,
        pivot,
        targetAngle: 0
      };

      this.doorsGroup.add(doorGroup);
      this.interactiveDoors.push(doorGroup);
    });
  }

  buildLivingRoom() {
    const group = new THREE.Group();
    group.name = "living_furniture";

    // 1. Modular L-Shaped Sectional Sofa (Matching Image!)
    const sofaMat = new THREE.MeshStandardMaterial({
      map: this.sofaFabricTex,
      roughness: 0.85
    });

    // Main sofa bench (along west wall)
    const sofaMain = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.45, 2.8), sofaMat);
    sofaMain.position.set(-5.6, 0.22, 2.2);
    sofaMain.castShadow = true;
    group.add(sofaMain);

    // Sofa backrest
    const backrest1 = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.45, 2.8), sofaMat);
    backrest1.position.set(-6.0, 0.65, 2.2);
    backrest1.castShadow = true;
    group.add(backrest1);

    // Return L-section (along south corner)
    const sofaReturn = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.45, 0.95), sofaMat);
    sofaReturn.position.set(-4.5, 0.22, 3.12);
    sofaReturn.castShadow = true;
    group.add(sofaReturn);

    const backrest2 = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.45, 0.25), sofaMat);
    backrest2.position.set(-4.5, 0.65, 3.52);
    backrest2.castShadow = true;
    group.add(backrest2);

    // Sofa throw cushions
    for (let i = 0; i < 4; i++) {
      const pillow = new THREE.Mesh(
        new THREE.BoxGeometry(0.35, 0.35, 0.12),
        new THREE.MeshStandardMaterial({ color: 0x6e7075, roughness: 0.9 })
      );
      pillow.rotation.y = 0.2;
      pillow.position.set(-5.7, 0.55, 1.2 + i * 0.6);
      group.add(pillow);
    }

    // 2. Solid Oak Coffee Table with Glass Top
    const tableBase = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.35, 1.4), this.matDarkWood);
    tableBase.position.set(-4.5, 0.18, 1.8);
    tableBase.castShadow = true;
    group.add(tableBase);

    // Tabletop centerpiece vase with flower
    const vase = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.06, 0.22, 12), new THREE.MeshStandardMaterial({ color: 0xffffff }));
    vase.position.set(-4.5, 0.46, 1.8);
    group.add(vase);

    const flower = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 8), new THREE.MeshStandardMaterial({ color: 0x4d8241 }));
    flower.position.set(-4.5, 0.6, 1.8);
    group.add(flower);

    // 3. Floating TV Console & 75\" OLED Television
    const tvCredenza = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.4, 2.4), this.matDarkWood);
    tvCredenza.position.set(-3.45, 0.3, 1.8);
    tvCredenza.castShadow = true;
    group.add(tvCredenza);

    const tvScreen = new THREE.Mesh(
      new THREE.BoxGeometry(0.05, 1.0, 1.8),
      new THREE.MeshStandardMaterial({ color: 0x111111, roughness: 0.1, metalness: 0.8 })
    );
    tvScreen.position.set(-3.42, 1.25, 1.8);
    group.add(tvScreen);

    // 4. Ceiling Fan
    this.addCeilingFan(group, -4.8, 2.75, 2.2);

    this.furnitureGroup.add(group);
  }

  buildDiningHall() {
    const group = new THREE.Group();
    group.name = "dining_furniture";

    // Solid Oak Dining Table (6 Chairs)
    const tableTop = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.08, 2.2), this.matDarkWood);
    tableTop.position.set(-1.5, 0.74, 0.3);
    tableTop.castShadow = true;
    group.add(tableTop);

    // 4 sturdy legs
    const legGeo = new THREE.BoxGeometry(0.08, 0.7, 0.08);
    const legPositions = [
      [-2.1, 0.35, -0.6], [-0.9, 0.35, -0.6],
      [-2.1, 0.35, 1.2], [-0.9, 0.35, 1.2]
    ];
    legPositions.forEach(pos => {
      const leg = new THREE.Mesh(legGeo, this.matDarkWood);
      leg.position.set(...pos);
      group.add(leg);
    });

    // 6 Dining Chairs (3 on each long side)
    const chairPositions = [
      { x: -2.35, z: -0.4, rot: Math.PI / 2 },
      { x: -2.35, z: 0.3, rot: Math.PI / 2 },
      { x: -2.35, z: 1.0, rot: Math.PI / 2 },
      { x: -0.65, z: -0.4, rot: -Math.PI / 2 },
      { x: -0.65, z: 0.3, rot: -Math.PI / 2 },
      { x: -0.65, z: 1.0, rot: -Math.PI / 2 }
    ];
    chairPositions.forEach(p => this.addDiningChair(group, p.x, p.z, p.rot));

    // Tabletop botanical plant centerpiece
    const centerPlant = new THREE.Mesh(new THREE.SphereGeometry(0.18, 12, 12), new THREE.MeshStandardMaterial({ color: 0x3d7036 }));
    centerPlant.position.set(-1.5, 0.95, 0.3);
    group.add(centerPlant);

    // Linear Chandelier over dining table
    const chBar = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 1.6), this.matChrome);
    chBar.position.set(-1.5, 2.3, 0.3);
    group.add(chBar);

    this.furnitureGroup.add(group);
  }

  addDiningChair(parent, x, z, rot) {
    const chair = new THREE.Group();
    // Seat
    const seat = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.05, 0.42), this.matFabricTex);
    seat.position.y = 0.45;
    chair.add(seat);
    // Backrest
    const back = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.45, 0.05), this.matDarkWood);
    back.position.set(0, 0.68, -0.19);
    chair.add(back);
    // Legs
    const l1 = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.44, 0.04), this.matDarkWood);
    l1.position.set(-0.17, 0.22, -0.17); chair.add(l1);
    const l2 = l1.clone(); l2.position.set(0.17, 0.22, -0.17); chair.add(l2);
    const l3 = l1.clone(); l3.position.set(-0.17, 0.22, 0.17); chair.add(l3);
    const l4 = l1.clone(); l4.position.set(0.17, 0.22, 0.17); chair.add(l4);

    chair.position.set(x, 0, z);
    chair.rotation.y = rot;
    parent.add(chair);
  }

  buildKitchen() {
    const group = new THREE.Group();
    group.name = "kitchen_furniture";

    // 1. L-Shaped Black Granite Countertop
    // North section (under window)
    const counterNorth = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.85, 0.7), this.matDarkWood);
    counterNorth.position.set(-4.8, 0.425, -4.3);
    counterNorth.castShadow = true;
    group.add(counterNorth);

    const slabNorth = new THREE.Mesh(new THREE.BoxGeometry(2.84, 0.06, 0.74), this.matGranite);
    slabNorth.position.set(-4.8, 0.88, -4.3);
    group.add(slabNorth);

    // West return counter (with sink)
    const counterWest = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.85, 1.6), this.matDarkWood);
    counterWest.position.set(-5.9, 0.425, -3.15);
    counterWest.castShadow = true;
    group.add(counterWest);

    const slabWest = new THREE.Mesh(new THREE.BoxGeometry(0.74, 0.06, 1.6), this.matGranite);
    slabWest.position.set(-5.9, 0.88, -3.15);
    group.add(slabWest);

    // Gas Hob (4 Burners)
    const hob = new THREE.Mesh(
      new THREE.BoxGeometry(0.75, 0.02, 0.5),
      new THREE.MeshStandardMaterial({ color: 0x1a1a1a, metalness: 0.8, roughness: 0.2 })
    );
    hob.position.set(-4.5, 0.92, -4.3);
    group.add(hob);

    // Stainless Steel Double-Door Refrigerator
    const fridge = new THREE.Mesh(
      new THREE.BoxGeometry(0.85, 1.9, 0.75),
      new THREE.MeshStandardMaterial({ color: 0xcccccc, metalness: 0.8, roughness: 0.25 })
    );
    fridge.position.set(-3.7, 0.95, -4.25);
    fridge.castShadow = true;
    group.add(fridge);

    // Stainless Undermount Sink & Faucet
    const sink = new THREE.Mesh(
      new THREE.BoxGeometry(0.5, 0.02, 0.4),
      new THREE.MeshStandardMaterial({ color: 0x666666, metalness: 0.9, roughness: 0.2 })
    );
    sink.position.set(-5.9, 0.915, -3.15);
    group.add(sink);

    const faucet = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.015, 8, 16, Math.PI), this.matChrome);
    faucet.rotation.z = Math.PI / 2;
    faucet.position.set(-5.9, 1.05, -3.35);
    group.add(faucet);

    this.furnitureGroup.add(group);
  }

  buildBedrooms() {
    // Bedroom 4 (Guest Suite - North Center)
    this.addBedroomFurniture(-1.5, -3.5, false, 0);

    // Bedroom 1 (Master Suite - North Right)
    this.addBedroomFurniture(2.8, -3.5, true, 0);

    // Bedroom 2 (Deluxe Suite - Center Right)
    this.addBedroomFurniture(2.8, -0.8, true, 0);

    // Bedroom 3 (Garden Suite - South Right)
    this.addBedroomFurniture(2.8, 1.9, true, 0);
  }

  addBedroomFurniture(centerX, centerZ, hasWardrobe = true, rotation = 0) {
    const group = new THREE.Group();

    // Bed Frame & Mattress
    const bedFrame = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.35, 2.1), this.matDarkWood);
    bedFrame.position.set(centerX, 0.175, centerZ);
    bedFrame.castShadow = true;
    group.add(bedFrame);

    const mattress = new THREE.Mesh(
      new THREE.BoxGeometry(1.7, 0.25, 2.0),
      new THREE.MeshStandardMaterial({ color: 0xefede6, roughness: 0.9 })
    );
    mattress.position.set(centerX, 0.45, centerZ);
    group.add(mattress);

    // Duvet / Runner (Charcoal Grey matching the reference photos!)
    const runner = new THREE.Mesh(
      new THREE.BoxGeometry(1.72, 0.04, 1.1),
      new THREE.MeshStandardMaterial({ color: 0x4a4d52, roughness: 0.85 })
    );
    runner.position.set(centerX, 0.58, centerZ + 0.4);
    group.add(runner);

    // Tufted Headboard
    const headboard = new THREE.Mesh(
      new THREE.BoxGeometry(1.9, 0.9, 0.12),
      new THREE.MeshStandardMaterial({ color: 0x5a5d62, roughness: 0.8 })
    );
    headboard.position.set(centerX, 0.75, centerZ - 1.02);
    headboard.castShadow = true;
    group.add(headboard);

    // Two Sleeping Pillows
    const p1 = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.12, 0.35), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 }));
    p1.position.set(centerX - 0.45, 0.62, centerZ - 0.75);
    group.add(p1);
    const p2 = p1.clone();
    p2.position.set(centerX + 0.45, 0.62, centerZ - 0.75);
    group.add(p2);

    // Twin Bedside Nightstands with glowing Table Lamps
    [-1.25, 1.25].forEach(side => {
      const stand = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.45, 0.45), this.matDarkWood);
      stand.position.set(centerX + side, 0.225, centerZ - 0.8);
      stand.castShadow = true;
      group.add(stand);

      // Lamp
      const lampBase = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.04, 12), this.matGold);
      lampBase.position.set(centerX + side, 0.47, centerZ - 0.8);
      group.add(lampBase);

      const lampShade = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.16, 0.22, 16), new THREE.MeshBasicMaterial({ color: 0xfff4db }));
      lampShade.position.set(centerX + side, 0.62, centerZ - 0.8);
      group.add(lampShade);

      const lampLight = new THREE.PointLight(0xffecd1, 0.6, 2.5, 2.0);
      lampLight.position.set(centerX + side, 0.65, centerZ - 0.8);
      group.add(lampLight);
    });

    // Full-height Wardrobe (if space permits)
    if (hasWardrobe) {
      const wardrobe = new THREE.Mesh(new THREE.BoxGeometry(0.65, 2.3, 1.4), this.matDarkWood);
      wardrobe.position.set(centerX + 1.45, 1.15, centerZ + 0.35);
      wardrobe.castShadow = true;
      group.add(wardrobe);
    }

    // Framed Artwork over Headboard
    const art = new THREE.Mesh(
      new THREE.BoxGeometry(1.1, 0.6, 0.03),
      new THREE.MeshStandardMaterial({ color: 0x8a929a, roughness: 0.5 })
    );
    art.position.set(centerX, 1.55, centerZ - 1.08);
    group.add(art);

    group.rotation.y = rotation;
    this.furnitureGroup.add(group);
  }

  buildWashrooms() {
    // Common Washroom
    this.addWashroomFixtures(-4.8, -1.3);

    // 3 Attached Washrooms
    this.addWashroomFixtures(5.4, -3.5);
    this.addWashroomFixtures(5.4, -0.8);
    this.addWashroomFixtures(5.4, 1.9);
  }

  addWashroomFixtures(x, z) {
    const group = new THREE.Group();

    // Floating Vanity Unit with Vessel Basin
    const vanity = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.45, 0.8), this.matDarkWood);
    vanity.position.set(x - 0.2, 0.5, z);
    vanity.castShadow = true;
    group.add(vanity);

    const basin = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.15, 0.12, 16), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.1 }));
    basin.position.set(x - 0.2, 0.78, z);
    group.add(basin);

    // Chrome Faucet
    const faucet = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.15, 8), this.matChrome);
    faucet.position.set(x - 0.35, 0.88, z);
    group.add(faucet);

    // Backlit LED Mirror
    const mirror = new THREE.Mesh(
      new THREE.BoxGeometry(0.04, 0.8, 0.65),
      new THREE.MeshStandardMaterial({ color: 0xeeeeee, metalness: 0.95, roughness: 0.05 })
    );
    mirror.position.set(x - 0.48, 1.45, z);
    group.add(mirror);

    // Wall-Hung Ceramic Toilet
    const toilet = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.4, 0.38), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.2 }));
    toilet.position.set(x + 0.25, 0.35, z + 0.75);
    group.add(toilet);

    // Frameless Glass Shower Partition
    const glassScreen = new THREE.Mesh(new THREE.BoxGeometry(0.03, 2.0, 0.85), this.matGlass);
    glassScreen.position.set(x + 0.1, 1.0, z - 0.6);
    group.add(glassScreen);

    // Rain Shower Head
    const showerHead = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.02, 16), this.matChrome);
    showerHead.position.set(x + 0.35, 2.1, z - 0.8);
    group.add(showerHead);

    this.furnitureGroup.add(group);
  }

  buildOuterSitting() {
    const group = new THREE.Group();
    group.name = "outer_sitting_furniture";

    // 2 Outdoor Armchairs (Matching reference photo!)
    [-0.9, 0.9].forEach(side => {
      const chair = new THREE.Mesh(
        new THREE.BoxGeometry(0.7, 0.65, 0.7),
        new THREE.MeshStandardMaterial({ color: 0x82705b, roughness: 0.9 })
      );
      chair.position.set(-1.5 + side, 0.35, 3.4);
      chair.castShadow = true;
      group.add(chair);

      const cushion = new THREE.Mesh(
        new THREE.BoxGeometry(0.55, 0.1, 0.55),
        new THREE.MeshStandardMaterial({ color: 0xe5e1d5, roughness: 0.9 })
      );
      cushion.position.set(-1.5 + side, 0.45, 3.4);
      group.add(cushion);
    });

    // Round Center Table
    const table = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.4, 16), this.matDarkWood);
    table.position.set(-1.5, 0.2, 3.4);
    table.castShadow = true;
    group.add(table);

    // Potted Ornamental Greenery Plants
    [-2.2, 2.2].forEach(side => {
      const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.15, 0.4, 12), new THREE.MeshStandardMaterial({ color: 0xa85633 }));
      pot.position.set(-1.5 + side, 0.2, 3.8);
      group.add(pot);

      const shrub = new THREE.Mesh(new THREE.SphereGeometry(0.28, 8, 8), new THREE.MeshStandardMaterial({ color: 0x2e6628 }));
      shrub.position.set(-1.5 + side, 0.55, 3.8);
      group.add(shrub);
    });

    this.furnitureGroup.add(group);
  }

  buildParkingGarage() {
    const group = new THREE.Group();
    group.name = "parking_garage";

    // Car 1: Luxury White Executive Sedan (Matching image!)
    this.addCar(group, 2.3, 4.8, 0xffffff, "White Sedan");

    // Car 2: Premium Metallic Black SUV (Matching image!)
    this.addCar(group, 4.6, 4.8, 0x111113, "Black SUV", true);

    // Planters along garage wall
    for (let i = 0; i < 3; i++) {
      const p = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.4, 0.6), new THREE.MeshStandardMaterial({ color: 0x6e685f }));
      p.position.set(0.65, 0.2, 3.5 + i * 1.1);
      group.add(p);
      const plant = new THREE.Mesh(new THREE.SphereGeometry(0.2, 6, 6), new THREE.MeshStandardMaterial({ color: 0x2e5c26 }));
      plant.position.set(0.65, 0.5, 3.5 + i * 1.1);
      group.add(plant);
    }

    this.furnitureGroup.add(group);
  }

  addCar(parent, x, z, bodyColor, label, isSUV = false) {
    const car = new THREE.Group();

    // Main Car Chassis / Lower Body
    const bodyW = 1.6;
    const bodyL = isSUV ? 3.9 : 3.8;
    const bodyH = isSUV ? 0.65 : 0.5;
    const bodyGeo = new THREE.BoxGeometry(bodyW, bodyH, bodyL);
    const bodyMat = new THREE.MeshStandardMaterial({
      color: bodyColor,
      metalness: 0.85,
      roughness: 0.15
    });
    const body = new THREE.Mesh(bodyGeo, bodyMat);
    body.position.y = 0.45;
    body.castShadow = true;
    car.add(body);

    // Cabin / Roof & Tinted Windshield
    const cabinGeo = new THREE.BoxGeometry(bodyW * 0.88, isSUV ? 0.65 : 0.45, bodyL * 0.55);
    const cabinMat = new THREE.MeshStandardMaterial({
      color: 0x181c22,
      metalness: 0.9,
      roughness: 0.1
    });
    const cabin = new THREE.Mesh(cabinGeo, cabinMat);
    cabin.position.set(0, body.position.y + bodyH / 2 + (isSUV ? 0.32 : 0.22), -0.1);
    cabin.castShadow = true;
    car.add(cabin);

    // 4 Alloy Wheels with Rubber Tires
    const wheelGeo = new THREE.CylinderGeometry(0.28, 0.28, 0.2, 16);
    const wheelMat = new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: 0.7 });
    const rimMat = new THREE.MeshStandardMaterial({ color: 0xdddddd, metalness: 0.8, roughness: 0.2 });

    const wheelOffsets = [
      [-bodyW / 2 - 0.02, 0.28, -bodyL * 0.3],
      [bodyW / 2 + 0.02, 0.28, -bodyL * 0.3],
      [-bodyW / 2 - 0.02, 0.28, bodyL * 0.3],
      [bodyW / 2 + 0.02, 0.28, bodyL * 0.3]
    ];

    wheelOffsets.forEach(pos => {
      const tire = new THREE.Mesh(wheelGeo, wheelMat);
      tire.rotation.z = Math.PI / 2;
      tire.position.set(...pos);
      car.add(tire);

      const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.21, 8), rimMat);
      rim.rotation.z = Math.PI / 2;
      rim.position.set(...pos);
      car.add(rim);
    });

    // Headlights (glowing LED strips)
    const hlGeo = new THREE.BoxGeometry(0.35, 0.08, 0.05);
    const hlMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
    const hl1 = new THREE.Mesh(hlGeo, hlMat);
    hl1.position.set(-0.5, 0.5, bodyL / 2 + 0.01);
    car.add(hl1);
    const hl2 = hl1.clone();
    hl2.position.set(0.5, 0.5, bodyL / 2 + 0.01);
    car.add(hl2);

    car.position.set(x, 0, z);
    car.rotation.y = Math.PI; // Face towards front / road
    parent.add(car);
  }

  buildRooftopTerrace() {
    const group = new THREE.Group();
    group.name = "rooftop_terrace_furniture";

    // 4-Seat Round Outdoor Patio Dining Table (Matching image!)
    const table = new THREE.Mesh(new THREE.CylinderGeometry(0.65, 0.65, 0.06, 16), this.matDarkWood);
    table.position.set(-8.8, 0.72, -3.5);
    table.castShadow = true;
    group.add(table);

    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.14, 0.7, 8), this.matDarkWood);
    leg.position.set(-8.8, 0.35, -3.5);
    group.add(leg);

    // 4 Wicker Patio Armchairs
    const angles = [0, Math.PI / 2, Math.PI, -Math.PI / 2];
    angles.forEach(ang => {
      const chair = new THREE.Mesh(
        new THREE.BoxGeometry(0.5, 0.6, 0.5),
        new THREE.MeshStandardMaterial({ color: 0x8f7c68, roughness: 0.9 })
      );
      const dist = 1.05;
      chair.position.set(-8.8 + Math.cos(ang) * dist, 0.32, -3.5 + Math.sin(ang) * dist);
      chair.rotation.y = -ang + Math.PI / 2;
      group.add(chair);
    });

    // Potted Ficus Shrubs around Terrace Railings
    const plantSpots = [
      { x: -10.2, z: -4.4 }, { x: -7.2, z: -4.4 },
      { x: -10.2, z: -2.5 }, { x: -7.2, z: -2.5 }
    ];
    plantSpots.forEach(p => {
      const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.14, 0.35, 12), new THREE.MeshStandardMaterial({ color: 0x5a544c }));
      pot.position.set(p.x, 0.175, p.z);
      group.add(pot);
      const shrub = new THREE.Mesh(new THREE.SphereGeometry(0.24, 8, 8), new THREE.MeshStandardMaterial({ color: 0x3d7036 }));
      shrub.position.set(p.x, 0.45, p.z);
      group.add(shrub);
    });

    this.furnitureGroup.add(group);
  }

  buildCeilingAndRoof() {
    // Ceiling slab (toggleable)
    const ceilGeo = new THREE.BoxGeometry(17, 0.15, 12);
    const ceilMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
    const ceilMesh = new THREE.Mesh(ceilGeo, ceilMat);
    ceilMesh.position.set(-0.2, ARCHITECTURAL_PROJECT.ceilingHeightM + 0.08, 0.2);
    this.ceilingGroup.add(ceilMesh);
    this.ceilingGroup.visible = this.showCeiling;
  }

  addCeilingFan(parent, x, y, z) {
    const fan = new THREE.Group();
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 8), this.matChrome);
    rod.position.y = -0.15;
    fan.add(rod);

    const motor = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.06, 16), this.matChrome);
    motor.position.y = -0.3;
    fan.add(motor);

    const bladeGroup = new THREE.Group();
    bladeGroup.name = "fan_blades";
    for (let b = 0; b < 3; b++) {
      const blade = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.01, 0.55), this.matDarkWood);
      blade.position.set(0, -0.3, 0.32);
      const bladeHolder = new THREE.Group();
      bladeHolder.rotation.y = (b * Math.PI * 2) / 3;
      bladeHolder.add(blade);
      bladeGroup.add(bladeHolder);
    }
    fan.add(bladeGroup);
    fan.position.set(x, y, z);
    parent.add(fan);
  }

  setCutawayMode(isCutaway) {
    this.isCutaway = isCutaway;
    this.wallsGroup.clear();
    this.colliders = [];
    this.buildWalls();
    if (isCutaway) {
      this.ceilingGroup.visible = false;
      this.showCeiling = false;
    }
  }

  toggleCeiling(show = null) {
    this.showCeiling = show !== null ? show : !this.showCeiling;
    this.ceilingGroup.visible = this.showCeiling;
    return this.showCeiling;
  }

  interactDoor(doorGroup) {
    if (!doorGroup) return;
    const data = doorGroup.userData;
    data.isOpen = !data.isOpen;
    data.targetAngle = data.isOpen ? -Math.PI / 2 : 0;
    this.sound.playDoorOpen();
    return data.isOpen;
  }

  update(delta) {
    // Smooth door animation
    this.interactiveDoors.forEach(door => {
      const data = door.userData;
      if (Math.abs(data.pivot.rotation.y - data.targetAngle) > 0.01) {
        data.pivot.rotation.y += (data.targetAngle - data.pivot.rotation.y) * 8 * delta;
      }
    });

    // Spin ceiling fans
    this.rootGroup.traverse(child => {
      if (child.name === "fan_blades") {
        child.rotation.y += 6 * delta;
      }
    });
  }
}