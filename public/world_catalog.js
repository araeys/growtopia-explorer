(function worldCatalogModule(root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.GTWorldCatalog = api;
  }
})(
  typeof window !== "undefined" ? window : globalThis,
  function createWorldCatalog() {
    const WORLD_WIDTH = 100;
    const WORLD_HEIGHT = 60;
    const TILE_SIZE = 32;

    const CATEGORIES = Object.freeze([
      { key: "all", label: "All", icon: "" },
      { key: "building", label: "Building Blocks", icon: "" },
      { key: "wallpaper", label: "Wallpaper", icon: "️" },
      { key: "platform", label: "Platform & Stairs", icon: "" },
      { key: "door", label: "Door & Portal", icon: "" },
      { key: "sign", label: "Sign & Board", icon: "" },
      { key: "hazard", label: "Hazard", icon: "" },
      { key: "paint", label: "Paint & Colors", icon: "" },
      { key: "lock", label: "Lock & Machine", icon: "" },
      { key: "furniture", label: "Furniture & Items", icon: "" },
      { key: "music", label: "Music", icon: "" }
    ]);

    const PAINT_COLORS = Object.freeze({
      3478: "#ff2222", // Red
      3480: "#ffea00", // Yellow
      3482: "#00e676", // Green
      3484: "#00e5ff", // Aqua
      3486: "#2979ff", // Blue
      3488: "#d500f9", // Purple
      3490: "#212121", // Charcoal
      3492: null       // Varnish (Removes paint)
    });

    function isPaintItem(item) {
      if (!item) return false;
      const id = Number(item.id);
      if (PAINT_COLORS.hasOwnProperty(id)) return true;
      const name = String(item.name || "").toLowerCase();
      return name.includes("paint bucket") || name === "varnish";
    }

    function getPaintColor(item) {
      if (!item) return null;
      const id = Number(item.id);
      if (PAINT_COLORS.hasOwnProperty(id)) return PAINT_COLORS[id];
      const name = String(item.name || "").toLowerCase();
      if (name.includes("red")) return "#ff2222";
      if (name.includes("yellow")) return "#ffea00";
      if (name.includes("green")) return "#00e676";
      if (name.includes("aqua")) return "#00e5ff";
      if (name.includes("blue")) return "#2979ff";
      if (name.includes("purple")) return "#d500f9";
      if (name.includes("charcoal")) return "#212121";
      return null;
    }

    const WEATHERS = Object.freeze([
      { id: "TRANSPARENT", name: " Transparent (No Background)", file: "", code: 999 },
      { id: "EMERALD_CITY", name: "Emerald City", file: "EMERALD_CITY.png", code: 80 },
      { id: "PARADISE_CITY", name: "Paradise City", file: "PARADISE_CITY.png", code: 64 },
      { id: "NEW_YEARS_CELEBRATION", name: "New Year's Celebration", file: "NEW_YEARS_CELEBRATION.png", code: 65 },
      { id: "SUNNY", name: "Sunny Sky", file: "SUNNY.png", code: 1 },
      { id: "NIGHT", name: "Night", file: "NIGHT.png", code: 2 },
      { id: "SUNSET", name: "Sunset", file: "SUNSET.png", code: 3 },
      { id: "DESERT", name: "Arid / Desert", file: "DESERT.png", code: 4 },
      { id: "UNDERSEA", name: "Undersea", file: "UNDERSEA.png", code: 5 },
      { id: "VOLCANO", name: "Volcano", file: "VOLCANO.png", code: 6 },
      { id: "SNOWY", name: "Snowy", file: "SNOWY.png", code: 7 },
      { id: "SNOWY_NIGHT", name: "Snowy Night", file: "SNOWY_NIGHT.png", code: 8 },
      { id: "AUTUMN", name: "Autumn", file: "AUTUMN.png", code: 9 },
      { id: "SPRING", name: "Spring", file: "SPRING.png", code: 10 },
      { id: "SPOOKY", name: "Spooky", file: "SPOOKY.png", code: 11 },
      { id: "MARS", name: "Mars", file: "MARS.png", code: 12 },
      { id: "MOUNT_GROWMORE", name: "Mt. Growmore", file: "MOUNT_GROWMORE.png", code: 13 },
      { id: "JUNGLE", name: "Jungle", file: "JUNGLE.png", code: 14 },
      { id: "ICE_AGE", name: "Epoch: Ice Age", file: "ICE_AGE.png", code: 15 },
      { id: "FLOATING_ISLANDS", name: "Floating Islands", file: "FLOATING_ISLANDS.png", code: 16 },
      { id: "CANDY_LAND", name: "Candyland Blast", file: "CANDY_LAND.png", code: 17 },
      { id: "NEBULA", name: "Nebula", file: "NEBULA.png", code: 18 },
      { id: "NEPTUNES_ATLANTIS", name: "Neptune's Atlantis", file: "NEPTUNES_ATLANTIS.png", code: 19 },
      { id: "PAGODA", name: "Pagoda", file: "PAGODA.png", code: 20 },
      { id: "PLAZA", name: "Plaza", file: "PLAZA.png", code: 21 },
      { id: "POP_CITY", name: "Pop City", file: "POP_CITY.png", code: 22 },
      { id: "RAD_CITY", name: "Radical City Lock", file: "RAD_CITY.png", code: 23 },
      { id: "RAINY_CITY", name: "Rainy City", file: "RAINY_CITY.png", code: 24 },
      { id: "APOCALYPSE", name: "Apocalypse", file: "APOCALYPSE.png", code: 25 },
      { id: "ASCENDED", name: "Ascended Ship", file: "ASCENDED.png", code: 26 },
      { id: "ANCESTRAL_PLANE", name: "Ancestral Plane", file: "ANCESTRAL_PLANE.png", code: 27 },
      { id: "BALLOON_WARZ", name: "Balloon Warz", file: "BALLOON_WARZ.png", code: 28 },
      { id: "BLACK_DIGITAL_RAIN", name: "Black Digital Rain", file: "BLACK_DIGITAL_RAIN.png", code: 29 },
      { id: "BLACK_HOLE", name: "Black Hole", file: "BLACK_HOLE.png", code: 30 },
      { id: "BLOOD_DRAGON", name: "Blood Dragon Lock", file: "BLOOD_DRAGON.png", code: 31 },
      { id: "BOUNTIFUL", name: "Bountiful", file: "BOUNTIFUL.png", code: 32 },
      { id: "COMET2", name: "Comet", file: "COMET2.png", code: 33 },
      { id: "CONCERT_LIGHTS", name: "Concert Lights", file: "CONCERT_LIGHTS.png", code: 34 },
      { id: "CRACK_IN_REALITY", name: "Crack in Reality", file: "CRACK_IN_REALITY.png", code: 35 },
      { id: "DARK_MOUNTAINS", name: "Dark Mountains", file: "DARK_MOUNTAINS.png", code: 36 },
      { id: "DIGITAL_RAIN", name: "Digital Rain", file: "DIGITAL_RAIN.png", code: 37 },
      { id: "DRAGONS_KEEP", name: "Dragon's Keep", file: "DRAGONS_KEEP.png", code: 38 },
      { id: "ENCHANTED_LOCK", name: "Enchanted Lock", file: "ENCHANTED_LOCK.png", code: 39 },
      { id: "FENYX_LOCK", name: "Immortals Fenyx Rising", file: "FENYX_LOCK.png", code: 40 },
      { id: "FRUIT_KINGDOM", name: "Fruit Kingdom", file: "FRUIT_KINGDOM.png", code: 41 },
      { id: "GEMS", name: "Rainin' Gems", file: "GEMS.png", code: 42 },
      { id: "GROWTOPIA_SIGN", name: "Celebrity Hills", file: "GROWTOPIA_SIGN.png", code: 43 },
      { id: "HARVEST", name: "Harvest Moon", file: "HARVEST.png", code: 44 },
      { id: "HEART", name: "Heart", file: "HEART.png", code: 45 },
      { id: "HOLIDAY_HAVEN", name: "Holiday Haven", file: "HOLIDAY_HAVEN.png", code: 46 },
      { id: "LEGENDARY_CITY", name: "Legendary City", file: "LEGENDARY_CITY.png", code: 47 },
      { id: "METEOR", name: "Meteor Shower", file: "METEOR.png", code: 48 },
      { id: "MONOCHROME", name: "Monochrome", file: "MONOCHROME.png", code: 49 },
      { id: "PARTY", name: "Party", file: "PARTY.png", code: 50 },
      { id: "PINEAPPLE", name: "Pineapples", file: "PINEAPPLE.png", code: 51 },
      { id: "PINUSKI_PETAL_PURRFECT_HAVEN", name: "Pinuski's Petal Haven", file: "PINUSKI_PETAL_PURRFECT_HAVEN.png", code: 52 },
      { id: "PROTOSTAR", name: "Protostar Landing", file: "PROTOSTAR.png", code: 53 },
      { id: "RAYMAN_LOCK", name: "Rayman Lock", file: "RAYMAN_LOCK.png", code: 54 },
      { id: "REALM_OF_SPIRITS", name: "Realm of Spirits", file: "REALM_OF_SPIRITS.png", code: 55 },
      { id: "ROYAL_ENCHANTED_LOCK", name: "Royal Enchanted Lock", file: "ROYAL_ENCHANTED_LOCK.png", code: 56 },
      { id: "SOUTH_POLE_WINTERFEST", name: "South Pole Winterfest", file: "SOUTH_POLE_WINTERFEST.png", code: 57 },
      { id: "STEAMPUNK", name: "Steampunk", file: "STEAMPUNK.png", code: 58 },
      { id: "STPATRICKS", name: "St. Patrick's", file: "STPATRICKS.png", code: 59 },
      { id: "SURGERY", name: "Surgery", file: "SURGERY.png", code: 60 },
      { id: "TREASURE", name: "Treasure", file: "TREASURE.png", code: 61 },
      { id: "WARP", name: "Warp", file: "WARP.png", code: 62 },
      { id: "WOLF", name: "Howling Sky", file: "WOLF.png", code: 63 },
      { id: "BLANK", name: "Nothingness (Black)", file: "BLANK.png", code: 0 }
    ]);

    // Held, eaten or crafted items: fists, gems, consumables, components, fish, artifacts, tokens
    const NOT_PLACEABLE_ACTIONS = new Set([0, 1, 4, 8, 19, 20, 37, 64, 107, 112, 114, 115, 129]);

    function isPlaceableItem(item) {
      if (!item || !item.name || item.id === 0 || !item.texture) return false;
      const name = String(item.name).trim();
      if (name.startsWith("Item #") || name.startsWith("null_item") || name === "") return false;

      // Paint Buckets are always placeable
      if (isPaintItem(item)) return true;

      const act = item.action || 0;
      const tex = String(item.texture || "").toLowerCase();
      const cat = String(item.category || "");

      // Exclude Seeds, Wearables/Clothing, and Consumables/Currencies
      if (NOT_PLACEABLE_ACTIONS.has(act) || cat === "Seeds" || cat === "Clothing & Cosmetics" || cat === "Consumables & Currencies") {
        return false;
      }
      if (tex.startsWith("player_") || tex.includes("player_cosmetics") || tex.includes("player_feet") || tex.includes("player_shirt") || tex.includes("player_hair") || tex.includes("player_hat") || tex.includes("player_faceitem") || tex.includes("player_back") || tex.includes("player_eyes") || tex.includes("player_chest")) {
        return false;
      }
      return true;
    }

    function isBackgroundItem(item) {
      if (!item) return false;
      const act = Number(item.action) || 0;
      // In Growtopia items.dat: action === 18 is Wallpaper / Background
      if (act === 18) return true;
      if (item.layer === 0 && act !== 0 && act !== 17 && act !== 15 && act !== 22) return true;
      return false;
    }

    function getItemCategoryKey(item) {
      if (!item) return "all";
      const action = Number(item.action) || 0;
      const name = String(item.name || "").toLowerCase();
      const cat = String(item.category || "").toLowerCase();

      // 0. Paint Buckets & Colors
      if (isPaintItem(item)) {
        return "paint";
      }

      // 1. Wallpaper / Background
      if (action === 18 || isBackgroundItem(item)) {
        return "wallpaper";
      }

      // 2. Hazards (Spikes, Lava, Acid, Deathtraps, Storm Clouds)
      if (
        action === 16 || action === 126 || action === 136 ||
        name.includes("spike") || name.includes("lava") || name.includes("hazard") || name.includes("deathtrap")
      ) {
        return "hazard";
      }

      // 3. Doors & Portals (Main Door, Dungeon Door, VIP Entrance, Portals, Gates)
      if (
        action === 1 || action === 2 || action === 26 || action === 43 || action === 84 ||
        action === 104 || action === 105 || action === 106 || action === 142 ||
        name.includes("door") || name.includes("portal") || /(^|\s|hell|sun)gate\b/.test(name) || name.includes("entrance")
      ) {
        return "door";
      }

      // 4. Signs & Boards (Sign, Pointy Sign, Crappy Sign, Bulletin Board, Checkpoints)
      if (
        action === 4 || action === 10 || action === 27 || action === 34 ||
        /\bsign\b/.test(name) || name.includes("bulletin") || name.includes("guestbook") || name.includes("checkpoint")
      ) {
        return "sign";
      }

      // 5. Platforms & Stairs (Wooden Platform, Ladder, Stairs, Bridges, Climbing Wall)
      if (
        action === 145 ||
        name.includes("platform") || name.includes("ladder") || name.includes("stairs") ||
        name.includes("bridge") || name.includes("lattice") || name.includes("bannister")
      ) {
        return "platform";
      }

      // 6. Locks, Vending & Machines (WL, DL, Weather Machines, Vending, Generators, Magplant, Gaia, Safe)
      if (
        [3, 41, 50, 53, 62, 80, 81, 89, 91, 92, 95, 96, 100, 103, 111, 116, 117, 123, 125, 130, 134].includes(action) ||
        /\block\b/.test(name) || name.includes("weather machine") || name.includes("machine") ||
        name.includes("vending") || name.includes("generator") || name.includes("display") ||
        name.includes("camera") || name.includes("processor") || name.includes("safe") || name.includes("magplant")
      ) {
        return "lock";
      }

      // 7. Music & Audio (Notes, Pianos, Drums, Boomboxes, Audio Racks, Organ)
      if (
        action === 12 || action === 28 || action === 71 || action === 99 ||
        name.includes("music") || name.includes("piano") || name.includes("drum") ||
        name.includes("note") || name.includes("boombox") || name.includes("audio") || name.includes("speaker")
      ) {
        return "music";
      }

      // 8. Furniture & Decorative Items (Tables, Couches, Chairs, Desks, Ovens, Statues, Crops, Beds, Storage)
      if (
        [14, 35, 36, 38, 39, 47, 49, 55, 58, 59, 61, 73, 76, 77, 83, 87, 88, 94, 97, 98, 118, 120, 122, 138, 140].includes(action) ||
        cat.includes("furniture") ||
        /\b(chairs?|tables?|couch|bench|desk|shelf|bed|statue|oven|mannequin|portrait|box|lights?|plant|tree)\b/.test(name)
      ) {
        return "furniture";
      }

      // 9. Building Blocks (Solid Blocks, Bedrock, Soil, Bricks, Tiles, Starship Hull, Minerals)
      if (
        [15, 17, 22, 25, 60, 69, 90, 108, 110, 127, 128, 141, 144].includes(action) ||
        item.spread_type === 2 || cat.includes("building") || cat.includes("blocks")
      ) {
        return "building";
      }

      return "building";
    }

    function isFlippableItem(item) {
      if (!item) return false;
      const catKey = getItemCategoryKey(item);
      return catKey === "furniture" || catKey === "door" || catKey === "sign";
    }

    function filterPlaceableItems(allItems, { query = "", category = "all" } = {}) {
      const q = query.trim().toLowerCase();
      return allItems.filter(item => {
        if (!isPlaceableItem(item)) return false;
        if (category !== "all") {
          const itemCat = getItemCategoryKey(item);
          if (itemCat !== category) return false;
        }
        if (q) {
          const name = String(item.name || "").toLowerCase();
          const id = String(item.id || "");
          if (!name.includes(q) && !id.includes(q)) return false;
        }
        return true;
      });
    }

    function createStandardWorld(width = WORLD_WIDTH, height = WORLD_HEIGHT) {
      width = Math.max(10, Math.min(200, parseInt(width, 10) || WORLD_WIDTH));
      height = Math.max(10, Math.min(200, parseInt(height, 10) || WORLD_HEIGHT));
      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      const surfaceY = Math.floor(height * 0.40);
      const bedrockRows = 6;
      const bedrockCutoff = height - bedrockRows;

      // Deterministic PRNG for reliable procedural generation
      let seed = 48271;
      function rnd() {
        seed = (seed * 16807 + 7) % 2147483647;
        return (seed - 1) / 2147483646;
      }

      // 1. Fill base terrain (Dirt + Cave Background + Bedrock floor)
      for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
          const idx = y * width + x;
          if (y >= surfaceY) {
            if (y < bedrockCutoff) {
              fg[idx] = 2; // Dirt
              bg[idx] = 14; // Cave BG
            } else {
              fg[idx] = 8; // Bedrock
              bg[idx] = 14; // Cave BG
            }
          }
        }
      }

      // 2. Procedural Rock Clusters (ID 10)
      const numRockClusters = Math.floor((width * (bedrockCutoff - surfaceY)) / 40);
      for (let c = 0; c < numRockClusters; c++) {
        const cx = Math.floor(rnd() * width);
        const cy = surfaceY + 2 + Math.floor(rnd() * (bedrockCutoff - surfaceY - 3));
        const clusterSize = 3 + Math.floor(rnd() * 5);
        for (let i = 0; i < clusterSize; i++) {
          const ox = cx + Math.floor(rnd() * 3) - 1;
          const oy = cy + Math.floor(rnd() * 3) - 1;
          if (ox >= 0 && ox < width && oy >= surfaceY && oy < bedrockCutoff) {
            fg[oy * width + ox] = 10; // Rock
          }
        }
      }

      // 3. Deep Lava Veins (ID 4)
      const lavaStartDepth = surfaceY + Math.floor((bedrockCutoff - surfaceY) * 0.45);
      const numLavaClusters = Math.floor(width / 6);
      for (let c = 0; c < numLavaClusters; c++) {
        const cx = Math.floor(rnd() * width);
        const cy = lavaStartDepth + Math.floor(rnd() * (bedrockCutoff - lavaStartDepth - 2));
        const clusterSize = 4 + Math.floor(rnd() * 7);
        for (let i = 0; i < clusterSize; i++) {
          const ox = cx + Math.floor(rnd() * 3) - 1;
          const oy = cy + Math.floor(rnd() * 3) - 1;
          if (ox >= 0 && ox < width && oy >= surfaceY && oy < bedrockCutoff) {
            fg[oy * width + ox] = 4; // Lava
          }
        }
      }

      // 4. Main Spawn Door (Center Surface) + 1 Bedrock tile directly underneath
      const spawnX = Math.floor(width / 2);
      const spawnY = surfaceY - 1;
      fg[spawnY * width + spawnX] = 6; // Main Door
      bg[spawnY * width + spawnX] = 0;
      fg[(spawnY + 1) * width + spawnX] = 8; // Bedrock block under main door

      // 5. Surface trees & wooden plants
      for (const tx of [spawnX - 12, spawnX + 14, spawnX - 28, spawnX + 30]) {
        if (tx >= 3 && tx < width - 3) {
          fg[(surfaceY - 1) * width + tx] = 100; // Wood Block
          fg[(surfaceY - 2) * width + tx] = 100;
          fg[(surfaceY - 3) * width + tx] = 16; // Grass crown
          fg[(surfaceY - 3) * width + (tx - 1)] = 16;
          fg[(surfaceY - 3) * width + (tx + 1)] = 16;
        }
      }

      return {
        width,
        height,
        name: "World",
        weather: "SUNNY",
        weatherCode: 1,
        fg,
        bg,
        paint,
        flags
      };
    }

    function createBlankWorld(width = WORLD_WIDTH, height = WORLD_HEIGHT) {
      width = Math.max(10, Math.min(200, parseInt(width, 10) || WORLD_WIDTH));
      height = Math.max(10, Math.min(200, parseInt(height, 10) || WORLD_HEIGHT));
      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      // Bedrock only at bottom row
      for (let x = 0; x < width; x++) {
        const idx = (height - 1) * width + x;
        fg[idx] = 8;
      }

      return {
        width,
        height,
        name: "Blank World",
        weather: "SUNNY",
        weatherCode: 1,
        fg,
        bg,
        paint,
        flags
      };
    }

    function createFlatWorld(width = WORLD_WIDTH, height = WORLD_HEIGHT) {
      width = Math.max(10, Math.min(200, parseInt(width, 10) || WORLD_WIDTH));
      height = Math.max(10, Math.min(200, parseInt(height, 10) || WORLD_HEIGHT));
      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      const airCutoff = Math.floor(height * 0.55);
      const bedrockCutoff = height - Math.max(1, Math.min(5, Math.floor(height * 0.1)));

      for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
          const idx = y * width + x;
          if (y < airCutoff) {
            fg[idx] = 0;
            bg[idx] = 0;
          } else if (y < bedrockCutoff) {
            fg[idx] = 2; // Dirt
            bg[idx] = 14; // Cave BG
          } else {
            fg[idx] = 8; // Bedrock
            bg[idx] = 14;
          }
        }
      }

      // Door at spawn (x: center, y: ground surface - 1)
      const spawnX = Math.floor(width / 2);
      const spawnY = Math.max(0, airCutoff - 1);
      const doorIdx = spawnY * width + spawnX;
      fg[doorIdx] = 6;
      bg[doorIdx] = 14;

      return {
        width,
        height,
        name: "Flat World",
        weather: "SUNNY",
        weatherCode: 1,
        fg,
        bg,
        paint,
        flags
      };
    }

    function createNatureWorld(width = WORLD_WIDTH, height = WORLD_HEIGHT) {
      width = Math.max(10, Math.min(200, parseInt(width, 10) || WORLD_WIDTH));
      height = Math.max(10, Math.min(200, parseInt(height, 10) || WORLD_HEIGHT));
      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      const baseGroundY = Math.floor(height * 0.60);
      const bedrockCutoff = height - Math.max(1, Math.min(5, Math.floor(height * 0.1)));

      // 1. Natural Rolling Valley Landscape (Grass 16 + Dirt 2 + Cave BG 14)
      const surfaceProfile = new Int32Array(width);
      for (let x = 0; x < width; x++) {
        const hillOffset = Math.round(
          Math.sin((x / width) * Math.PI * 4) * 4 +
          Math.sin((x / width) * Math.PI * 8) * 2 +
          Math.cos((x / width) * Math.PI * 2) * 3
        );
        const surfaceY = Math.max(14, baseGroundY + hillOffset);
        surfaceProfile[x] = surfaceY;

        for (let y = 0; y < height; y++) {
          const idx = y * width + x;
          if (y >= surfaceY) {
            if (y === surfaceY) {
              fg[idx] = 16; // Grass top layer
            } else if (y < bedrockCutoff) {
              fg[idx] = 2; // Dirt
              bg[idx] = 14; // Cave BG
            } else {
              fg[idx] = 8; // Bedrock
              bg[idx] = 14;
            }
          }
        }
      }

      // 2. Garden Landscape: Rustic Fences, Topiary Hedges, and Wildflowers
      const flowerIds = [190, 22, 188, 194]; // Rose, Daisy, Poppy, Mushroom
      for (let x = 2; x < width - 2; x++) {
        const sy = surfaceProfile[x];
        if (sy > 2) {
          if (x % 5 === 0) {
            fg[(sy - 1) * width + x] = 1046; // Rustic Fence
          } else if (x % 6 === 2) {
            fg[(sy - 1) * width + x] = 1004; // Topiary Hedge
          } else if (x % 4 === 1) {
            fg[(sy - 1) * width + x] = flowerIds[(x * 7) % flowerIds.length];
          }
        }
      }

      // 3. Central Town Square: Grand Marble Fountain & Lanterns (X: center - 20 .. center - 14)
      const squareCenterX = Math.floor(width / 2) - 16;
      if (squareCenterX > 4) {
        const sqY = surfaceProfile[squareCenterX];
        fg[(sqY - 1) * width + squareCenterX] = 2964; // Grand Marble Fountain
        fg[(sqY - 1) * width + (squareCenterX - 2)] = 1004; // Hedge
        fg[(sqY - 1) * width + (squareCenterX + 2)] = 1004; // Hedge
        fg[(sqY - 2) * width + (squareCenterX - 3)] = 1054; // Chinese Lantern
        fg[(sqY - 2) * width + (squareCenterX + 3)] = 1054; // Chinese Lantern
      }

      // 4. Central Fairytale Manor & Conservatory (X: center - 10 .. center + 14)
      const lodgeLeft = Math.floor(width / 2) - 8;
      const lodgeRight = lodgeLeft + 22;
      const lodgeGroundY = surfaceProfile[Math.floor(width / 2)];
      const lodgeFloorY = lodgeGroundY - 1;
      const lodgeRoofY = lodgeFloorY - 10;

      // Manor Foundation & Hearth Chimney
      for (let x = lodgeLeft; x <= lodgeRight; x++) {
        for (let y = lodgeFloorY; y <= lodgeGroundY; y++) {
          fg[y * width + x] = 116; // Bricks
        }
      }

      // Manor Interior & Flowery Wallpaper
      for (let y = lodgeRoofY; y < lodgeFloorY; y++) {
        for (let x = lodgeLeft; x <= lodgeRight; x++) {
          const idx = y * width + x;
          const isOuterWall = (x === lodgeLeft || x === lodgeRight || y === lodgeRoofY);
          if (isOuterWall) {
            fg[idx] = 100; // Wood Block framing
          } else {
            bg[idx] = 198; // Flowery Wallpaper interior
            if (y === lodgeFloorY - 5) {
              fg[idx] = 102; // Wooden Platform second floor
            }
            // Windows: Wooden Window & Amber Glass
            if ((y === lodgeFloorY - 2 || y === lodgeFloorY - 7) && (x === lodgeLeft + 4 || x === lodgeRight - 4)) {
              fg[idx] = 58; // Wooden Window
            }
            if ((y === lodgeFloorY - 2 || y === lodgeFloorY - 7) && (x === lodgeLeft + 5 || x === lodgeRight - 5)) {
              bg[idx] = 378; // Amber Glass glow
            }
          }
        }
      }

      // Gabled Roof with Hanging Chinese Lanterns
      for (let rx = lodgeLeft - 2; rx <= lodgeRight + 2; rx++) {
        const offset = Math.min(rx - (lodgeLeft - 2), (lodgeRight + 2) - rx);
        const ry = lodgeRoofY - Math.floor(offset / 2);
        if (ry >= 0) {
          fg[ry * width + rx] = 100; // Wood Block roof
        }
      }
      // Brick Chimney extending from hearth
      for (let cy = lodgeRoofY - 4; cy <= lodgeFloorY; cy++) {
        fg[cy * width + (lodgeRight - 2)] = 116; // Brick Chimney
      }
      // Hanging Chinese Lanterns under eaves
      fg[(lodgeRoofY + 1) * width + (lodgeLeft - 1)] = 1054; // Chinese Lantern
      fg[(lodgeRoofY + 1) * width + (lodgeRight + 1)] = 1054; // Chinese Lantern

      // Entrance Porch: Main Door, House Entrance, and Welcome Sign
      const spawnX = lodgeLeft + 5;
      fg[(lodgeFloorY - 1) * width + spawnX] = 6; // Main Door
      fg[(lodgeFloorY - 1) * width + (spawnX + 6)] = 224; // House Entrance
      fg[(lodgeFloorY - 1) * width + (spawnX + 11)] = 24; // Pointy Sign "RIVERDALE BOTANICAL MANOR"

      // 5. Ancient Canopy Great Tree with Treehouses & Climbing Vines (Left Side: X: 10)
      function buildGreatTree(trunkX) {
        const tGroundY = surfaceProfile[trunkX];
        const trunkH = 11;
        const crownTop = tGroundY - trunkH - 4;

        // Wood trunk with climbing vines
        for (let y = tGroundY - trunkH; y < tGroundY; y++) {
          fg[y * width + trunkX] = 100;
          fg[y * width + (trunkX + 1)] = 100;
          if (y % 2 === 0) {
            fg[y * width + (trunkX - 1)] = 1308; // Climbing Vine
          }
        }

        // Tree Canopy: Grass & Topiary Hedge foliage + Hanging Lanterns
        for (let cy = crownTop; cy <= tGroundY - trunkH + 2; cy++) {
          const radius = 6 - Math.abs(cy - (crownTop + 3));
          for (let cx = trunkX - radius; cx <= trunkX + radius + 1; cx++) {
            if (cx >= 0 && cx < width && cy >= 0) {
              const cIdx = cy * width + cx;
              if (fg[cIdx] === 0) {
                if (cy === tGroundY - trunkH && (cx === trunkX - 2 || cx === trunkX + 3)) {
                  fg[cIdx] = 102; // Treehouse Platform
                } else if (cy === crownTop + 1 || cx === trunkX - radius || cx === trunkX + radius + 1) {
                  fg[cIdx] = 1004; // Topiary Hedge leaves
                } else {
                  fg[cIdx] = 16; // Grass foliage
                }
              }
            }
          }
        }
        // Hanging Lanterns
        fg[(tGroundY - trunkH + 1) * width + (trunkX - 3)] = 1054;
        fg[(tGroundY - trunkH + 1) * width + (trunkX + 4)] = 1054;
      }

      buildGreatTree(10);

      // 6. Hillside Windmill & Farmstead (Right Side: X: width - 14)
      const millX = width - 14;
      const millGroundY = surfaceProfile[millX];
      const millH = 10;
      for (let y = millGroundY - millH; y < millGroundY; y++) {
        fg[y * width + millX] = 100; // Windmill wood tower
        fg[y * width + (millX + 1)] = 100;
        bg[y * width + millX] = 118;
        bg[y * width + (millX + 1)] = 118;
      }
      // Windmill Sails (Wooden Platforms & Glass)
      const sailCenterY = millGroundY - millH;
      fg[sailCenterY * width + (millX - 2)] = 102; // Sail Left
      fg[sailCenterY * width + (millX - 1)] = 102;
      fg[sailCenterY * width + (millX + 2)] = 102; // Sail Right
      fg[sailCenterY * width + (millX + 3)] = 102;
      fg[(sailCenterY - 2) * width + millX] = 102; // Sail Up
      fg[(sailCenterY - 1) * width + millX] = 102;
      fg[(sailCenterY + 2) * width + millX] = 102; // Sail Down
      fg[(sailCenterY + 1) * width + millX] = 102;
      fg[sailCenterY * width + millX] = 56; // Hub Glass

      // 7. Wooden Suspension Bridges Connecting the Valley
      for (let bx = 14; bx < lodgeLeft - 1; bx++) {
        const by = lodgeRoofY + 2;
        fg[by * width + bx] = 102; // Wooden Platform Bridge
      }
      for (let bx = lodgeRight + 2; bx < millX - 2; bx++) {
        const by = lodgeRoofY + 2;
        fg[by * width + bx] = 102; // Wooden Platform Bridge
      }

      return {
        width,
        height,
        name: "Nature World",
        weather: "SPRING",
        weatherCode: 10,
        fg,
        bg,
        paint,
        flags
      };
    }

    function createParkourWorld(width = WORLD_WIDTH, height = WORLD_HEIGHT) {
      width = Math.max(10, Math.min(200, parseInt(width, 10) || WORLD_WIDTH));
      height = Math.max(10, Math.min(200, parseInt(height, 10) || WORLD_HEIGHT));
      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      // 1. Deadly Bottom Abyss (Lava Sea at Y 58 + Bedrock at Y 59)
      const bedrockY = height - 1;
      const lavaY = height - 2;
      for (let x = 0; x < width; x++) {
        fg[bedrockY * width + x] = 8; // Bedrock floor
        fg[lavaY * width + x] = 4;   // Lava sea
      }

      // 2. High-Tech Pro Lobby Hub (X: 3..16, Y: 46..54)
      const lobbyLeft = 4;
      const lobbyRight = 16;
      const lobbyFloorY = height - 8;

      for (let x = lobbyLeft; x <= lobbyRight; x++) {
        for (let y = lobbyFloorY; y < height - 2; y++) {
          fg[y * width + x] = 2010; // Glowy Block base
          bg[y * width + x] = 740;  // Neon Lights wallpaper
        }
      }
      // Lobby neon battlements & torches
      fg[(lobbyFloorY - 1) * width + lobbyLeft] = 2010;
      fg[(lobbyFloorY - 1) * width + lobbyRight] = 2010;
      fg[(lobbyFloorY - 2) * width + lobbyLeft] = 696;
      fg[(lobbyFloorY - 2) * width + lobbyRight] = 696;

      // Spawn Main Door & Checkpoint #0 & Welcome Sign
      const spawnX = lobbyLeft + 4;
      fg[(lobbyFloorY - 1) * width + spawnX] = 6; // Main Door
      fg[(lobbyFloorY - 1) * width + (spawnX + 3)] = 410; // Authentic Checkpoint
      fg[(lobbyFloorY - 1) * width + (spawnX + 6)] = 24; // Pointy Sign "THE APEX GAUNTLET - 4 STAGES"

      // 3. Pro Parkour Stages (Ascending Multi-Level Gauntlet)
      const parkourObstacles = [
        // Stage 1: Neon Pinball & Sproinger Launch (Y: height - 11 .. height - 19)
        { x: 19, y: height - 10, w: 4, type: "glow_pad" },
        { x: 25, y: height - 12, w: 3, type: "bumper_pad" }, // Pinball Bumper
        { x: 30, y: height - 15, w: 3, type: "sproinger_pad" }, // Pinball Sproinger
        { x: 35, y: height - 18, w: 4, type: "cloud_pad" },
        
        // Stage 2: Tower 1 with Official Checkpoint & Laser Grid Hurdle
        { x: 41, y: height - 22, w: 6, type: "checkpoint_tower", checkpointNum: 1 },
        { x: 49, y: height - 25, w: 4, type: "laser_grid" }, // Laser Grid electric hurdles!
        { x: 55, y: height - 28, w: 3, type: "glow_pad" },
        { x: 60, y: height - 31, w: 4, type: "spikes_bridge" }, // Death Spikes
        { x: 66, y: height - 34, w: 3, type: "bumper_pad" }, // Pinball Bumper
        
        // Stage 3: Tower 2 with Checkpoint #2 & High Cloud Jump
        { x: 72, y: height - 37, w: 6, type: "checkpoint_tower", checkpointNum: 2 },
        { x: 66, y: height - 41, w: 4, type: "cloud_pad" },
        { x: 59, y: height - 44, w: 3, type: "sproinger_pad" },
        { x: 52, y: height - 47, w: 4, type: "laser_grid" },
        { x: 44, y: height - 50, w: 4, type: "spikes_bridge" },
        { x: 36, y: height - 52, w: 4, type: "cloud_pad" },

        // Stage 4: Grand Apex Victory Sky Citadel (X: 10..28, Y: 4..12)
        { x: 10, y: 12, w: 18, type: "victory_citadel" }
      ];

      parkourObstacles.forEach(ob => {
        if (ob.type === "glow_pad") {
          for (let i = 0; i < ob.w; i++) {
            const px = ob.x + i;
            if (px < width && ob.y < height) {
              fg[ob.y * width + px] = 2010; // Glowy Block
              bg[ob.y * width + px] = 740;  // Neon Lights BG
            }
          }
        } else if (ob.type === "bumper_pad") {
          for (let i = 0; i < ob.w; i++) {
            const px = ob.x + i;
            if (px < width && ob.y < height) {
              fg[ob.y * width + px] = 358; // Cloudstone Block
              if (i === 1 && ob.y > 1) {
                fg[(ob.y - 1) * width + px] = 526; // Pinball Bumper
              }
            }
          }
        } else if (ob.type === "sproinger_pad") {
          for (let i = 0; i < ob.w; i++) {
            const px = ob.x + i;
            if (px < width && ob.y < height) {
              fg[ob.y * width + px] = 2010; // Glowy Block
              if (i === 1 && ob.y > 1) {
                fg[(ob.y - 1) * width + px] = 624; // Pinball Sproinger
              }
            }
          }
        } else if (ob.type === "cloud_pad") {
          for (let i = 0; i < ob.w; i++) {
            const px = ob.x + i;
            if (px < width && ob.y < height) {
              fg[ob.y * width + px] = 728; // Clouds
              if (ob.y + 1 < height) fg[(ob.y + 1) * width + px] = 728;
            }
          }
        } else if (ob.type === "laser_grid") {
          for (let i = 0; i < ob.w; i++) {
            const px = ob.x + i;
            if (px < width && ob.y < height) {
              fg[ob.y * width + px] = 2010; // Glowy Block
              if (i >= 1 && i <= 2 && ob.y > 1) {
                fg[(ob.y - 1) * width + px] = 5666; // Laser Grid hurdle!
              }
            }
          }
        } else if (ob.type === "spikes_bridge") {
          for (let i = 0; i < ob.w; i++) {
            const px = ob.x + i;
            if (px < width && ob.y < height) {
              fg[ob.y * width + px] = 358; // Cloudstone base
              if (i === 1 && ob.y > 1) {
                fg[(ob.y - 1) * width + px] = 162; // Death Spikes
              }
            }
          }
        } else if (ob.type === "checkpoint_tower") {
          for (let i = 0; i < ob.w; i++) {
            const px = ob.x + i;
            for (let ty = ob.y; ty <= ob.y + 4 && ty < height - 2; ty++) {
              if (px < width) {
                fg[ty * width + px] = 2010; // Glowy Block
                bg[ty * width + px] = 740;  // Neon Lights BG
              }
            }
          }
          if (ob.y > 1) {
            fg[(ob.y - 1) * width + (ob.x + 1)] = 410; // Authentic Checkpoint!
            fg[(ob.y - 1) * width + (ob.x + 3)] = 30;  // Dungeon Door
            fg[(ob.y - 1) * width + (ob.x + 5)] = 24;  // Sign "CHECKPOINT " + ob.checkpointNum
          }
        } else if (ob.type === "victory_citadel") {
          // Grand floating victory castle in the sky
          for (let i = 0; i < ob.w; i++) {
            const px = ob.x + i;
            for (let ty = ob.y; ty <= ob.y + 4; ty++) {
              if (px < width) {
                fg[ty * width + px] = 2010; // Glowy Block
                bg[ty * width + px] = 740;  // Neon Lights BG
              }
            }
          }
          // Battlements, Display Box Trophies, Finish Portcullis
          fg[(ob.y - 1) * width + ob.x] = 2010;
          fg[(ob.y - 1) * width + (ob.x + ob.w - 1)] = 2010;
          fg[(ob.y - 2) * width + ob.x] = 696;
          fg[(ob.y - 2) * width + (ob.x + ob.w - 1)] = 696;
          fg[(ob.y - 1) * width + (ob.x + 2)] = 1422; // Trophy Display Box!
          fg[(ob.y - 1) * width + (ob.x + Math.floor(ob.w / 2))] = 60; // Portcullis Finish
          fg[(ob.y - 1) * width + (ob.x + ob.w - 3)] = 1422; // Trophy Display Box!
          fg[(ob.y - 1) * width + (ob.x + Math.floor(ob.w / 2) + 3)] = 24; // Sign "VICTORY! CHAMPION!"

          // 1-Way Return Chute down to start lobby (Wooden Platforms drop shaft)
          const chuteX = ob.x - 2;
          if (chuteX >= 2) {
            for (let cy = ob.y; cy < height - 8; cy += 4) {
              fg[cy * width + chuteX] = 102; // Wooden Platform drop
            }
          }
        }
      });

      return {
        width,
        height,
        name: "Parkour Arena",
        weather: "FLOATING_ISLANDS",
        weatherCode: 16,
        fg,
        bg,
        paint,
        flags
      };
    }

    function createHorrorWorld(width = WORLD_WIDTH, height = WORLD_HEIGHT) {
      width = Math.max(10, Math.min(200, parseInt(width, 10) || WORLD_WIDTH));
      height = Math.max(10, Math.min(200, parseInt(height, 10) || WORLD_HEIGHT));
      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      const castleLeft = 6;
      const castleRight = width - 6;
      const castleTopY = 8;
      const floor1Y = 20;
      const floor2Y = 34;
      const floor3Y = 48;
      const lavaFloorY = height - 3;
      const bedrockY = height - 1;

      // 1. Bedrock Base & Subterranean Lava Lakes
      for (let x = 0; x < width; x++) {
        fg[bedrockY * width + x] = 8;
        if (x >= 14 && x <= width - 14) {
          fg[lavaFloorY * width + x] = 4; // Boiling Lava Lake
          fg[(lavaFloorY + 1) * width + x] = 4;
        } else {
          fg[lavaFloorY * width + x] = 680; // Grimstone
        }
      }

      // 2. Full Interior Gothic Building & Haunted House Wallpapers
      for (let y = castleTopY; y < lavaFloorY; y++) {
        for (let x = castleLeft; x <= castleRight; x++) {
          if (y < floor1Y) {
            bg[y * width + x] = 990; // Gothic Building BG
          } else if (y < floor2Y) {
            bg[y * width + x] = 1194; // Haunted House BG
          } else {
            bg[y * width + x] = 4186; // Haunted Darkness BG
          }
        }
      }

      // 3. Castle Outer Walls: Grimstone, Evil Bricks & Gargoyle Parapets
      for (let y = castleTopY; y <= lavaFloorY; y++) {
        fg[y * width + castleLeft] = 680; // Grimstone left wall
        fg[y * width + (castleLeft + 1)] = 248; // Evil Bricks
        fg[y * width + (castleRight - 1)] = 248; // Evil Bricks
        fg[y * width + castleRight] = 680; // Grimstone right wall
      }
      // Parapets with Stone Gargoyles & Torches
      for (let x = castleLeft - 2; x <= castleRight + 2; x += 3) {
        fg[(castleTopY - 1) * width + x] = 680; // Grimstone battlements
        if (x === castleLeft || x === castleRight) {
          fg[(castleTopY - 2) * width + x] = 988; // Gargoyle statue!
        }
      }

      // 4. Floor 1: Grand Vampire Keep & Graveyard Portal (Y: 20)
      for (let x = castleLeft; x <= castleRight; x++) {
        fg[floor1Y * width + x] = (x % 4 === 0) ? 680 : 248; // Grimstone & Evil Bricks
      }
      // Haunted Gothic Windows
      for (let wx = castleLeft + 8; wx <= castleRight - 8; wx += 14) {
        fg[(floor1Y - 4) * width + wx] = 4188; // Haunted Window
        fg[(floor1Y - 5) * width + wx] = 4188;
      }
      // Spawn: Haunted Door & Graveyard Tombstones
      const spawnX = Math.floor(width / 2);
      fg[(floor1Y - 1) * width + spawnX] = 4190; // Haunted Door Spawn!
      fg[(floor1Y - 1) * width + (spawnX - 4)] = 784; // Tombstone
      fg[(floor1Y - 1) * width + (spawnX + 4)] = 784; // Tombstone
      fg[(floor1Y - 1) * width + (spawnX - 2)] = 696; // Torch
      fg[(floor1Y - 1) * width + (spawnX + 2)] = 696; // Torch
      fg[(floor1Y - 1) * width + (spawnX + 7)] = 24;  // Sign "CASTLE RAVENSCROFT"

      // 5. Floor 2: Dungeon Prison Cells, Iron Bars & Cobwebs (Y: 34)
      for (let x = castleLeft; x <= castleRight; x++) {
        if (x < castleLeft + 8 || x > castleRight - 8 || (x > spawnX - 14 && x < spawnX + 14)) {
          fg[floor2Y * width + x] = 680; // Grimstone floor
        } else {
          fg[floor2Y * width + x] = 102; // Wooden Platform catwalk
        }
      }
      // Jail Cells with Iron Bars, Cobwebs, and Death Spikes
      for (let cellX of [castleLeft + 6, castleLeft + 18, castleRight - 18, castleRight - 6]) {
        for (let py = floor2Y - 5; py < floor2Y; py++) {
          fg[py * width + cellX] = 684; // Iron Bars!
        }
        fg[(floor2Y - 1) * width + (cellX - 2)] = 162; // Death Spikes
        fg[(floor2Y - 4) * width + (cellX - 2)] = 1238; // Hanging Cobweb!
        fg[(floor2Y - 1) * width + (cellX + 2)] = 696; // Torch
      }

      // 6. Floor 3: Ancient Underworld Crypt & Sacrificial Altar (Y: 48)
      for (let x = castleLeft; x <= castleRight; x++) {
        if (x > castleLeft + 12 && x < castleRight - 12) {
          fg[floor3Y * width + x] = 680; // Grimstone crypt platform
        } else {
          fg[floor3Y * width + x] = 102; // Wooden Platforms
        }
      }
      // Sacrificial Stone Altar & Crypt Doors
      fg[(floor3Y - 1) * width + spawnX] = 680; // Altar
      fg[(floor3Y - 2) * width + spawnX] = 696; // Altar Flame
      fg[(floor3Y - 1) * width + (spawnX - 4)] = 30; // Dungeon Door
      fg[(floor3Y - 1) * width + (spawnX + 4)] = 162; // Spikes
      fg[(floor3Y - 3) * width + (spawnX - 3)] = 1238; // Cobweb

      return {
        width,
        height,
        name: "Horror Dungeon",
        weather: "SPOOKY",
        weatherCode: 11,
        fg,
        bg,
        paint,
        flags
      };
    }

    function createSciFiWorld(width = WORLD_WIDTH, height = WORLD_HEIGHT) {
      width = Math.max(10, Math.min(200, parseInt(width, 10) || WORLD_WIDTH));
      height = Math.max(10, Math.min(200, parseInt(height, 10) || WORLD_HEIGHT));
      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      // Bedrock at bottom floor
      for (let x = 0; x < width; x++) {
        fg[(height - 1) * width + x] = 8;
      }

      const shipLeft = 8;
      const shipRight = width - 8;
      const shipTopY = 10;
      const shipBottomY = height - 12;
      const bridgeFloorY = 22;
      const deck2FloorY = 34;

      // 1. Sleek High-Tech Outer Hull (ID 324 High Tech Block + ID 186 Steel Block)
      for (let y = shipTopY; y <= shipBottomY; y++) {
        fg[y * width + shipLeft] = 324; // High Tech Block left hull
        fg[y * width + (shipLeft + 1)] = 186; // Steel inner plating
        fg[y * width + (shipRight - 1)] = 186;
        fg[y * width + shipRight] = 324; // High Tech Block right hull
      }
      for (let x = shipLeft; x <= shipRight; x++) {
        fg[shipTopY * width + x] = 324; // Roof hull
        fg[shipBottomY * width + x] = 324; // Keel hull
      }

      // Interior Wallpaper (High Tech Wall ID 322 + Space Connector ID 1154)
      for (let y = shipTopY + 1; y < shipBottomY; y++) {
        for (let x = shipLeft + 2; x < shipRight - 1; x++) {
          bg[y * width + x] = (y < bridgeFloorY) ? 322 : 1154; // High Tech Wall & Space Connector
        }
      }

      // 2. Command Bridge & Flight Deck (Deck 1, Y: 22)
      for (let x = shipLeft + 2; x < shipRight - 1; x++) {
        fg[bridgeFloorY * width + x] = (x % 6 === 0) ? 324 : 102; // High Tech pillars & Platform floors
      }
      // Panoramic Starlight Windows (Glass Panes ID 56)
      for (let wx = shipLeft + 12; wx <= shipRight - 12; wx += 8) {
        fg[(bridgeFloorY - 4) * width + wx] = 56;
        fg[(bridgeFloorY - 5) * width + wx] = 56;
      }

      // 3. Cyber Science Lab & Operations (Deck 2, Y: 34)
      for (let x = shipLeft + 2; x < shipRight - 1; x++) {
        fg[deck2FloorY * width + x] = 324; // High Tech floor
      }

      // 4. Left Wing: Pressurized Airlock Hangar with Forcefield Barrier (X: shipLeft..shipLeft + 20)
      const airlockDoorX = shipLeft + 6;
      fg[(bridgeFloorY - 1) * width + airlockDoorX] = 6; // Main Airlock Door Spawn
      fg[(bridgeFloorY - 1) * width + (airlockDoorX + 3)] = 1162; // Forcefield energy shield!
      fg[(bridgeFloorY - 2) * width + (airlockDoorX + 3)] = 1162; // Forcefield energy shield!
      fg[(bridgeFloorY - 1) * width + (airlockDoorX + 6)] = 2586; // Holographic Sign "AIRLOCK SEALED"

      // 5. Center Bridge: Space Command Seat, Science Station & Plasma Globe
      const centerBridgeX = Math.floor(width / 2);
      fg[(bridgeFloorY - 1) * width + centerBridgeX] = 2068; // Space Command Seat (Captain's Chair)
      fg[(bridgeFloorY - 1) * width + (centerBridgeX - 3)] = 928;  // Science Station Supercomputer
      fg[(bridgeFloorY - 1) * width + (centerBridgeX + 3)] = 5204; // Pulsing Plasma Globe
      fg[(bridgeFloorY - 1) * width + (centerBridgeX + 6)] = 2586; // Holographic Sign "USS HYPERION"

      // 6. Right Wing: Plasma Reactor Core & Time-Space Warp Rupture (X: shipRight - 22..shipRight - 4)
      const reactorLeft = shipRight - 18;
      const reactorRight = shipRight - 4;
      for (let ry = bridgeFloorY + 2; ry <= deck2FloorY - 2; ry++) {
        for (let rx = reactorLeft; rx <= reactorRight; rx++) {
          const isContainment = (rx === reactorLeft || rx === reactorRight || ry === bridgeFloorY + 2 || ry === deck2FloorY - 2);
          if (isContainment) {
            fg[ry * width + rx] = 324; // High Tech containment
          } else {
            fg[ry * width + rx] = 4; // Superheated Lava Plasma Core!
          }
        }
      }
      // Forcefield barrier on reactor door & Time-Space Rupture
      fg[(deck2FloorY - 1) * width + (reactorLeft - 2)] = 1162; // Forcefield barrier
      fg[(deck2FloorY - 1) * width + (reactorLeft - 5)] = 382;  // Time-Space Rupture anomaly!
      fg[(deck2FloorY - 1) * width + (reactorLeft - 8)] = 28;   // Danger Sign "REACTOR OVERLOAD HAZARD"

      // 7. External Solar Panel Wings (ID 1130 Solar Panel)
      for (let ax = shipLeft - 6; ax < shipLeft; ax++) {
        fg[bridgeFloorY * width + ax] = 1130; // Solar Panel
        fg[(bridgeFloorY - 1) * width + ax] = 1130; // Solar Panel
      }
      for (let ax = shipRight + 1; ax <= shipRight + 6 && ax < width; ax++) {
        fg[bridgeFloorY * width + ax] = 1130; // Solar Panel
        fg[(bridgeFloorY - 1) * width + ax] = 1130; // Solar Panel
      }

      return {
        width,
        height,
        name: "Sci-Fi Station",
        weather: "NEBULA",
        weatherCode: 18,
        fg,
        bg,
        paint,
        flags
      };
    }

    function generateMaze(options = {}) {
      const width = Math.max(10, Math.min(200, parseInt(options.width, 10) || WORLD_WIDTH));
      const height = Math.max(10, Math.min(200, parseInt(options.height, 10) || WORLD_HEIGHT));
      const theme = options.theme || "gothic"; // "nature" | "gothic" | "scifi" | "brick"
      const corridorWidth = Math.max(1, Math.min(3, parseInt(options.corridorWidth, 10) || 2));
      const hazardDensity = options.hazardDensity || "low"; // "none" | "low" | "medium" | "high"
      const addTreasures = options.addTreasures !== false;

      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      // 1. Theme Configuration
      let wallId = 680; // Grimstone
      let secWallId = 248; // Evil Bricks
      let bgId = 990; // Gothic Building
      let hazardId = 162; // Death Spikes
      let doorId = 30; // Dungeon Door
      let finishGateId = 60; // Portcullis
      let propId = 696; // Torch
      let weather = "SPOOKY";
      let weatherCode = 11;
      let worldName = "Gothic Labyrinth";

      if (theme === "nature") {
        wallId = 1004; // Hedge
        secWallId = 1046; // Rustic Fence
        bgId = 0; // Sky
        hazardId = 194; // Mushroom / Spikes
        doorId = 224; // House Entrance
        finishGateId = 2964; // Grand Fountain
        propId = 1054; // Chinese Lantern
        weather = "SPRING";
        weatherCode = 10;
        worldName = "Garden Maze";
      } else if (theme === "scifi") {
        wallId = 324; // High Tech Block
        secWallId = 186; // Steel Block
        bgId = 322; // High Tech Wall
        hazardId = 5666; // Laser Grid
        doorId = 1162; // Forcefield
        finishGateId = 382; // Time-Space Rupture
        propId = 5204; // Plasma Globe
        weather = "NEBULA";
        weatherCode = 18;
        worldName = "Cyber Labyrinth";
      } else if (theme === "brick") {
        wallId = 116; // Bricks
        secWallId = 100; // Wood Block
        bgId = 118; // Brick Background
        hazardId = 162; // Death Spikes
        doorId = 6; // Main Door
        finishGateId = 60; // Portcullis
        propId = 696; // Torch
        weather = "SUNNY";
        weatherCode = 1;
        worldName = "Brick Catacombs";
      }

      // Fill world with wall blocks and bg initially
      for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
          const idx = y * width + x;
          if (y === height - 1) {
            fg[idx] = 8; // Bedrock at very bottom
          } else {
            fg[idx] = (x + y) % 5 === 0 ? secWallId : wallId;
          }
          if (bgId > 0 && y < height - 1) {
            bg[idx] = bgId;
          }
        }
      }

      // 2. Maze Grid Dimensions (Cell step = corridorWidth + 1)
      const step = corridorWidth + 1;
      const marginX = 2;
      const marginY = 3;
      const cols = Math.floor((width - marginX * 2) / step);
      const rows = Math.floor((height - marginY * 2 - 2) / step);

      if (cols < 2 || rows < 2) {
        // Fallback for tiny dimensions
        for (let y = marginY; y < height - 3; y++) {
          for (let x = marginX; x < width - marginX; x++) {
            fg[y * width + x] = 0;
          }
        }
        fg[(height - 4) * width + 4] = 6;
        return { width, height, name: worldName, weather, weatherCode, fg, bg, paint, flags };
      }

      const visited = new Uint8Array(cols * rows);
      const stack = [];
      const deadEnds = [];

      // Start at (0, 0)
      visited[0] = 1;
      stack.push({ cx: 0, cy: 0 });

      // Directions: [dx, dy]
      const dirs = [
        { dx: 0, dy: -1 }, // Up
        { dx: 1, dy: 0 },  // Right
        { dx: 0, dy: 1 },  // Down
        { dx: -1, dy: 0 }  // Left
      ];

      function carveCell(cx, cy) {
        const startX = marginX + cx * step;
        const startY = marginY + cy * step;
        for (let dy = 0; dy < corridorWidth; dy++) {
          for (let dx = 0; dx < corridorWidth; dx++) {
            const tx = startX + dx;
            const ty = startY + dy;
            if (tx < width && ty < height) {
              fg[ty * width + tx] = 0; // Clear path
            }
          }
        }
      }

      function carvePassage(cx1, cy1, cx2, cy2) {
        const x1 = marginX + cx1 * step;
        const y1 = marginY + cy1 * step;
        const x2 = marginX + cx2 * step;
        const y2 = marginY + cy2 * step;

        const minX = Math.min(x1, x2);
        const maxX = Math.max(x1 + corridorWidth - 1, x2 + corridorWidth - 1);
        const minY = Math.min(y1, y2);
        const maxY = Math.max(y1 + corridorWidth - 1, y2 + corridorWidth - 1);

        for (let y = minY; y <= maxY; y++) {
          for (let x = minX; x <= maxX; x++) {
            if (x < width && y < height) {
              fg[y * width + x] = 0; // Clear passage
            }
          }
        }
      }

      carveCell(0, 0);

      // 3. Recursive Backtracking Maze Generation
      while (stack.length > 0) {
        const current = stack[stack.length - 1];
        const unvisitedNeighbors = [];

        // Shuffle directions
        const shuffledDirs = [...dirs].sort(() => Math.random() - 0.5);

        for (const dir of shuffledDirs) {
          const nx = current.cx + dir.dx;
          const ny = current.cy + dir.dy;
          if (nx >= 0 && nx < cols && ny >= 0 && ny < rows) {
            const nIdx = ny * cols + nx;
            if (!visited[nIdx]) {
              unvisitedNeighbors.push({ cx: nx, cy: ny });
            }
          }
        }

        if (unvisitedNeighbors.length > 0) {
          const next = unvisitedNeighbors[0];
          visited[next.cy * cols + next.cx] = 1;
          carvePassage(current.cx, current.cy, next.cx, next.cy);
          stack.push(next);
        } else {
          const popped = stack.pop();
          if (popped.cx !== 0 || popped.cy !== 0) {
            deadEnds.push(popped);
          }
        }
      }

      // 4. Entrance Hub (Spawn) at Top-Left (0, 0)
      const spawnTileX = marginX;
      const spawnTileY = marginY + corridorWidth - 1;
      fg[spawnTileY * width + spawnTileX] = 6; // Main Door Spawn
      // Bedrock / platform directly underneath spawn
      if (spawnTileY + 1 < height) {
        fg[(spawnTileY + 1) * width + spawnTileX] = wallId;
      }
      if (spawnTileX + 1 < width) {
        fg[spawnTileY * width + (spawnTileX + 1)] = 24; // Welcome Sign
      }

      // 5. Exit Gateway at Farthest Cell (cols - 1, rows - 1)
      const exitCellX = cols - 1;
      const exitCellY = rows - 1;
      const exitTileX = marginX + exitCellX * step;
      const exitTileY = marginY + exitCellY * step + corridorWidth - 1;
      
      fg[exitTileY * width + exitTileX] = finishGateId; // Finish Portcullis / Gateway
      if (exitTileX + 1 < width) {
        fg[exitTileY * width + (exitTileX + 1)] = 1422; // Trophy Display Box!
      }
      if (exitTileY - 1 >= 0) {
        fg[(exitTileY - 1) * width + exitTileX] = propId; // Lantern/Torch
      }

      // 6. Hazards & Treasures in Dead-Ends
      const hazardChance = hazardDensity === "high" ? 0.6 : (hazardDensity === "medium" ? 0.35 : (hazardDensity === "low" ? 0.15 : 0));
      deadEnds.forEach((de, idx) => {
        const tx = marginX + de.cx * step;
        const ty = marginY + de.cy * step + corridorWidth - 1;

        if (de.cx === exitCellX && de.cy === exitCellY) return; // Don't block exit
        if (de.cx === 0 && de.cy === 0) return; // Don't block spawn

        const rand = Math.random();
        if (hazardChance > 0 && rand < hazardChance) {
          fg[ty * width + tx] = hazardId; // Hazard Trap
        } else if (addTreasures && rand > 0.75) {
          if (idx % 2 === 0) {
            fg[ty * width + tx] = 1422; // Display Box Treasure
          } else {
            fg[ty * width + tx] = propId; // Light source
          }
        }
      });

      return {
        width,
        height,
        name: worldName,
        weather,
        weatherCode,
        fg,
        bg,
        paint,
        flags
      };
    }

    function generateDungeon(options = {}) {
      const width = Math.max(10, Math.min(200, parseInt(options.width, 10) || WORLD_WIDTH));
      const height = Math.max(10, Math.min(200, parseInt(options.height, 10) || WORLD_HEIGHT));
      const theme = options.theme || "gothic";
      const numRoomsRequested = Math.max(4, Math.min(15, parseInt(options.numRooms, 10) || 8));
      const hazardDensity = options.hazardDensity || "medium";
      const addTreasures = options.addTreasures !== false;

      const total = width * height;
      const fg = new Uint16Array(total);
      const bg = new Uint16Array(total);
      const paint = new Uint16Array(total);
      const flags = new Uint8Array(total);

      // Theme configuration
      let wallId = 680; // Grimstone
      let secWallId = 248; // Evil Bricks
      let bgId = 990; // Gothic Building
      let hazardId = 162; // Death Spikes
      let doorId = 30; // Dungeon Door
      let finishGateId = 60; // Portcullis
      let propId = 696; // Torch
      let weather = "SPOOKY";
      let weatherCode = 11;
      let worldName = "Gothic Dungeon Quest";

      if (theme === "nature") {
        wallId = 1004; // Hedge
        secWallId = 1046; // Rustic Fence
        bgId = 198; // Flowery Wallpaper
        hazardId = 194; // Mushroom
        doorId = 224; // House Entrance
        finishGateId = 2964; // Grand Fountain
        propId = 1054; // Chinese Lantern
        weather = "SPRING";
        weatherCode = 10;
        worldName = "Botanical Dungeon";
      } else if (theme === "scifi") {
        wallId = 324; // High Tech Block
        secWallId = 186; // Steel Block
        bgId = 322; // High Tech Wall
        hazardId = 5666; // Laser Grid
        doorId = 1162; // Forcefield
        finishGateId = 382; // Time-Space Rupture
        propId = 5204; // Plasma Globe
        weather = "NEBULA";
        weatherCode = 18;
        worldName = "Sci-Fi Dungeon Station";
      } else if (theme === "brick") {
        wallId = 116; // Bricks
        secWallId = 100; // Wood Block
        bgId = 118; // Brick Background
        hazardId = 162; // Death Spikes
        doorId = 6; // Main Door
        finishGateId = 60; // Portcullis
        propId = 696; // Torch
        weather = "SUNNY";
        weatherCode = 1;
        worldName = "Catacomb Quest";
      }

      // Fill world with solid rock / wall
      for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
          const idx = y * width + x;
          if (y === height - 1) {
            fg[idx] = 8; // Bedrock
          } else {
            fg[idx] = (x + y) % 4 === 0 ? secWallId : wallId;
          }
          if (bgId > 0 && y < height - 1) {
            bg[idx] = bgId;
          }
        }
      }

      // 1. Generate Non-Overlapping Rooms
      const rooms = [];
      const minRoomSize = 6;
      const maxRoomSize = 12;
      let attempts = 0;

      while (rooms.length < numRoomsRequested && attempts < 100) {
        attempts++;
        const rw = minRoomSize + Math.floor(Math.random() * (maxRoomSize - minRoomSize + 1));
        const rh = Math.min(rw, minRoomSize + Math.floor(Math.random() * (maxRoomSize - minRoomSize)));
        const rx = 3 + Math.floor(Math.random() * (width - rw - 6));
        const ry = 3 + Math.floor(Math.random() * (height - rh - 8));

        // Check overlap with margin
        let overlap = false;
        for (const other of rooms) {
          if (
            rx < other.x + other.w + 2 &&
            rx + rw + 2 > other.x &&
            ry < other.y + other.h + 2 &&
            ry + rh + 2 > other.y
          ) {
            overlap = true;
            break;
          }
        }

        if (!overlap) {
          rooms.push({ x: rx, y: ry, w: rw, h: rh, centerX: Math.floor(rx + rw / 2), centerY: Math.floor(ry + rh / 2) });
        }
      }

      // 2. Carve Rooms & Interior Platforms
      rooms.forEach((rm, rIdx) => {
        for (let y = rm.y; y < rm.y + rm.h; y++) {
          for (let x = rm.x; x < rm.x + rm.w; x++) {
            if (x < width && y < height) {
              fg[y * width + x] = 0; // Clear room interior
            }
          }
        }

        // Add middle wooden platform if room is tall (>= 8)
        if (rm.h >= 8) {
          const midY = rm.y + Math.floor(rm.h / 2);
          for (let x = rm.x; x < rm.x + rm.w; x++) {
            fg[midY * width + x] = 102; // Wooden Platform
          }
        }

        // Room props and specialization
        if (rIdx === 0) {
          // Spawn Room (Entrance Hall)
          const spawnX = rm.x + 2;
          const spawnY = rm.y + rm.h - 1;
          fg[spawnY * width + spawnX] = 6; // Main Door Spawn
          fg[spawnY * width + (spawnX + 2)] = 24; // Pointy Sign "DUNGEON ENTRANCE"
          fg[(spawnY - 2) * width + rm.x + 1] = propId;
          fg[(spawnY - 2) * width + rm.x + rm.w - 2] = propId;
        } else if (rIdx === rooms.length - 1) {
          // Boss / Treasure Vault
          const vaultFloorY = rm.y + rm.h - 1;
          fg[vaultFloorY * width + rm.centerX] = finishGateId; // Boss Gate
          if (rm.centerX + 2 < rm.x + rm.w) fg[vaultFloorY * width + (rm.centerX + 2)] = 1422; // Trophy Display Box
          if (rm.centerX - 2 >= rm.x) fg[vaultFloorY * width + (rm.centerX - 2)] = 1422; // Trophy Display Box
          fg[(vaultFloorY - 2) * width + rm.centerX] = propId;
        } else {
          // Intermediate chambers (Jail cell / Traps / Checkpoints)
          const floorY = rm.y + rm.h - 1;
          if (rIdx % 3 === 1) {
            // Jail Cell: Iron bars & cobweb
            for (let py = rm.y; py < floorY; py++) {
              fg[py * width + rm.x + 2] = 684; // Iron Bars
            }
            fg[floorY * width + rm.x + 1] = 1238; // Cobweb
            fg[floorY * width + (rm.x + rm.w - 2)] = propId;
          } else if (rIdx % 3 === 2) {
            // Hazard chamber: Spikes / laser grid
            if (hazardDensity !== "none") {
              fg[floorY * width + rm.centerX] = hazardId;
              if (rm.centerX + 1 < rm.x + rm.w) fg[floorY * width + (rm.centerX + 1)] = hazardId;
            }
            fg[(floorY - 2) * width + rm.x + 1] = propId;
          } else {
            // Sanctuary chamber: Checkpoint & Door
            fg[floorY * width + rm.centerX] = 410; // Checkpoint
            fg[floorY * width + (rm.centerX + 2)] = doorId; // Dungeon Door
          }
        }
      });

      // 3. Connect Rooms with Corridors (with platforms for vertical jumps)
      for (let i = 0; i < rooms.length - 1; i++) {
        const r1 = rooms[i];
        const r2 = rooms[i + 1];

        // Horizontal corridor
        const minX = Math.min(r1.centerX, r2.centerX);
        const maxX = Math.max(r1.centerX, r2.centerX);
        const cy = r1.centerY;

        for (let x = minX; x <= maxX; x++) {
          for (let dy = 0; dy < 2; dy++) {
            const ty = cy + dy;
            if (x < width && ty < height) {
              fg[ty * width + x] = 0;
            }
          }
        }

        // Vertical corridor
        const minY = Math.min(r1.centerY, r2.centerY);
        const maxY = Math.max(r1.centerY, r2.centerY);
        const cx = r2.centerX;

        for (let y = minY; y <= maxY; y++) {
          for (let dx = 0; dx < 2; dx++) {
            const tx = cx + dx;
            if (tx < width && y < height) {
              fg[y * width + tx] = 0;
              // If corridor drops vertically, add wooden platforms for climbing
              if (y % 3 === 0 && dx === 0) {
                fg[y * width + tx] = 102; // Wooden Platform ledge
              }
            }
          }
        }
      }

      // Guarantee Main Spawn Door (item 6) in Room 0
      if (rooms.length > 0) {
        const startRoom = rooms[0];
        const sY = startRoom.y + startRoom.h - 1;
        const sX = startRoom.x + 1;
        if (sX < width && sY < height) {
          fg[sY * width + sX] = 6; // Main White Door
          if (sY + 1 < height) fg[(sY + 1) * width + sX] = 8; // Bedrock base
        }
      }

      return {
        width,
        height,
        name: worldName,
        weather,
        weatherCode,
        fg,
        bg,
        paint,
        flags
      };
    }

    function getWeathers() {
      return WEATHERS;
    }

    function getWeatherById(id) {
      return WEATHERS.find(w => w.id === id || w.file === id || String(w.code) === String(id)) || WEATHERS[0];
    }

    return Object.freeze({
      WORLD_WIDTH,
      WORLD_HEIGHT,
      TILE_SIZE,
      CATEGORIES,
      PAINT_COLORS,
      WEATHERS,
      getWeathers,
      isPlaceableItem,
      isBackgroundItem,
      isPaintItem,
      getPaintColor,
      getItemCategoryKey,
      isFlippableItem,
      filterPlaceableItems,
      createStandardWorld,
      createBlankWorld,
      createFlatWorld,
      createNatureWorld,
      createParkourWorld,
      createHorrorWorld,
      createSciFiWorld,
      generateMaze,
      generateDungeon,
      getWeatherById
    });
  }
);
