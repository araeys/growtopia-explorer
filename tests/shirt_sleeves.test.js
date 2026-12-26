const test = require("node:test");
const assert = require("node:assert/strict");
const manifest = require("../public/wearables_manifest.json");
const Sleeves = require("../public/shirt_sleeves.js");

const shirts = new Map(
  manifest.items.filter(item => item.slot === "Shirt").map(item => [item.id, item])
);

test("every listed sleeve belongs to a real shirt and is well formed", () => {
  Object.entries(Sleeves.SHIRT_SLEEVES).forEach(([id, [type, ...colors]]) => {
    assert.ok(shirts.has(Number(id)), `${id} is not a shirt`);
    assert.equal(colors.length, Sleeves.SLEEVE_CELLS[type].length);
    colors.forEach(color => assert.match(color, /^#[0-9a-f]{6}$/));
  });
});

test("a long sleeve is a coloured sleeve plus a coloured cuff", () => {
  assert.deepEqual(Sleeves.getSleeveLayers({ id: 10566 }, "front"), [
    { sx: 0, sy: 0, dx: -7, dy: 2, color: "#0098dc" },
    { sx: 32, sy: 0, dx: -7, dy: 2, color: "#ed7614" }
  ]);
  assert.equal(Sleeves.getSleeveLayers({ id: 10566 }, "back")[0].dx, 8);
});

test("a sleeveless shirt and an empty slot keep bare arms", () => {
  assert.deepEqual(Sleeves.getSleeveLayers({ id: 12446 }, "front"), []);
  assert.deepEqual(Sleeves.getSleeveLayers(null, "front"), []);
});

test("the flying fist wears the same sleeve", () => {
  assert.deepEqual(Sleeves.getFistSleeveLayers({ id: 15366 }), [
    { cell: 6, color: "#425935" },
    { cell: 7, color: "#2d2d2d" }
  ]);
  assert.deepEqual(Sleeves.getFistSleeveLayers(null), []);
});
