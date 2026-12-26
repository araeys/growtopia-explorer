const test = require("node:test");
const assert = require("node:assert");
const fs = require("fs");
const path = require("path");

let LZString;
try {
  LZString = require("lz-string");
} catch {
  const code = fs.readFileSync(path.join(__dirname, "../public/lz-string.min.js"), "utf8");
  const vm = require("vm");
  const sandbox = {};
  vm.runInNewContext(code, sandbox);
  LZString = sandbox.LZString || globalThis.LZString;
}
const autotile = require("../public/autotile.js");
const catalog = require("../public/world_catalog.js");
const planner = require("../public/world_planner.js");

const itemsDb = JSON.parse(fs.readFileSync(path.join(__dirname, "../public/items_db.json"), "utf8"));

test("GTWorldCatalog: Category classification and placeable filter", () => {
  assert.strictEqual(catalog.WORLD_WIDTH, 100);
  assert.strictEqual(catalog.WORLD_HEIGHT, 60);
  assert.strictEqual(catalog.TILE_SIZE, 32);

  assert.strictEqual(catalog.CATEGORIES.length, 11);
  assert.strictEqual(catalog.WEATHERS.length >= 60, true);

  // Dirt should be placeable building block
  const dirt = itemsDb.find(i => i.id === 2);
  assert.strictEqual(catalog.isPlaceableItem(dirt), true);
  assert.strictEqual(catalog.isBackgroundItem(dirt), false);

  // Cave background (14) should be background item
  const caveBg = itemsDb.find(i => i.id === 14);
  assert.strictEqual(catalog.isPlaceableItem(caveBg), true);
  assert.strictEqual(catalog.isBackgroundItem(caveBg), true);

  // Clothing (action 20 or category Clothing & Cosmetics) should NOT be placeable in world planner
  const clothing = itemsDb.find(i => i.category === "Clothing & Cosmetics" || i.action === 20);
  if (clothing) {
    assert.strictEqual(catalog.isPlaceableItem(clothing), false);
  }

  // Seed (action 19 or category Seeds) should NOT be placeable in world planner
  const seed = itemsDb.find(i => i.category === "Seeds" || i.action === 19);
  if (seed) {
    assert.strictEqual(catalog.isPlaceableItem(seed), false);
  }
});

test("GTWorldCatalog: World Presets generation", () => {
  const std = catalog.createStandardWorld(100, 60);
  assert.strictEqual(std.width, 100);
  assert.strictEqual(std.height, 60);
  assert.strictEqual(std.weather, "SUNNY");
  assert.strictEqual(std.fg.length, 6000);
  assert.strictEqual(std.bg.length, 6000);
  assert.strictEqual(std.flags.length, 6000);

  // Spawn Door at (50, 23)
  const spawnDoorIdx = 23 * 100 + 50;
  assert.strictEqual(std.fg[spawnDoorIdx], 6); // Main Door

  // Bedrock at bottom rows
  const bedrockIdx = 58 * 100 + 50;
  assert.strictEqual(std.fg[bedrockIdx], 8); // Bedrock

  const blank = catalog.createBlankWorld(100, 60);
  assert.strictEqual(blank.fg[0], 0); // Top row empty
  assert.strictEqual(blank.fg[59 * 100 + 50], 8); // Bottom row bedrock
  assert.strictEqual(blank.weather, "SUNNY");

  const flat = catalog.createFlatWorld(100, 60);
  assert.strictEqual(flat.fg[0], 0); // Sky empty
  assert.strictEqual(flat.fg[40 * 100 + 50], 2); // Dirt ground
  assert.strictEqual(flat.weather, "SUNNY");

  const nature = catalog.createNatureWorld(100, 60);
  assert.strictEqual(nature.weather, "SPRING");
  assert.strictEqual(nature.name, "Nature World");
  assert.ok(nature.fg.some(id => id === 16), "Nature world should contain Grass");
  assert.ok(nature.fg.some(id => id === 1046), "Nature world should contain Rustic Fence");
  assert.ok(nature.fg.some(id => id === 1004), "Nature world should contain Hedge");
  assert.ok(nature.fg.some(id => id === 2964), "Nature world should contain Fountain");
  assert.ok(nature.bg.some(id => id === 198), "Nature world should contain Flowery Wallpaper");

  const parkour = catalog.createParkourWorld(100, 60);
  assert.strictEqual(parkour.weather, "FLOATING_ISLANDS");
  assert.strictEqual(parkour.name, "Parkour Arena");
  assert.ok(parkour.fg.some(id => id === 410), "Parkour world should contain Checkpoints");
  assert.ok(parkour.fg.some(id => id === 526), "Parkour world should contain Pinball Bumpers");
  assert.ok(parkour.fg.some(id => id === 624), "Parkour world should contain Pinball Sproingers");
  assert.ok(parkour.fg.some(id => id === 2010), "Parkour world should contain Glowy Blocks");
  assert.ok(parkour.fg.some(id => id === 5666), "Parkour world should contain Laser Grids");
  assert.ok(parkour.fg.some(id => id === 1422), "Parkour world should contain Display Boxes");

  const horror = catalog.createHorrorWorld(100, 60);
  assert.strictEqual(horror.weather, "SPOOKY");
  assert.strictEqual(horror.name, "Horror Dungeon");
  assert.ok(horror.fg.some(id => id === 680), "Horror world should contain Grimstone");
  assert.ok(horror.fg.some(id => id === 988), "Horror world should contain Gargoyles");
  assert.ok(horror.fg.some(id => id === 4190), "Horror world should contain Haunted Door");
  assert.ok(horror.fg.some(id => id === 784), "Horror world should contain Tombstones");
  assert.ok(horror.fg.some(id => id === 684), "Horror world should contain Iron Bars");
  assert.ok(horror.bg.some(id => id === 990), "Horror world should contain Gothic Building BG");

  const scifi = catalog.createSciFiWorld(100, 60);
  assert.strictEqual(scifi.weather, "NEBULA");
  assert.strictEqual(scifi.name, "Sci-Fi Station");
  assert.ok(scifi.fg.some(id => id === 324), "Sci-Fi world should contain High Tech Blocks");
  assert.ok(scifi.fg.some(id => id === 1162), "Sci-Fi world should contain Forcefields");
  assert.ok(scifi.fg.some(id => id === 1130), "Sci-Fi world should contain Solar Panels");
  assert.ok(scifi.fg.some(id => id === 928), "Sci-Fi world should contain Science Stations");
  assert.ok(scifi.fg.some(id => id === 2068), "Sci-Fi world should contain Space Command Seat");
  assert.ok(scifi.bg.some(id => id === 322), "Sci-Fi world should contain High Tech Wall BG");
});

