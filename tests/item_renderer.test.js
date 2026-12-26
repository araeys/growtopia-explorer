const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");

const renderer = require("../public/item_renderer.js");
const catalog = require("../public/wearable_catalog.js");

const PUBLIC = path.join(__dirname, "..", "public");
const readJson = name =>
  JSON.parse(fs.readFileSync(path.join(PUBLIC, name), "utf8"));
const book = readJson("wearable_recipes.json");
const wearables = new Map(
  readJson("wearables_manifest.json").items.map(item => [String(item.id), item])
);

function pngSize(file) {
  const header = Buffer.alloc(24);
  const handle = fs.openSync(file, "r");
  fs.readSync(handle, header, 0, 24, 0);
  fs.closeSync(handle);
  return [header.readUInt32BE(16), header.readUInt32BE(20)];
}

const place = (matrix, x, y) => [
  Math.round((matrix[0] * x + matrix[2] * y + matrix[4]) * 1000) / 1000,
  Math.round((matrix[1] * x + matrix[3] * y + matrix[5]) * 1000) / 1000
];

const sprite = extra => ({
  at: "main",
  path: [[1, 0, 0, 1, 16, 32]],
  sheet: "sheet",
  size: [32, 32],
  frames: [[0, 0]],
  anchor: [0.5, 1],
  ...extra
});

test("every recipe belongs to a wearable and stays inside its sheets", () => {
  const sizes = new Map();
  for (const [id, name] of Object.entries(book.items)) {
    assert.ok(wearables.has(id), `#${id} is not a wearable`);
    assert.ok(book.recipes[name], `#${id} has no recipe ${name}`);
  }
  for (const [name, recipe] of Object.entries(book.recipes)) {
    assert.ok(recipe.layers.length, name);
    assert.ok(recipe.frames === 1 || recipe.interval >= 50, name);
    for (const layer of [...recipe.layers, ...(recipe.punch?.layers || [])]) {
      if (layer.line) continue;
      if (!sizes.has(layer.sheet)) {
        sizes.set(
          layer.sheet,
          pngSize(path.join(PUBLIC, "tilesheets", `${layer.sheet}.png`))
        );
      }
      const [width, height] = sizes.get(layer.sheet);
      for (const [x, y] of layer.frames) {
        assert.ok(
          x >= 0 && y >= 0 &&
            x + layer.size[0] <= width && y + layer.size[1] <= height,
          `${name} reads outside ${layer.sheet}`
        );
      }
    }
  }
});

test("puts the anchor of a sprite on its hook", () => {
  const matrix = renderer.getLayerMatrix(sprite(), 0);
  assert.deepEqual(place(matrix, 0, 0), [0, 0]);
  assert.deepEqual(place(matrix, 16, 32), [16, 32]);

  const scaled = renderer.getLayerMatrix(
    sprite({ scale: [2, 2], offset: [1, -3] }),
    0
  );
  assert.deepEqual(place(scaled, 16, 32), [17, 29]);
  assert.deepEqual(place(scaled, 0, 0), [-15, -35]);
});

test("turns what the arm holds around the shoulder", () => {
  const held = sprite({ arm: "front", path: [[1, 0, 0, 1, 9, 18]], anchor: [0, 0] });
  assert.deepEqual(place(renderer.getLayerMatrix(held, 0, 90), 10, 0), [9, 28]);
  // A sprite with a fixed angle ignores the arm
  assert.deepEqual(
    place(renderer.getLayerMatrix({ ...held, fixed: 0 }, 0, 90), 10, 0),
    [19, 18]
  );
});

test("moves along the curves of a recipe and starts over", () => {
  const layer = sprite({
    path: [
      [1, 0, 0, 1, 0, 0],
      { period: 1000, move: [[0, 0, 0], [0.5, 0, 10], [1, 0, 0]] }
    ],
    anchor: [0, 0]
  });
  const y = time => place(renderer.getLayerMatrix(layer, time), 0, 0)[1];
  assert.deepEqual([0, 250, 500, 1000, 1250].map(y), [0, 5, 10, 0, 5]);
});

test("shows each frame for its own time", () => {
  const layer = sprite({
    frames: [[0, 0], [32, 0], [64, 0]],
    durations: [100, 300, 100]
  });
  assert.deepEqual(
    [0, 99, 100, 399, 400, 500].map(time => renderer.getCell(layer, time)[0]),
    [0, 0, 32, 32, 64, 0]
  );
});

test("follows the playback controls", () => {
  const recipe = { interval: 100, frames: 8 };
  const time = playback => renderer.getTime(recipe, playback, 1500);
  assert.equal(time({ mode: "paused", frame: 3, intervalMs: 100 }), 300);
  assert.equal(
    time({ mode: "playing", frame: 1, intervalMs: 100, startedAtMs: 1000 }),
    600
  );
  // Twice as many milliseconds per frame is half the speed
  assert.equal(
    time({ mode: "playing", frame: 1, intervalMs: 200, startedAtMs: 1000 }),
    350
  );
});

