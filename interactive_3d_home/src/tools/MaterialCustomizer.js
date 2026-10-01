import * as THREE from "three";

/**
 * MaterialCustomizer
 * Real-time architectural finish and material switcher.
 */
export class MaterialCustomizer {
  constructor(houseBuilder) {
    this.house = houseBuilder;
  }

  setFloorMaterial(preset) {
    let newMat = this.house.matMarbleFloor;
    switch (preset) {
      case "marble":
        newMat = this.house.matMarbleFloor;
        break;
      case "wood_oak":
        newMat = this.house.matWoodFloor;
        break;
      case "wood_dark":
        newMat = this.house.matDarkWood;
        break;
      case "concrete":
        newMat = this.house.matPaverFloor;
        break;
      case "tile_dark":
        newMat = this.house.matTileFloor;
        break;
    }

    // Apply to living/dining and circulation floors
    this.house.floorsGroup.children.forEach(mesh => {
      const room = mesh.userData?.room;
      if (room && (room.id === "living_room" || room.id === "dining_hall")) {
        mesh.material = newMat;
      }
    });
  }

  setWallColor(hexColor) {
    this.house.matWall.color.setHex(hexColor);
  }
}