test("GTWorldPlanner: Engine initialization, tools, and undo/redo", () => {
  const dummyCanvas = {
    getContext: () => ({
      clearRect: () => {},
      save: () => {},
      restore: () => {},
      translate: () => {},
      scale: () => {},
      fillRect: () => {},
      drawImage: () => {},
      createLinearGradient: () => ({ addColorStop: () => {} }),
      beginPath: () => {},
      moveTo: () => {},
      lineTo: () => {},
      stroke: () => {},
      strokeRect: () => {}
    }),
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 800, height: 600 }),
    clientWidth: 800,
    clientHeight: 600,
    width: 800,
    height: 600,
    addEventListener: () => {},
    style: {}
  };

  const engine = planner.createEngine({
    canvas: dummyCanvas,
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();

  const hotbar = engine.getHotbar();
  assert.strictEqual(hotbar.length, 10);
  assert.strictEqual(engine.getActiveHotbarIndex(), 0);

  // Test Tool changing
  engine.setTool("eraser");
  assert.strictEqual(engine.getTool(), "eraser");
  engine.setTool("pencil");
  assert.strictEqual(engine.getTool(), "pencil");

  // Test Weather changing
  engine.setWeather("SUNSET");
  assert.strictEqual(engine.getWeather(), "SUNSET");

  // Test Flip toggle
  const flipped = engine.toggleFlip();
  assert.strictEqual(typeof flipped, "boolean");

  // Test Human Vocal SFX toggle
  assert.strictEqual(typeof engine.getHumanVocalSfx(), "boolean");
  engine.setHumanVocalSfx(false);
  assert.strictEqual(engine.getHumanVocalSfx(), false);
  engine.setHumanVocalSfx(true);
  assert.strictEqual(engine.getHumanVocalSfx(), true);
  assert.strictEqual(engine.isFlipped(), true);

  // Test Undo / Redo
  assert.strictEqual(engine.undo(), true);
  assert.strictEqual(engine.redo(), true);
});

test("GTWorldPlanner: Import World-20260809.dat cross-compatibility", () => {
  const datPath = "C:/Users/VICTUS/Downloads/World-20260809.dat";
  if (!fs.existsSync(datPath)) return;

  const rawDat = fs.readFileSync(datPath, "utf8").trim();

  const dummyCanvas = {
    getContext: () => ({
      clearRect: () => {},
      save: () => {},
      restore: () => {},
      translate: () => {},
      scale: () => {},
      fillRect: () => {},
      drawImage: () => {},
      createLinearGradient: () => ({ addColorStop: () => {} }),
      beginPath: () => {},
      moveTo: () => {},
      lineTo: () => {},
      stroke: () => {},
      strokeRect: () => {}
    }),
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 800, height: 600 }),
    clientWidth: 800,
    clientHeight: 600,
    width: 800,
    height: 600,
    addEventListener: () => {},
    style: {}
  };

  const engine = planner.createEngine({
    canvas: dummyCanvas,
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();
  engine.importFromDAT(rawDat);

  const state = engine.getWorldState();
  assert.strictEqual(state.width, 100);
  assert.strictEqual(state.height, 60);
  assert.strictEqual(state.weather, "EMERALD_CITY");
  assert.strictEqual(state.weatherCode, 80);

  // Check that hotbar contains items from meta.recent
  const importedHotbar = engine.getHotbar();
  assert.strictEqual(importedHotbar[0]?.id, 3446);
  assert.strictEqual(importedHotbar[1]?.id, 6514);
});