test("makes the canvas bigger for items that reach past the frame", () => {
  renderer.setRecipes({
    items: { 1: "small", 2: "wide" },
    recipes: {
      small: { box: [-30, 0, 60, 32], layers: [] },
      wide: { box: [-45, 0, 70, 32], layers: [] }
    }
  });
  assert.equal(renderer.getFrameMargin([null, { id: 1 }]), 0);
  assert.equal(renderer.getFrameMargin([{ id: 1 }, { id: 2 }]), 16);
  renderer.setRecipes(book);
  assert.equal(renderer.getRecipe({ id: 2 }), null);
});

test("gives a recipe one layer for every place it draws in", () => {
  const recipe = (...places) => ({ layers: places.map(at => ({ at })) });
  const recipes = {
    1: recipe("behind", "back", "main"),
    2: { ...recipe("main", "front"), mount: true, hidePants: true },
    3: recipe("backarm", "main", "frontarm")
  };
  const equipped = {
    Back: { id: 1, slot: "Back", tx: 0, ty: 0 },
    Pants: { id: 9, slot: "Pants", tx: 0, ty: 0 },
    Feet: { id: 2, slot: "Feet", tx: 0, ty: 0, render_profile: "mount_32x64" },
    Shirt: { id: 8, slot: "Shirt", tx: 0, ty: 0 },
    Chest: { id: 7, slot: "Chest", tx: 0, ty: 0 },
    Hand: { id: 3, slot: "Hand", tx: 0, ty: 0 }
  };
  assert.deepEqual(
    catalog.getRenderLayers(equipped, item => recipes[item.id])
      .filter(layer => equipped[layer.key])
      .map(layer => [layer.key, layer.phase, layer.part].join(" ").trim()),
    [
      "Back behind-base behind",
      "Back behind-base back",
      "Shirt wearable",
      "Chest wearable",
      "Back wearable main",
      "Feet wearable main",
      "Hand hand main",
      "Feet front front",
      "Hand behind-body backarm",
      "Hand front-arm frontarm"
    ]
  );
});

test("adds effects to every Ancestral as its level goes up", () => {
  renderer.setRecipes(book);
  const ancestrals = [...wearables.values()].filter(item =>
    /^Ancestral (Tesseract|Totem|Lens|Seed|Orb) of /.test(item.name)
  );
  assert.equal(ancestrals.length, 30);
  ancestrals.forEach(item => {
    const level = Number(/level (\d)/i.exec(item.name)?.[1] || 1);
    const { layers, frames } = renderer.getRecipe(item);
    const flames = layers.filter(layer => layer.soft);
    const circling = layers.filter(layer => layer.tracks.scale);
    const small = layers.length - flames.length - circling.length;
    assert.ok(frames > 1 && flames.length > 0, item.name);
    assert.equal(small > 0, level >= 3, item.name);
    assert.equal(circling.length, level >= 5 ? 2 : 0, item.name);
    // It passes in front of the head, then behind it, never both at once
    circling.forEach(layer => {
      assert.equal(renderer.getAlpha(layer, 500), layer.at === "front" ? 1 : 0);
      assert.equal(renderer.getAlpha(layer, 1500), layer.at === "front" ? 0 : 1);
    });
  });
});

test("keeps the moving Ancestral parts free of jumps when they loop", () => {
  Object.entries(book.recipes)
    .filter(([name]) => name.startsWith("Ancestral"))
    .forEach(([name, recipe]) => recipe.layers.forEach(layer => {
      const before = renderer.getLayerMatrix(layer, 1999.99);
      const after = renderer.getLayerMatrix(layer, 0);
      if (!renderer.getAlpha(layer, 0)) return;
      before.forEach((value, index) =>
        assert.ok(Math.abs(value - after[index]) < 0.05, name)
      );
    }));
});

test("shows the punch of an item only in the punch pose", () => {
  const harp = { id: 14236, slot: "Hand" };
  const standing = renderer.getRecipe(harp);
  assert.equal(standing.frames, 1);

  renderer.setPose("punch");
  const punching = renderer.getRecipe(harp);
  assert.ok(punching.frames > 1);
  assert.ok(punching.layers.length > standing.layers.length);
  assert.equal(renderer.getRecipe(harp), punching);
  assert.equal(renderer.getRecipe(harp, "stand"), standing);

  renderer.setPose("stand");
  assert.equal(renderer.getRecipe(harp), standing);
});

test("knows which items punch without the flying fist", () => {
  const byName = name => {
    const id = Object.keys(book.items).find(key => book.items[key] === name);
    return wearables.get(id);
  };
  assert.equal(renderer.hasOwnPunch(null), false);
  assert.equal(renderer.hasOwnPunch({ id: 98, slot: "Hand" }), false); // Pickaxe
  assert.equal(renderer.hasOwnPunch(byName("MajesticWings")), false);
  assert.equal(renderer.hasOwnPunch(byName("AncestralOrb5")), false);
  assert.equal(renderer.hasOwnPunch(byName("HarpOfLove")), true);
  assert.equal(renderer.hasOwnPunch(byName("GoldenSparklingMallet")), true);
});
