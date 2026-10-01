/**
 * LUXE VILLA 3D - Architectural & Engineering Specifications
 * Grounded directly in the architectural blueprints and CAD data.
 * Standard Scale: 1 Three.js unit = 1.0 Meter (1 Foot = 0.3048 Meters)
 */

export const METERS_PER_FOOT = 0.3048;
export const FEET_PER_METER = 3.28084;

export function ftToM(feet, inches = 0) {
  return (feet + inches / 12) * METERS_PER_FOOT;
}

export function mToFt(meters) {
  const totalFeet = meters * FEET_PER_METER;
  const ft = Math.floor(totalFeet);
  const inches = Math.round((totalFeet - ft) * 12);
  return `${ft}'${inches}\"`;
}

export const ARCHITECTURAL_PROJECT = {
  name: "Modern Luxury 4BHK Villa & Terrace Residence",
  classification: "Single-Family Contemporary Bungalow",
  totalBuiltUpAreaSqFt: 2180,
  totalBuiltUpAreaSqM: 202.5,
  ceilingHeightM: 2.9, // 9'6\" standard finished ceiling
  cutawayWallHeightM: 1.25, // 4'1\" architectural dollhouse section
  exteriorWallThicknessM: 0.23, // 9\" load-bearing brick/RCC masonry
  interiorWallThicknessM: 0.12, // 4.5\" partition brick/drywall
  
  doorStandards: {
    mainDoor: { width: 0.95, height: 2.15, label: "Main Entrance Teak Door (3'0\")" },
    bedroomDoor: { width: 0.82, height: 2.10, label: "Bedroom Flush Door (2'9\")" },
    washroomDoor: { width: 0.75, height: 2.05, label: "Washroom Waterproof Door (2'6\")" }
  },

  rooms: [
    {
      id: "living_room",
      number: 1,
      name: "Living Area / Open Hall",
      dimensionsFt: "10'0\" x 15'6\"",
      widthM: ftToM(10, 0), // 3.05m
      depthM: ftToM(15, 6), // 4.72m
      areaSqFt: 155,
      center: { x: -4.8, z: 2.2 },
      floorType: "marble_crema",
      wallColor: 0xf5f3ee,
      description: "Spacious formal living lounge featuring L-shaped modular sectional sofa, solid walnut coffee table, floating TV credenza with 75-inch display, and warm LED cove lighting.",
      features: ["L-Shaped Sectional Sofa", "Oak Coffee Table", "75\" OLED TV Wall Unit", "Cove Lighting", "Large View Windows"],
      lighting: { intensity: 1.2, color: 0xfff4e0, fixtures: 4 },
      photo: "/assets/rooms/room_1_living.jpg",
      cameraTarget: { x: -4.8, y: 1.65, z: 2.2 },
      cameraPos: { x: -4.8, y: 1.65, z: 4.2 }
    },
    {
      id: "dining_hall",
      number: 2,
      name: "Dining & Central Open Hall",
      dimensionsFt: "12'6\" x 13'6\"",
      widthM: ftToM(12, 6), // 3.81m
      depthM: ftToM(13, 6), // 4.11m
      areaSqFt: 169,
      center: { x: -1.5, z: 0.3 },
      floorType: "marble_crema",
      wallColor: 0xf8f6f0,
      description: "Grand central open hall connecting living, kitchen, and suites. Houses an 6-to-8 seater solid oak dining table with modern suspended chandelier and botanical planters.",
      features: ["Solid Oak 6-Seat Dining Suite", "Designer Linear Chandelier", "Open Circulation Corridor", "Architectural Planters"],
      lighting: { intensity: 1.4, color: 0xfff2d6, fixtures: 6 },
      photo: "/assets/rooms/room_2_dining.jpg",
      cameraTarget: { x: -1.5, y: 1.65, z: 0.3 },
      cameraPos: { x: -1.5, y: 1.65, z: 2.2 }
    },
    {
      id: "kitchen",
      number: 3,
      name: "Chef's Gourmet Kitchen",
      dimensionsFt: "10'0\" x 8'0\"",
      widthM: ftToM(10, 0), // 3.05m
      depthM: ftToM(8, 0),  // 2.44m
      areaSqFt: 80,
      center: { x: -4.8, z: -3.5 },
      floorType: "tile_porcelain",
      wallColor: 0xf0efe9,
      description: "Ergonomic L-shaped culinary kitchen equipped with Black Galaxy polished granite countertops, undermount stainless sink, 4-burner cooktop with chimney hood, and double-door stainless refrigerator.",
      features: ["L-Shaped Black Granite Countertop", "4-Burner Gas Cooktop & Hood", "Double-Door Refrigerator", "Stainless Undermount Sink", "Upper Frosted Cabinets"],
      lighting: { intensity: 1.5, color: 0xffffff, fixtures: 3 },
      photo: "/assets/rooms/room_3_kitchen.jpg",
      cameraTarget: { x: -4.8, y: 1.65, z: -3.5 },
      cameraPos: { x: -4.8, y: 1.65, z: -2.3 }
    },
    {
      id: "bedroom_4",
      number: 4,
      name: "Bedroom 4 (Guest Suite)",
      dimensionsFt: "10'6\" x 8'0\"",
      widthM: ftToM(10, 6), // 3.20m
      depthM: ftToM(8, 0),  // 2.44m
      areaSqFt: 84,
      center: { x: -1.5, z: -3.5 },
      floorType: "wood_teak",
      wallColor: 0xf4f1eb,
      description: "Quiet and comfortable bedroom featuring premium parquet wood flooring, Queen-size platform bed with upholstered headboard, dual nightstands with warm ambient table lamps, and full-height built-in wardrobe.",
      features: ["Queen Platform Bed", "Twin Nightstands & Reading Lamps", "Built-In Sliding Wardrobe", "Warm Parquet Flooring"],
      lighting: { intensity: 1.1, color: 0xffeed1, fixtures: 2 },
      photo: "/assets/rooms/room_4_bedroom4.jpg",
      cameraTarget: { x: -1.5, y: 1.65, z: -3.5 },
      cameraPos: { x: -1.5, y: 1.65, z: -2.4 }
    },
    {
      id: "common_washroom",
      number: 5,
      name: "Common Wash Room",
      dimensionsFt: "6'0\" x 7'0\"",
      widthM: ftToM(6, 0), // 1.83m
      depthM: ftToM(7, 0), // 2.13m
      areaSqFt: 42,
      center: { x: -4.8, z: -1.3 },
      floorType: "tile_anthracite",
      wallColor: 0xe6e4dd,
      description: "Conveniently located off the open living and dining area. Outfitted with large-format stone wall cladding, floating vanity with vessel basin, backlit mirror, wall-mounted WC, and shower enclosure.",
      features: ["Floating Vanity & Basin", "Touch-Backlit Mirror", "Wall-Hung Dual-Flush Toilet", "Tempered Glass Shower Screen"],
      lighting: { intensity: 1.2, color: 0xffffff, fixtures: 2 },
      photo: "/assets/rooms/room_5_common_washroom.jpg",
      cameraTarget: { x: -4.8, y: 1.65, z: -1.3 },
      cameraPos: { x: -4.8, y: 1.65, z: -0.6 }
    },
    {
      id: "bedroom_1",
      number: 6,
      name: "Bedroom 1 (Master Suite) + Att. Bath",
      dimensionsFt: "14'0\" x 8'0\" (Bath: 5'0\" x 8'0\")",
      widthM: ftToM(14, 0), // 4.27m
      depthM: ftToM(8, 0),  // 2.44m
      bathWidthM: ftToM(5, 0), // 1.52m
      areaSqFt: 152, // 112 + 40
      center: { x: 2.8, z: -3.5 },
      bathCenter: { x: 5.4, z: -3.5 },
      floorType: "wood_teak",
      wallColor: 0xf5f2ed,
      description: "Executive Master Bedroom suite on the northern wing with private en-suite bathroom. Features King-size bed, nightstands, wardrobe closet, and private 5'x8' luxury attached bathroom.",
      features: ["King Bed Suite", "Private Attached Bathroom (5'x8')", "Custom Walnut Wardrobe", "Ensuite Rain Shower"],
      lighting: { intensity: 1.2, color: 0xffe8c6, fixtures: 3 },
      photo: "/assets/rooms/room_6_bedroom1.jpg",
      cameraTarget: { x: 2.8, y: 1.65, z: -3.5 },
      cameraPos: { x: 2.0, y: 1.65, z: -2.3 }
    },
    {
      id: "bedroom_2",
      number: 7,
      name: "Bedroom 2 (Deluxe Suite) + Att. Bath",
      dimensionsFt: "14'0\" x 8'0\" (Bath: 5'0\" x 8'0\")",
      widthM: ftToM(14, 0), // 4.27m
      depthM: ftToM(8, 0),  // 2.44m
      bathWidthM: ftToM(5, 0), // 1.52m
      areaSqFt: 152,
      center: { x: 2.8, z: -0.8 },
      bathCenter: { x: 5.4, z: -0.8 },
      floorType: "wood_teak",
      wallColor: 0xf4f1ea,
      description: "Deluxe Bedroom Suite featuring natural teak flooring, upholstered headboard, warm reading lamps, double sliding closet, and a private attached bathroom with shower, vanity, and toilet.",
      features: ["King Bed", "Private Attached Bath (5'x8')", "Full-Height Wardrobe", "Warm Acoustic Wood Floors"],
      lighting: { intensity: 1.2, color: 0xffe8c6, fixtures: 3 },
      photo: "/assets/rooms/room_7_bedroom2.jpg",
      cameraTarget: { x: 2.8, y: 1.65, z: -0.8 },
      cameraPos: { x: 2.0, y: 1.65, z: 0.2 }
    },
    {
      id: "bedroom_3",
      number: 8,
      name: "Bedroom 3 (Garden Suite) + Att. Bath",
      dimensionsFt: "14'0\" x 8'0\" (Bath: 5'0\" x 8'0\")",
      widthM: ftToM(14, 0), // 4.27m
      depthM: ftToM(8, 0),  // 2.44m
      bathWidthM: ftToM(5, 0), // 1.52m
      areaSqFt: 152,
      center: { x: 2.8, z: 1.9 },
      bathCenter: { x: 5.4, z: 1.9 },
      floorType: "wood_teak",
      wallColor: 0xf5f2ec,
      description: "Garden view luxury suite overlooking the frontage. Offers generous natural illumination, private attached bath, king-size platform bed, and floor-to-ceiling custom storage cabinetry.",
      features: ["King Bed", "Private Attached Bath (5'x8')", "Louvered Wardrobe", "Bedside Task Lamps"],
      lighting: { intensity: 1.2, color: 0xffe8c6, fixtures: 3 },
      photo: "/assets/rooms/room_8_bedroom3.jpg",
      cameraTarget: { x: 2.8, y: 1.65, z: 1.9 },
      cameraPos: { x: 2.0, y: 1.65, z: 2.9 }
    },
    {
      id: "outer_sitting",
      number: 9,
      name: "Outer Sitting Area / Front Porch",
      dimensionsFt: "12'6\" x 4'0\"",
      widthM: ftToM(12, 6), // 3.81m
      depthM: ftToM(4, 0),  // 1.22m
      areaSqFt: 50,
      center: { x: -1.5, z: 3.4 },
      floorType: "granite_honed",
      wallColor: 0xeae6dc,
      description: "Sheltered architectural front porch and verandah with natural stone steps, twin weather-resistant lounge armchairs, tea table, and ornamental greenery framing the main entry door.",
      features: ["Twin Outdoor Armchairs", "Round Center Table", "Granite Threshold Steps", "Lush Potted Planters"],
      lighting: { intensity: 1.0, color: 0xffeed1, fixtures: 2 },
      photo: "/assets/rooms/room_9_outer_sitting.jpg",
      cameraTarget: { x: -1.5, y: 1.65, z: 3.4 },
      cameraPos: { x: -1.5, y: 1.65, z: 5.2 }
    },
    {
      id: "parking_area",
      number: 10,
      name: "Dual-Car Parking Garage & Portico",
      dimensionsFt: "19'0\" x 12'0\"",
      widthM: ftToM(19, 0), // 5.79m
      depthM: ftToM(12, 0), // 3.66m
      areaSqFt: 228,
      center: { x: 3.6, z: 4.8 },
      floorType: "concrete_pavers",
      wallColor: 0xd8d4cc,
      description: "Wide dual-vehicle parking portico paved with interlocking concrete stone pavers. Accommodates two full-size executive vehicles (White Sedan & Black SUV) with motorized security gate and direct road access.",
      features: ["Dual Car Capacity (White Sedan + Black SUV)", "Interlocking Stone Pavers", "Perimeter Planter Boxes", "Motorized Sliding Gate"],
      lighting: { intensity: 1.1, color: 0xffffff, fixtures: 4 },
      photo: "/assets/rooms/room_10_parking.jpg",
      cameraTarget: { x: 3.6, y: 1.65, z: 4.8 },
      cameraPos: { x: 3.6, y: 2.2, z: 7.2 }
    },
    {
      id: "rooftop_terrace",
      number: 11,
      name: "Empty Roof Top / Sun Terrace",
      dimensionsFt: "12'0\" x 8'0\"",
      widthM: ftToM(12, 0), // 3.66m
      depthM: ftToM(8, 0),  // 2.44m
      areaSqFt: 96,
      center: { x: -8.8, z: -3.5 },
      floorType: "deck_stone",
      wallColor: 0xe8e4db,
      description: "Elevated outdoor open-air rooftop terrace balcony with outdoor porcelain tiles, 4-seat teak patio dining set, perimeter parapet security wall with metal guardrails, and potted ficus shrubs.",
      features: ["4-Seat Outdoor Dining Set", "Safety Parapet & Metal Railing", "Ceramic Patio Decking", "Panoramic Skyline Views"],
      lighting: { intensity: 1.0, color: 0xfff0d8, fixtures: 2 },
      photo: "/assets/rooms/room_11_terrace.jpg",
      cameraTarget: { x: -8.8, y: 1.65, z: -3.5 },
      cameraPos: { x: -8.8, y: 2.2, z: -1.5 }
    }
  ]
};