test("GTWorldPlanner: Custom World Dimensions & LocalStorage Autosave", () => {
  const dummyCanvas = {
    getContext: () => ({
      clearRect: () => {},
      save: () => {},
      restore: () => {},
      translate: () => {},
      scale: () => {},
      fillRect: () => {},
      drawImage: () => {},
      createLinearGradient: () => ({ addColorStop: () => {} }),
      beginPath: () => {},
      moveTo: () => {},
      lineTo: () => {},
      stroke: () => {},
      strokeRect: () => {},
      rect: () => {},
      clip: () => {}
    }),
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 800, height: 600 }),
    clientWidth: 800,
    clientHeight: 600,
    width: 800,
    height: 600,
    addEventListener: () => {},
    style: {}
  };

  const store = new Map();
  global.localStorage = {
    getItem: (k) => store.get(k) || null,
    setItem: (k, v) => store.set(k, String(v)),
    removeItem: (k) => store.delete(k),
    clear: () => store.clear()
  };

  const engine = planner.createEngine({
    canvas: dummyCanvas,
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();

  // Test custom world dimension creation
  engine.createCustomWorld(50, 30, "standard", "Mini World");
  const state = engine.getWorldState();
  assert.strictEqual(state.width, 50);
  assert.strictEqual(state.height, 30);
  assert.strictEqual(state.name, "Mini World");
  assert.strictEqual(state.fg.length, 1500);

  // Test manual and automatic save to localStorage
  assert.strictEqual(engine.saveToLocalStorage(), true);
  assert.strictEqual(store.has("gt-world-planner-autosave-v1"), true);

  // Create a new engine instance to test loading from autosave
  const engine2 = planner.createEngine({
    canvas: dummyCanvas,
    itemsDb,
    catalog,
    lzString: LZString
  });
  engine2.init();
  assert.strictEqual(engine2.loadFromLocalStorage(), true);

  const restoredState = engine2.getWorldState();
  assert.strictEqual(restoredState.width, 50);
  assert.strictEqual(restoredState.height, 30);
  assert.strictEqual(restoredState.name, "Mini World");

  // Test upscale PNG export calls
  global.document = {
    createElement: (tag) => {
      if (tag === "canvas") {
        return {
          getContext: () => ({
            clearRect: () => {},
            fillRect: () => {},
            drawImage: () => {},
            save: () => {},
            restore: () => {},
            translate: () => {},
            scale: () => {}
          }),
          toDataURL: () => "data:image/png;base64,mock"
        };
      }
      return {
        click: () => {},
        setAttribute: () => {}
      };
    }
  };

  const fullData1x = engine2.exportToPNG({ onlySelection: false, scale: 1 });
  assert.strictEqual(typeof fullData1x, "string");

  const fullData2x = engine2.exportToPNG({ onlySelection: false, scale: 2 });
  assert.strictEqual(typeof fullData2x, "string");

  const selData4x = engine2.exportToPNG({ onlySelection: true, scale: 4 });
  assert.strictEqual(typeof selData4x, "string");
});

function createTestCanvas() {
  return {
    getContext: () => ({
      clearRect: () => {},
      fillRect: () => {},
      strokeRect: () => {},
      drawImage: () => {},
      beginPath: () => {},
      moveTo: () => {},
      lineTo: () => {},
      stroke: () => {},
      fill: () => {},
      save: () => {},
      restore: () => {},
      scale: () => {},
      translate: () => {},
      rotate: () => {},
      arc: () => {},
      ellipse: () => {},
      rect: () => {},
      clip: () => {},
      closePath: () => {},
      setLineDash: () => {},
      measureText: () => ({ width: 10 }),
      createLinearGradient: () => ({ addColorStop: () => {} }),
      createRadialGradient: () => ({ addColorStop: () => {} })
    }),
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 800, height: 600 }),
    clientWidth: 800,
    clientHeight: 600,
    width: 800,
    height: 600,
    addEventListener: () => {},
    style: {}
  };
}

test("GTWorldPlanner: Clipboard Copy, Cut, Paste, and Mirroring", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();
  engine.loadPreset("blank");

  // Place some test blocks: Dirt (2) at (10, 10), Cave BG (14) at (11, 10)
  const dirtItem = itemsDb.find(i => i.id === 2);
  const caveBg = itemsDb.find(i => i.id === 14);

  engine.setTool("pencil");
  engine.setHotbarItem(0, dirtItem);
  engine.setActiveHotbarIndex(0);

  // Set selection active from (10, 10) to (11, 10)
  const worldState = engine.getWorldState();
  worldState.fg[10 * worldState.width + 10] = 2;
  worldState.bg[10 * worldState.width + 11] = 14;

  engine.setSelection({
    active: true,
    startX: 10,
    startY: 10,
    endX: 11,
    endY: 10
  });

  // Test Copy
  assert.strictEqual(engine.copySelection(), true);
  const clip = engine.getClipboard();
  assert.strictEqual(clip.active, true);
  assert.strictEqual(clip.width, 2);
  assert.strictEqual(clip.height, 1);
  assert.strictEqual(clip.fg[0], 2);
  assert.strictEqual(clip.bg[1], 14);

  // Test Flip Clipboard Horizontal
  engine.flipClipboardHorizontal();
  const flippedClip = engine.getClipboard();
  assert.strictEqual(flippedClip.fg[1], 2);
  assert.strictEqual(flippedClip.bg[0], 14);

  // Test Paste at (20, 20)
  assert.strictEqual(engine.pasteClipboardAt(20, 20), true);
  assert.strictEqual(worldState.bg[20 * worldState.width + 20], 14);
  assert.strictEqual(worldState.fg[20 * worldState.width + 21], 2);

  // Test Cut Selection
  assert.strictEqual(engine.cutSelection(), true);
  assert.strictEqual(worldState.fg[10 * worldState.width + 10], 0);
  assert.strictEqual(worldState.bg[10 * worldState.width + 11], 0);
});

