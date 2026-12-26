const test = require("node:test");
const assert = require("node:assert/strict");
const Exporter = require("../public/avatar_layer_exporter.js");

test("declares all independent canonical body parts", () => {
  assert.deepEqual(Exporter.BASE_PART_KEYS, [
    "tangan-kanan",
    "kaki-kiri",
    "kaki-kanan",
    "body",
    "head-utuh",
    "head-bolong",
    "bola-mata",
    "pupil",
    "mulut",
    "tutup-mata",
    "expression",
    "tangan-kiri"
  ]);
});

test("omits empty wearables and serializes stable metadata", () => {
  const plan = Exporter.buildExportPlan({
    canvas: { width: 192, height: 192 },
    playerOrigin: { x: 8, y: 16 },
    scale: 4,
    skinTone: "White",
    expressionId: 0,
    manifestVersion: 26,
    slotConfig: [
      {
        key: "Hat",
        phase: "pre-expression",
        defaultOffset: { x: 0, y: -18 },
      },
    ],
    equipped: { Hat: null },
    getUserOffset: () => ({ x: 0, y: 0 }),
  });

  assert.equal(
    plan.layers.some(layer => layer.kind === "wearable"),
    false
  );
  const first = Exporter.buildLayersMetadata(plan);
  const second = Exporter.buildLayersMetadata(plan);
  assert.equal(first, second);
  assert.equal(first.endsWith("\n"), true);
  const parsed = JSON.parse(first);
  assert.equal(parsed.schemaVersion, 1);
  assert.equal(parsed.canvas.width, 192);
  assert.equal(parsed.layers.length, 10);
});

test("builds positioned wearable records in renderer order", () => {
  const plan = Exporter.buildExportPlan({
    canvas: { width: 192, height: 192 },
    playerOrigin: { x: 8, y: 16 },
    scale: 4,
    skinTone: "Tone 4",
    expressionId: 2,
    manifestVersion: 26,
    slotConfig: [
      {
        key: "Back",
        phase: "behind-base",
        defaultOffset: { x: 0, y: 0 },
      },
      {
        key: "Hair",
        phase: "wearable",
        defaultOffset: { x: 0, y: -9 },
      },
      {
        key: "Hand",
        phase: "wearable",
        defaultOffset: { x: 0, y: 0 },
      },
    ],
    equipped: {
      Back: {
        id: 16012,
        name: "Turbine Wings",
        slot: "Back",
      },
      Hair: {
        id: 16020,
        name: "The Prince's Hair and Headband",
        slot: "Hair",
      },
      Hand: null,
    },
    getUserOffset: slot =>
      slot === "Hair" ? { x: 3, y: -2 } : { x: 0, y: 0 },
  });

  const hair = plan.layers.find(layer => layer.itemId === 16020);
  assert.deepEqual(hair.userOffset, { x: 3, y: -2 });
  assert.deepEqual(hair.systemicAnchor, { x: 0, y: -9 });
  assert.deepEqual(hair.finalLogicalOrigin, { x: 11, y: 5 });
  assert.match(
    hair.filename,
    /^wearables\/\d{3}-hair-16020-the-princes-hair-and-headband\.png$/
  );

  const keys = plan.layers.map(layer => layer.key || layer.slot);
  assert.equal(keys[0], "Back");
  assert.ok(keys.indexOf("head-utuh") < keys.indexOf("Hair"));
  assert.ok(keys.indexOf("expression") < keys.indexOf("Hair"));
  assert.equal(keys.at(-1), "tangan-kiri");
  assert.equal(
    new Set(plan.layers.map(layer => layer.zIndex)).size,
    plan.layers.length
  );
});


test("puts the eyelids behind the head with eye holes", () => {
  const plan = Exporter.buildExportPlan({
    canvas: { width: 384, height: 384 },
    playerOrigin: { x: 32, y: 32 },
    scale: 4,
    expressionId: 0,
    slotConfig: [],
    equipped: {}
  });
  const keys = plan.layers.map(layer => layer.key);
  const face = ["bola-mata", "pupil", "tutup-mata", "head-bolong", "mulut"];
  assert.deepEqual(keys.filter(key => face.includes(key)), face);
});

