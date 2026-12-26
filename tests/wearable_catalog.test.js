const test = require("node:test");
const assert = require("node:assert/strict");

let catalog = {};
try {
  catalog = require("../public/wearable_catalog.js");
} catch {
  catalog = {};
}

test("defines every planner slot once", () => {
  assert.ok(Array.isArray(catalog.SLOT_CONFIG));
  assert.deepEqual(
    catalog.SLOT_CONFIG.map((slot) => slot.key),
    [
      "Back",
      "Artifact",
      "Pants",
      "Feet",
      "Shirt",
      "Chest",
      "Face",
      "Hair",
      "Hat",
      "Hand"
    ]
  );
  assert.equal(
    new Set(catalog.SLOT_CONFIG.map((slot) => slot.key)).size,
    10
  );
});

test("groups only matching manifest records", () => {
  assert.equal(typeof catalog.groupWearablesBySlot, "function");
  const grouped = catalog.groupWearablesBySlot([
    { id: 1, slot: "Hat" },
    { id: 2, slot: "Hair" },
    { id: 3, slot: "Unknown" }
  ]);

  assert.deepEqual(grouped.Hat.map((item) => item.id), [1]);
  assert.deepEqual(grouped.Hair.map((item) => item.id), [2]);
  assert.equal(Object.hasOwn(grouped, "Unknown"), false);
});

test("declares and resolves the standard crop profile", () => {
  assert.deepEqual(catalog.RENDER_PROFILES.standard_32, {
    sourceWidth: 32,
    sourceHeight: 32
  });
  assert.equal(
    catalog.getRenderProfile("unknown"),
    catalog.RENDER_PROFILES.standard_32
  );
});

test("uses the same configuration for render layers", () => {
  assert.equal(typeof catalog.getRenderLayers, "function");
  const layers = catalog.getRenderLayers();

  assert.deepEqual(
    layers.map((slot) => slot.key),
    catalog.SLOT_CONFIG.map((slot) => slot.key)
  );
  assert.equal(layers[0].phase, "behind-base");
  assert.equal(layers.at(-1).phase, "hand");
});

test("declares systemic head anchors above expression", () => {
  const hair = catalog.SLOT_CONFIG.find((slot) => slot.key === "Hair");
  const hat = catalog.SLOT_CONFIG.find((slot) => slot.key === "Hat");
  const face = catalog.SLOT_CONFIG.find((slot) => slot.key === "Face");

  assert.deepEqual(hair.defaultOffset, { x: 0, y: -16 });
  assert.deepEqual(hat.defaultOffset, { x: 0, y: -16 });
  assert.equal(hair.phase, "wearable");
  assert.equal(hat.phase, "wearable");
  assert.deepEqual(face.defaultOffset, { x: 0, y: 0 });
  assert.equal(face.phase, "wearable");
});

const partsOf = (item, frame) =>
  catalog.getWearableParts(item, frame).map((part) => ({ ...part }));

test("anchors hand items on the hand, not on the face", () => {
  const hand = catalog.SLOT_CONFIG.find((slot) => slot.key === "Hand");
  assert.deepEqual(hand.defaultOffset, { x: -7, y: 18 });
});

test("places each item by the effect kind from items.dat", () => {
  const at = (slot, kind, extra) => ({
    ...catalog.getPlacement({ slot, kind, ...extra })
  });
  assert.deepEqual(at("Hair", 0), { x: 0, y: -16 });
  assert.deepEqual(at("Hair", 47), { x: 0, y: -6 });
  assert.deepEqual(at("Hair", 12), { x: 0, y: 0 });
  assert.deepEqual(at("Hair", 17), { x: 0, y: 0 });
  assert.deepEqual(at("Hair", 19), { x: 0, y: -22 });
  assert.deepEqual(at("Face", 0), { x: 0, y: 0 });
  for (const kind of [16, 23, 24]) {
    assert.deepEqual(at("Face", kind), { x: 0, y: -16 });
  }
  assert.deepEqual(at("Hat", 47), { x: 0, y: -16 });
  assert.deepEqual(at("Shirt", undefined), { x: 0, y: 0 });
  assert.deepEqual(
    at("Hand", 0, { render_profile: "long_64x32" }),
    { x: -23, y: 10 }
  );
  assert.deepEqual(
    at("Face", 0, { offset: { x: 0, y: -16 } }),
    { x: 0, y: -16 }
  );
});