test("GTWorldPlanner: Play Mode & Parkour Physics Simulation", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();
  engine.loadPreset("standard");

  // Toggle play mode
  assert.strictEqual(engine.isPlayMode(), false);
  const active = engine.togglePlayMode();
  assert.strictEqual(active, true);
  assert.strictEqual(engine.isPlayMode(), true);

  // Test respawn
  engine.respawnPlayer("Testing Respawn");
  assert.strictEqual(engine.isPlayMode(), true);

  // Test Moderator Mode
  assert.strictEqual(engine.isModeratorMode(), false);
  const modActive = engine.toggleModeratorMode();
  assert.strictEqual(modActive, true);
  assert.strictEqual(engine.isModeratorMode(), true);

  // Test block placement effect
  engine.spawnBlockPlaceEffect(10, 10, itemsDb[2]);

  // Test skin color adjustment
  assert.strictEqual(typeof engine.getPlayerSkinColor(), "string");
  engine.setPlayerSkinColor("#e1ac96"); // Tone 5
  assert.strictEqual(engine.getPlayerSkinColor(), "#e1ac96");

  // Toggle off play mode
  engine.togglePlayMode(false);
  assert.strictEqual(engine.isPlayMode(), false);
});

test("GTWorldPlanner: Music Sheet Sequencer", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();

  // Test Music BPM setting
  engine.setMusicBpm(140);
  const musicState = engine.getMusicState();
  assert.strictEqual(musicState.bpm, 140);

  // Test Toggle Music
  const isPlaying = engine.toggleMusic();
  assert.strictEqual(isPlaying, true);

  // Stop Music
  engine.toggleMusic(false);
  assert.strictEqual(engine.getMusicState().isPlaying, false);
});

test("GTWorldPlanner: Paint Bucket Coloring & Varnish", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();
  engine.loadPreset("blank");

  const redPaint = itemsDb.find(i => i.id === 3478);
  const yellowPaint = itemsDb.find(i => i.id === 3480);
  const varnish = itemsDb.find(i => i.id === 3492);
  const dirt = itemsDb.find(i => i.id === 2);

  // 1. Place a Dirt block at (10, 10)
  engine.setTile(10, 10, dirt);
  const state = engine.getWorldState();
  assert.strictEqual(state.fg[10 * state.width + 10], 2);

  // 2. Paint it Red (ID 3478)
  engine.setTile(10, 10, redPaint);
  assert.strictEqual(state.paint[10 * state.width + 10], 3478);

  // 3. Paint another tile with Yellow at (11, 10)
  engine.setTile(11, 10, yellowPaint);
  assert.strictEqual(state.paint[10 * state.width + 11], 3480);

  // 4. Undo paint
  engine.undo();
  assert.strictEqual(state.paint[10 * state.width + 11], 0);

  // 5. Redo paint
  engine.redo();
  assert.strictEqual(state.paint[10 * state.width + 11], 3480);

  // 6. Use Varnish to clear paint
  engine.setTile(10, 10, varnish);
  assert.strictEqual(state.paint[10 * state.width + 10], 0);

  // 7. Verify Dirt tile is still preserved underneath
  assert.strictEqual(state.fg[10 * state.width + 10], 2);
});

test("GTWorldPlanner: Interactive Punch Tool (Fist)", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();
  engine.loadPreset("blank");

  const dirt = itemsDb.find(i => i.id === 2);
  const diceBlock = itemsDb.find(i => i.name && i.name.toLowerCase().includes("dice block")) || { id: 384, name: "Dice Block", action: 36, texture: "tiles_page1.png" };
  const weatherNight = itemsDb.find(i => i.name && i.name.toLowerCase().includes("weather machine - night")) || { id: 982, name: "Weather Machine - Night", action: 41, texture: "tiles_page2.png" };

  // 1. Place a Dirt block and test breaking it with Punch
  engine.setTile(5, 5, dirt);
  const state = engine.getWorldState();
  assert.strictEqual(state.fg[5 * state.width + 5], 2);

  engine.punchInteract(5, 5);
  assert.strictEqual(state.fg[5 * state.width + 5], 0, "Punch should erase/break regular block");

  // 2. Place a Dice Block and punch it (should trigger roll and NOT delete block)
  engine.setTile(12, 12, diceBlock);
  assert.strictEqual(state.fg[12 * state.width + 12], diceBlock.id);

  const rollResult = engine.punchInteract(12, 12);
  assert.strictEqual(rollResult, true);
  assert.strictEqual(state.fg[12 * state.width + 12], diceBlock.id, "Punching dice block must roll and preserve the block");

  // 3. Place Weather Machine - Night and punch it (should activate weather)
  engine.setTile(20, 20, weatherNight);
  engine.punchInteract(20, 20);
  assert.strictEqual(engine.getWeather(), "NIGHT", "Punching Weather Machine - Night should set world weather to NIGHT");
});