test("creates safe deterministic wearable slugs", () => {
  assert.equal(
    Exporter.safeSlug("  The Prince's Håir + Headband!  "),
    "the-princes-hair-headband"
  );
  assert.equal(Exporter.safeSlug("!!!"), "item");
});

test("computes standard CRC32", () => {
  assert.equal(
    Exporter.crc32(new TextEncoder().encode("123456789")),
    0xcbf43926
  );
});

test("writes byte-stable stored zip entries", () => {
  const entries = [
    {
      name: "layers.json",
      bytes: new TextEncoder().encode("{}"),
    },
    {
      name: "base/body-torso.png",
      bytes: Uint8Array.from([1, 2, 3]),
    },
  ];
  const first = Exporter.createStoredZip(entries);
  const second = Exporter.createStoredZip(entries);
  assert.deepEqual(first, second);
  assert.deepEqual(
    Array.from(first.slice(0, 4)),
    [0x50, 0x4b, 0x03, 0x04]
  );
  assert.deepEqual(
    Exporter.listStoredZipNames(first),
    ["base/body-torso.png", "layers.json"]
  );
  assert.throws(
    () =>
      Exporter.createStoredZip([
        { name: "../bad.png", bytes: new Uint8Array() },
      ]),
    /relative ZIP path/
  );
  assert.throws(
    () =>
      Exporter.createStoredZip([
        { name: "same", bytes: new Uint8Array() },
        { name: "same", bytes: new Uint8Array() },
      ]),
    /Duplicate ZIP path/
  );
});

test("reports the first mismatching rgba byte with layer context", () => {
  assert.doesNotThrow(() =>
    Exporter.assertEqualRgba(
      Uint8ClampedArray.from([1, 2, 3, 4]),
      Uint8ClampedArray.from([1, 2, 3, 4]),
      "preview"
    )
  );
  assert.throws(
    () =>
      Exporter.assertEqualRgba(
        Uint8ClampedArray.from([1, 9, 3, 4]),
        Uint8ClampedArray.from([1, 2, 3, 4]),
        "composite-preview"
      ),
    /composite-preview.*byte 1/
  );
});

test("exports the part behind the body as its own layer", () => {
  const mount = { id: 4960, name: "Megalodon", slot: "Feet" };
  const slot = { key: "Feet", defaultOffset: { x: 0, y: 7 } };
  const plan = Exporter.buildExportPlan({
    canvas: { width: 384, height: 384 },
    playerOrigin: { x: 32, y: 32 },
    scale: 4,
    slotConfig: [
      { ...slot, phase: "behind-base", part: "back" },
      { ...slot, phase: "wearable", part: "front" },
    ],
    equipped: { Feet: mount },
  });

  const layers = plan.layers.filter(layer => layer.kind === "wearable");
  assert.deepEqual(layers.map(layer => layer.part), ["back", "front"]);
  assert.match(layers[0].filename, /-feet-4960-megalodon-back\.png$/);
  assert.match(layers[1].filename, /-feet-4960-megalodon-front\.png$/);
  assert.deepEqual(
    JSON.parse(Exporter.buildLayersMetadata(plan))
      .layers.filter(layer => layer.kind === "wearable")
      .map(layer => layer.part),
    ["back", "front"]
  );
});

test("puts hand items over the front arm unless the item says otherwise", () => {
  const order = (options) =>
    Exporter.buildExportPlan({
      canvas: { width: 384, height: 384 },
      playerOrigin: { x: 32, y: 32 },
      scale: 4,
      expressionId: 1,
      slotConfig: [
        { key: "Hand", phase: "behind-body", part: "backarm" },
        { key: "Hand", phase: "hand", part: "main" },
        { key: "Hand", phase: "front-arm", part: "frontarm" },
      ],
      equipped: { Hand: { id: 1, name: "Sword", slot: "Hand" } },
      ...options,
    }).layers.map((layer) => layer.part || layer.key);

  assert.deepEqual(order(), [
    "tangan-kanan", "backarm", "kaki-kiri", "kaki-kanan", "body",
    "head-utuh", "expression", "tangan-kiri", "frontarm", "main",
  ]);
  assert.deepEqual(
    order({ hideLegs: true, backArmInFront: true, frontArmInFront: true }),
    [
      "body", "head-utuh", "expression", "tangan-kanan", "backarm",
      "main", "tangan-kiri", "frontarm",
    ]
  );
});