test("draws a plain item as one 32px part", () => {
  assert.deepEqual(partsOf({ slot: "Shirt", tx: 3, ty: 2 }), [
    { sx: 96, sy: 64, sw: 32, sh: 32, dx: 0, dy: 0, back: false, tint: null }
  ]);
});

test("draws shoes as a left and a right foot from a 32x64 cell", () => {
  const shoe = { slot: "Feet", tx: 6, ty: 3, render_profile: "feet_32x64" };
  assert.deepEqual(
    partsOf(shoe).map(({ sx, sy, sw, sh, dx, dy }) => [sx, sy, sw, sh, dx, dy]),
    [[192, 192, 32, 32, 0, 0], [192, 224, 32, 32, 0, 0]]
  );
});

test("reads long hand items as 64px wide cells", () => {
  const spear = { slot: "Hand", tx: 1, ty: 4, render_profile: "long_64x32" };
  const [part] = partsOf(spear);
  assert.deepEqual(
    [part.sx, part.sy, part.sw, part.sh, part.dx, part.dy],
    [64, 128, 64, 32, -23, 10]
  );
});

test("steps animation frames by the size of the item's own cell", () => {
  const frame = { dx: 1, dy: 1 };
  const first = (render_profile, slot) =>
    partsOf({ slot, tx: 2, ty: 1, render_profile }, frame)[0];
  assert.deepEqual(
    [first("standard_32", "Hat").sx, first("standard_32", "Hat").sy],
    [96, 64]
  );
  assert.deepEqual(
    [first("feet_32x64", "Feet").sx, first("feet_32x64", "Feet").sy],
    [96, 128]
  );
  assert.deepEqual(
    [first("long_64x32", "Hand").sx, first("long_64x32", "Hand").sy],
    [192, 64]
  );
});

test("gives both-arm items a second copy behind the body", () => {
  const parts = partsOf({ slot: "Hand", kind: 11, tx: 0, ty: 5 });
  assert.deepEqual(
    parts.map(({ sx, sy, dx, dy, back }) => [sx, sy, dx, dy, back]),
    [[0, 160, 8, 18, true], [0, 160, -7, 18, false]]
  );
  const chest = partsOf({ slot: "Chest", kind: 11, tx: 0, ty: 5 });
  assert.equal(chest.length, 1);
});

test("takes the off-hand part of sword-and-shield items from its own cell", () => {
  const shield = { slot: "Hand", kind: 30, tx: 0, ty: 5 };
  assert.deepEqual(
    partsOf(shield).map(({ sx, dx, dy, back }) => [sx, dx, dy, back]),
    [[32, 7, 12, true], [0, -7, 18, false]]
  );
  // The off-hand part stays put while the main hand animates.
  assert.deepEqual(
    partsOf({ ...shield, second_cell: 2 }, { dx: 1, dy: 0 })
      .map(({ sx }) => sx),
    [64, 32]
  );
});

test("colours the grey base cell and the trim cell of dyed items", () => {
  const cape = { slot: "Back", tx: 4, ty: 0, tints: ["#e41d1d", "#efd711"] };
  assert.deepEqual(
    partsOf(cape).map(({ sx, tint }) => [sx, tint]),
    [[128, "#e41d1d"], [160, "#efd711"]]
  );
  const tie = { slot: "Chest", tx: 4, ty: 0, tints: ["#c80000"] };
  assert.deepEqual(partsOf(tie).map(({ tint }) => tint), ["#c80000"]);
  const boots = {
    slot: "Feet", tx: 6, ty: 3, render_profile: "feet_32x64",
    tints: ["#e41d1d", "#efd711"]
  };
  assert.equal(partsOf(boots).length, 4);
});