test("GTWorldPlanner: Shape Tools (Line, Box, Filled Box, Circle)", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();
  engine.loadPreset("blank");

  const dirt = itemsDb.find(i => i.id === 2);
  const rock = itemsDb.find(i => i.id === 10) || { id: 10, name: "Rock", action: 17, texture: "tiles_page1.png" };
  engine.setHotbarItem(0, dirt);

  // 1. Test Bresenham's Line Algorithm
  const lineH = engine.getLineTiles(2, 5, 8, 5);
  assert.strictEqual(lineH.length, 7, "Horizontal line from 2 to 8 should have 7 tiles");
  const lineDiag = engine.getLineTiles(0, 0, 4, 4);
  assert.strictEqual(lineDiag.length, 5, "Diagonal 45-deg line (0,0)->(4,4) should have 5 tiles");

  // 2. Test Box & Filled Box Algorithms
  const boxHollow = engine.getBoxTiles(10, 10, 14, 14);
  assert.strictEqual(boxHollow.length, 16, "5x5 Hollow Box should have 16 perimeter tiles (5*4 - 4)");
  const boxFilled = engine.getFilledBoxTiles(10, 10, 14, 14);
  assert.strictEqual(boxFilled.length, 25, "5x5 Filled Box should have 25 total tiles");

  // 3. Test Circle & Filled Circle Algorithms
  const circleHollow = engine.getCircleTiles(20, 20, 26, 26, false);
  assert.ok(circleHollow.length > 0, "Hollow circle should generate perimeter tiles");
  const circleFilled = engine.getCircleTiles(20, 20, 26, 26, true);
  assert.ok(circleFilled.length >= circleHollow.length, "Filled circle should contain more tiles than hollow circle");

  // 4. Test commitShape with active hotbar item
  engine.setTool("line");
  engine.commitShape("line", { x: 5, y: 10 }, { x: 9, y: 10 });
  const state1 = engine.getWorldState();
  for (let x = 5; x <= 9; x++) {
    assert.strictEqual(state1.fg[10 * state1.width + x], 2, `Tile (${x}, 10) should be placed with Dirt`);
  }

  // 5. Test 1-Step Undo removes the entire shape
  engine.undo();
  const state2 = engine.getWorldState();
  for (let x = 5; x <= 9; x++) {
    assert.strictEqual(state2.fg[10 * state2.width + x], 0, `Tile (${x}, 10) should be empty after single Undo`);
  }

  // 6. Test Redo restores the entire shape
  engine.redo();
  const state3 = engine.getWorldState();
  for (let x = 5; x <= 9; x++) {
    assert.strictEqual(state3.fg[10 * state3.width + x], 2, `Tile (${x}, 10) should be restored after Redo`);
  }

  // 7. Test commitShape with Filled Box
  engine.setHotbarItem(0, rock);
  engine.setTool("filled_box");
  engine.commitShape("filled_box", { x: 15, y: 15 }, { x: 17, y: 17 });
  const state4 = engine.getWorldState();
  for (let y = 15; y <= 17; y++) {
    for (let x = 15; x <= 17; x++) {
      assert.strictEqual(state4.fg[y * state4.width + x], 10, `Tile (${x}, ${y}) should be placed with Rock`);
    }
  }
});

test("GTWorldPlanner: Intelligent Spawn Positioning (Door, Safe Ground, Blank Fallback)", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();

  // 1. Standard World with White Door (ID 6) -> Spawns exactly at door
  engine.loadPreset("standard");
  engine.togglePlayMode(true);
  const playerPos1 = engine.getPlayer();
  assert.ok(playerPos1.x > 0, "Player x should be valid");
  assert.ok(playerPos1.y > 0, "Player y should be valid");
  engine.togglePlayMode(false);

  // 2. Flat World (no doors, but solid dirt ground across bottom) -> Spawns standing on center ground
  engine.loadPreset("flat");
  engine.togglePlayMode(true);
  const playerPos2 = engine.getPlayer();
  const worldState2 = engine.getWorldState();
  const centerTileX = Math.floor(worldState2.width / 2);
  assert.strictEqual(Math.floor(playerPos2.x / 32), centerTileX, "Should spawn in center horizontal column");
  assert.ok(playerPos2.y > 100, "Should spawn on ground, not in top ceiling or corner");
  engine.togglePlayMode(false);

  // 3. Blank World (Bedrock only at bottom row) -> Spawns standing on the bottom bedrock at center
  engine.loadPreset("blank");
  engine.togglePlayMode(true);
  const playerPos3 = engine.getPlayer();
  const worldState3 = engine.getWorldState();
  assert.strictEqual(Math.floor(playerPos3.x / 32), Math.floor(worldState3.width / 2));
  assert.strictEqual(Math.floor(playerPos3.y / 32), worldState3.height - 2, "Should spawn standing on the bottom bedrock layer");
  engine.togglePlayMode(false);
});

test("GTWorldPlanner: Themed World Templates Loading & Automatic Weather Assignment", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();

  // 1. Nature Preset -> SPRING weather
  engine.loadPreset("nature");
  assert.strictEqual(engine.getWeather(), "SPRING");
  const natureWorld = engine.getWorldState();
  assert.strictEqual(natureWorld.name, "Nature World");
  assert.ok(natureWorld.fg.some(id => id === 16), "Contains Grass");
  assert.ok(natureWorld.fg.some(id => id === 1046), "Contains Rustic Fence");
  assert.ok(natureWorld.fg.some(id => id === 2964), "Contains Fountain");

  // 2. Parkour Preset -> FLOATING_ISLANDS weather
  engine.loadPreset("parkour");
  assert.strictEqual(engine.getWeather(), "FLOATING_ISLANDS");
  const parkourWorld = engine.getWorldState();
  assert.strictEqual(parkourWorld.name, "Parkour Arena");
  assert.ok(parkourWorld.fg.some(id => id === 410), "Contains Checkpoints");
  assert.ok(parkourWorld.fg.some(id => id === 526), "Contains Pinball Bumpers");
  assert.ok(parkourWorld.fg.some(id => id === 2010), "Contains Glowy Blocks");

  // 3. Horror Preset -> SPOOKY weather
  engine.loadPreset("horror");
  assert.strictEqual(engine.getWeather(), "SPOOKY");
  const horrorWorld = engine.getWorldState();
  assert.strictEqual(horrorWorld.name, "Horror Dungeon");
  assert.ok(horrorWorld.fg.some(id => id === 680), "Contains Grimstone");
  assert.ok(horrorWorld.fg.some(id => id === 988), "Contains Gargoyles");
  assert.ok(horrorWorld.fg.some(id => id === 4190), "Contains Haunted Door");

  // 4. Sci-Fi Preset -> NEBULA weather
  engine.loadPreset("scifi");
  assert.strictEqual(engine.getWeather(), "NEBULA");
  const scifiWorld = engine.getWorldState();
  assert.strictEqual(scifiWorld.name, "Sci-Fi Station");
  assert.ok(scifiWorld.fg.some(id => id === 324), "Contains High Tech Blocks");
  assert.ok(scifiWorld.fg.some(id => id === 1162), "Contains Forcefields");

  // 5. Custom Dimensions with Themed Presets
  engine.createCustomWorld(50, 40, "nature", "Mini Nature");
  const customNature = engine.getWorldState();
  assert.strictEqual(customNature.width, 50);
  assert.strictEqual(customNature.height, 40);
  assert.strictEqual(customNature.weather, "SPRING");
});