test("splits a mount into a tail behind the rider and a head in front", () => {
  const shark = {
    slot: "Feet", tx: 2, ty: 1, render_profile: "mount_32x64",
    offset: { x: 0, y: 7 }
  };
  assert.deepEqual(
    partsOf(shark).map(({ sx, sy, sh, dx, dy, back }) => [sx, sy, sh, dx, dy, back]),
    [[64, 64, 32, -16, 7, true], [64, 96, 32, 16, 7, false]]
  );
});

test("orders the equipped layers the way the game stacks them", () => {
  const order = (equipped) =>
    catalog.getRenderLayers(equipped)
      .filter((slot) => equipped[slot.key])
      .map((slot) => [slot.key, slot.phase, slot.part].join(" ").trim());

  assert.deepEqual(
    order({
      Shirt: { slot: "Shirt", tx: 0, ty: 0 },
      Pants: { slot: "Pants", tx: 0, ty: 0 },
      Feet: { slot: "Feet", tx: 0, ty: 0, render_profile: "feet_32x64" }
    }),
    ["Pants wearable", "Feet wearable", "Shirt wearable"]
  );
  assert.deepEqual(
    order({
      Back: { slot: "Back", tx: 0, ty: 0 },
      Shirt: { slot: "Shirt", tx: 0, ty: 0 },
      Chest: { slot: "Chest", tx: 0, ty: 0 },
      Feet: { slot: "Feet", tx: 0, ty: 0, render_profile: "mount_32x64" },
      Hand: { slot: "Hand", kind: 11, tx: 0, ty: 0 }
    }),
    [
      "Back behind-base",
      "Feet behind-base back",
      "Hand behind-base back",
      "Shirt wearable",
      "Feet wearable front",
      "Chest wearable",
      "Hand hand front"
    ]
  );
});

test("reports the real anchor of an equipped item", () => {
  const face = { slot: "Face", kind: 23, tx: 0, ty: 0 };
  const layer = catalog.getRenderLayers({ Face: face })
    .find((slot) => slot.key === "Face");
  assert.deepEqual(layer.defaultOffset, { x: 0, y: -16 });
});

test("fits every item type into a square icon without squashing it", () => {
  const icon = (item) =>
    catalog
      .getIconParts(item, 64)
      .map(({ sx, sy, sw, sh, x, y, w, h }) => [sx, sy, sw, sh, x, y, w, h]);

  assert.deepEqual(icon({ slot: "Hat", tx: 1, ty: 2 }), [
    [32, 64, 32, 32, 0, 0, 64, 64],
  ]);
  assert.deepEqual(
    icon({ slot: "Hand", render_profile: "long_64x32", tx: 1, ty: 0 }),
    [[64, 0, 64, 32, 0, 16, 64, 32]]
  );
  assert.deepEqual(
    icon({ slot: "Feet", render_profile: "feet_32x64", tx: 0, ty: 1 }),
    [
      [0, 64, 32, 32, 0, 0, 64, 64],
      [0, 96, 32, 32, 0, 0, 64, 64],
    ]
  );
  assert.deepEqual(
    icon({ slot: "Feet", render_profile: "mount_32x64", tx: 0, ty: 0 }),
    [
      [0, 0, 32, 32, 0, 16, 32, 32],
      [0, 32, 32, 32, 32, 16, 32, 32],
    ]
  );
});

test("an icon shows the item itself, not its copy on the other arm", () => {
  const parts = catalog.getIconParts(
    { slot: "Hand", kind: 11, tx: 0, ty: 0 },
    64
  );
  assert.equal(parts.length, 1);
  assert.equal(parts[0].w, 64);
});