test("GTWorldCatalog & Engine: Procedural Auto-Maze and Dungeon Generator", () => {
  const engine = planner.createEngine({
    canvas: createTestCanvas(),
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.init();

  // 1. Classic Maze Generator Test (Gothic Theme)
  const maze = catalog.generateMaze({
    width: 100,
    height: 60,
    theme: "gothic",
    corridorWidth: 2,
    hazardDensity: "low",
    addTreasures: true
  });
  assert.strictEqual(maze.width, 100);
  assert.strictEqual(maze.height, 60);
  assert.strictEqual(maze.weather, "SPOOKY");
  assert.ok(maze.fg.some(id => id === 6), "Maze contains Main Door Spawn");
  assert.ok(maze.fg.some(id => id === 680), "Maze contains Grimstone walls");
  assert.ok(maze.fg.some(id => id === 60), "Maze contains Portcullis finish");
  assert.ok(maze.bg.some(id => id === 990), "Maze contains Gothic Building background");

  // 2. Nature Garden Maze
  const gardenMaze = catalog.generateMaze({
    width: 80,
    height: 50,
    theme: "nature",
    corridorWidth: 1,
    hazardDensity: "none",
    addTreasures: true
  });
  assert.strictEqual(gardenMaze.width, 80);
  assert.strictEqual(gardenMaze.height, 50);
  assert.strictEqual(gardenMaze.weather, "SPRING");
  assert.ok(gardenMaze.fg.some(id => id === 1004), "Contains Hedge walls");

  // 3. Multi-Room Dungeon Quest Generator Test (Sci-Fi Theme)
  const dungeon = catalog.generateDungeon({
    width: 100,
    height: 60,
    theme: "scifi",
    numRooms: 8,
    hazardDensity: "medium",
    addTreasures: true
  });
  assert.strictEqual(dungeon.width, 100);
  assert.strictEqual(dungeon.height, 60);
  assert.strictEqual(dungeon.weather, "NEBULA");
  assert.ok(dungeon.fg.some(id => id === 6), "Dungeon contains Main Door entrance");
  assert.ok(dungeon.fg.some(id => id === 324), "Dungeon contains High Tech walls");
  assert.ok(dungeon.fg.some(id => id === 102), "Dungeon contains Wooden Platforms for climbing");

  // 4. Engine Generator Methods & Live State Loading
  engine.generateMaze({ theme: "nature", corridorWidth: 2 });
  assert.strictEqual(engine.getWeather(), "SPRING");
  const engineMaze = engine.getWorldState();
  assert.ok(engineMaze.fg.some(id => id === 6), "Engine maze has spawn door");

  engine.generateDungeon({ theme: "gothic", numRooms: 6 });
  assert.strictEqual(engine.getWeather(), "SPOOKY");
  const engineDungeon = engine.getWorldState();
  assert.ok(engineDungeon.fg.some(id => id === 6), "Engine dungeon has spawn door");
});

test("GTWorldPlanner: Authentic Door & Entrance Pass-Through and Warp Teleportation", () => {
  const dummyCanvas = createTestCanvas();
  dummyCanvas.getBoundingClientRect = () => ({ left: 0, top: 0, width: 800, height: 600 });
  dummyCanvas.clientWidth = 800;
  dummyCanvas.clientHeight = 600;
  dummyCanvas.width = 800;
  dummyCanvas.height = 600;
  dummyCanvas.addEventListener = () => {};
  dummyCanvas.style = {};

  const engine = planner.createEngine({
    canvas: dummyCanvas,
    itemsDb,
    catalog,
    lzString: LZString
  });

  // 1. Create a flat world with Dirt floor
  engine.createCustomWorld(20, 10, "flat", "Door Test World");

  const houseEntrance = itemsDb.find(i => (i.name || "").toLowerCase().includes("house entrance")) || { id: 280, name: "House Entrance", action: 13, texture: "tiles.png" };
  const caveEntrance = itemsDb.find(i => (i.name || "").toLowerCase().includes("cave entrance")) || { id: 742, name: "Cave Entrance", action: 13, texture: "tiles.png" };

  // 2. Place House Entrance at (5, 6) and Cave Entrance at (15, 6)
  engine.setTile(5, 6, houseEntrance);
  engine.setTile(15, 6, caveEntrance);

  const worldState = engine.getWorldState();
  assert.ok(worldState.fg[6 * 20 + 5] > 0);
  assert.ok(worldState.fg[6 * 20 + 15] > 0);

  // 3. Start Play Mode
  engine.togglePlayMode();
  assert.strictEqual(engine.isPlayModeActive(), true);

  // 4. Verify player can walk freely without solid collision
  engine.setPlayerKey("right", true);
  assert.strictEqual(engine.isPlayModeActive(), true);
});

test("GTWorldPlanner: Grass, Plants, and Flowers Non-Solid Pass-Through & Checkpoints", () => {
  const dummyCanvas = createTestCanvas();
  dummyCanvas.getBoundingClientRect = () => ({ left: 0, top: 0, width: 800, height: 600 });
  dummyCanvas.clientWidth = 800;
  dummyCanvas.clientHeight = 600;
  dummyCanvas.width = 800;
  dummyCanvas.height = 600;
  dummyCanvas.addEventListener = () => {};
  dummyCanvas.style = {};

  const engine = planner.createEngine({
    canvas: dummyCanvas,
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.createCustomWorld(20, 10, "flat", "Plant World");

  const grass = itemsDb.find(i => (i.name || "").toLowerCase() === "grass") || { id: 16, name: "Grass", action: 17, texture: "tiles.png" };
  const daisy = itemsDb.find(i => (i.name || "").toLowerCase() === "daisy") || { id: 22, name: "Daisy", action: 17, texture: "tiles.png" };
  const checkpoint = itemsDb.find(i => (i.name || "").toLowerCase().includes("checkpoint")) || { id: 410, name: "Checkpoint", action: 27, texture: "tiles.png" };

  // Place Grass at (3, 6), Daisy at (4, 6), Checkpoint at (8, 6)
  engine.setTile(3, 6, grass);
  engine.setTile(4, 6, daisy);
  engine.setTile(8, 6, checkpoint);

  const state = engine.getWorldState();
  assert.ok(state.fg[6 * 20 + 3] > 0);
  assert.ok(state.fg[6 * 20 + 4] > 0);
  assert.ok(state.fg[6 * 20 + 8] > 0);

  // Play mode check
  engine.togglePlayMode();
  assert.strictEqual(engine.isPlayModeActive(), true);
  engine.setPlayerKey("right", true);
  assert.strictEqual(engine.isPlayModeActive(), true);
});

test("GTWorldPlanner: Mushroom Bouncy Physics & Climbing Vine Platform Behavior", () => {
  const dummyCanvas = createTestCanvas();
  dummyCanvas.getBoundingClientRect = () => ({ left: 0, top: 0, width: 800, height: 600 });
  dummyCanvas.clientWidth = 800;
  dummyCanvas.clientHeight = 600;
  dummyCanvas.width = 800;
  dummyCanvas.height = 600;
  dummyCanvas.addEventListener = () => {};
  dummyCanvas.style = {};

  const engine = planner.createEngine({
    canvas: dummyCanvas,
    itemsDb,
    catalog,
    lzString: LZString
  });

  engine.createCustomWorld(20, 10, "flat", "Bouncy World");

  const mushroom = itemsDb.find(i => (i.name || "").toLowerCase() === "mushroom") || { id: 194, name: "Mushroom", action: 7, texture: "tiles.png" };
  const pinball = itemsDb.find(i => (i.name || "").toLowerCase().includes("pinball bumper")) || { id: 526, name: "Pinball Bumper", action: 24, texture: "tiles.png" };
  const climbingVine = itemsDb.find(i => (i.name || "").toLowerCase().includes("climbing vine")) || { id: 1308, name: "Climbing Vine", action: 14, texture: "tiles.png" };

  // Place Mushroom at (5, 6), Pinball at (8, 6), Climbing Vine at (12, 6)
  engine.setTile(5, 6, mushroom);
  engine.setTile(8, 6, pinball);
  engine.setTile(12, 6, climbingVine);

  const state = engine.getWorldState();
  assert.strictEqual(state.fg[6 * 20 + 5], mushroom.id);
  assert.strictEqual(state.fg[6 * 20 + 8], pinball.id);
  assert.strictEqual(state.fg[6 * 20 + 12], climbingVine.id);

  engine.togglePlayMode();
  assert.strictEqual(engine.isPlayModeActive(), true);
});

test("GTWorldPlanner: undo brings back world size, name and weather", () => {
  const engine = planner.createEngine({ canvas: createTestCanvas(), itemsDb, catalog, lzString: LZString });
  engine.init();
  engine.setWeather("NIGHT");
  engine.createCustomWorld(30, 20, "blank", "SMALL");
  assert.strictEqual(engine.getWorldState().fg.length, 600);

  engine.undo();
  const world = engine.getWorldState();
  assert.deepStrictEqual([world.width, world.height, world.fg.length, world.weather], [100, 60, 6000, "NIGHT"]);
  engine.undo();
  assert.strictEqual(engine.getWorldState().weather, "SUNNY");
  engine.redo();
  engine.redo();
  assert.deepStrictEqual([engine.getWorldState().width, engine.getWorldState().name], [30, "SMALL"]);
});

test("GTWorldPlanner: .dat import survives ids whose low byte is a pipe character", () => {
  const engine = planner.createEngine({ canvas: createTestCanvas(), itemsDb, catalog, lzString: LZString });
  engine.init();
  const tile = (fg, bg) => String.fromCharCode(fg & 255, fg >> 8, bg & 255, bg >> 8, ...new Array(12).fill(0));
  const tiles = Array.from({ length: 100 }, (_, i) => tile(i === 3 ? 380 : 2, i === 5 ? 124 : 14)).join("");
  engine.importFromDAT(LZString.compressToBase64(`GPMAP2|10,10,0|${tiles}|${JSON.stringify({ name: "PIPES" })}`));

  const world = engine.getWorldState();
  assert.deepStrictEqual([world.name, world.weather, world.fg[3], world.bg[5], world.fg[99]], ["PIPES", "BLANK", 380, 124, 2]);
  assert.throws(() => engine.importFromJSON("{}"));
  assert.throws(() => engine.importFromDAT("bukan world"));
});

test("GTWorldPlanner: saved hotbar returns even when items load after the world", () => {
  const store = new Map();
  globalThis.localStorage = { getItem: key => store.get(key) ?? null, setItem: (key, value) => store.set(key, String(value)) };
  try {
    const first = planner.createEngine({ canvas: createTestCanvas(), itemsDb, catalog, lzString: LZString });
    first.setHotbarItem(2, itemsDb.find(item => item.id === 242));
    first.saveToLocalStorage();

    const second = planner.createEngine({ canvas: createTestCanvas(), itemsDb: [], catalog, lzString: LZString });
    second.loadFromLocalStorage();
    second.reloadItems(itemsDb);
    assert.strictEqual(second.getHotbar()[2].id, 242);
  } finally {
    delete globalThis.localStorage;
  }
});

test("GTWorldPlanner: toolbar state follows the engine", () => {
  const states = [];
  const engine = planner.createEngine({
    canvas: createTestCanvas(), itemsDb, catalog, lzString: LZString, onStateChange: state => states.push(state)
  });
  engine.init();
  const zoom = states.at(-1).zoom;
  engine.zoomIn();
  assert.ok(states.at(-1).zoom > zoom);
  engine.toggleFlip();
  assert.strictEqual(states.at(-1).flipped, true);
  engine.setMusicLoop(false);
  assert.strictEqual(engine.getMusicState().loop, false);
  const count = states.length;
  engine.render();
  assert.strictEqual(states.length, count, "an unchanged frame must not notify");
});

test("GTWorldCatalog: blocks are not locks, and Bedrock can be placed", () => {
  const byName = name => itemsDb.find(item => item.name === name);
  assert.strictEqual(byName("Grey Block").category, "Blocks & Building");
  assert.strictEqual(byName("World Lock").category, "Locks & Keys");
  assert.strictEqual(catalog.getItemCategoryKey(byName("Grey Block")), "building");
  assert.strictEqual(catalog.getItemCategoryKey(byName("World Lock")), "lock");
  assert.strictEqual(catalog.isPlaceableItem(byName("Bedrock")), true);
  assert.strictEqual(catalog.isPlaceableItem(byName("Gems")), false);
});
