const test = require("node:test");
const assert = require("node:assert/strict");
const AncestralEffects = require("../public/ancestral_effects.js");

test("parses all 5 Ancestral families across levels 1 to 6", () => {
  const samples = [
    ["Ancestral Tesseract of Dimensions", "tesseract", 1],
    ["Ancestral Tesseract of Dimensions : Level 6", "tesseract", 6],
    ["Ancestral Totem of Wisdom : Level 2", "totem", 2],
    ["Ancestral Lens of Riches : Level 3", "lens", 3],
    ["Ancestral Seed of Life : Level 4", "seed", 4],
    ["Ancestral Orb of Time : Level 5", "orb", 5],
    ["Ancestral Orb of Time", "orb", 1]
  ];

  for (const [name, expectedKey, expectedLevel] of samples) {
    const parsed = AncestralEffects.parseAncestral({ id: 1, slot: "Artifact", name });
    assert.ok(parsed, `expected parsed info for ${name}`);
    assert.equal(parsed.key, expectedKey);
    assert.equal(parsed.level, expectedLevel);
    assert.ok(parsed.theme.primary.startsWith("#"));
  }
});

test("returns null for non-Ancestral artifacts and non-artifacts", () => {
  assert.equal(AncestralEffects.parseAncestral({ id: 9236, slot: "Artifact", name: "Ancient Shards" }), null);
  assert.equal(AncestralEffects.parseAncestral({ id: 362, slot: "Back", name: "Angel Wings" }), null);
  assert.equal(AncestralEffects.parseAncestral(null), null);
});

test("scales aura intensity monotonically from level 1 to level 6", () => {
  const lv1 = AncestralEffects.getLevelScale(1);
  const lv6 = AncestralEffects.getLevelScale(6);
  assert.ok(lv6.flameHeight > lv1.flameHeight);
  assert.ok(lv6.shardCount > lv1.shardCount);
  assert.ok(lv6.auraAlpha > lv1.auraAlpha);
  assert.equal(lv1.showHalo, false);
  assert.equal(lv6.showHalo, true);
  assert.equal(lv1.showFootFlames, false);
  assert.equal(lv6.showFootFlames, true);
});

test("renders both back and front canvas layers without throwing", () => {
  const calls = [];
  const mockCtx = {
    fillStyle: "",
    globalAlpha: 1,
    save() { calls.push("save"); },
    restore() { calls.push("restore"); },
    fillRect(x, y, w, h) { calls.push(["rect", x, y, w, h]); },
    beginPath() {},
    arc() {},
    fill() { calls.push("fill"); },
    createRadialGradient() {
      return { addColorStop() {} };
    }
  };
  const item = { id: 9212, slot: "Artifact", name: "Ancestral Orb of Time : Level 6" };
  const origin = { x: 32, y: 32 };

  assert.equal(AncestralEffects.drawAncestralBackLayer(mockCtx, item, origin, 4, 1200), true);
  const afterBack = calls.length;
  assert.ok(afterBack > 10);

  assert.equal(AncestralEffects.drawAncestralFrontLayer(mockCtx, item, origin, 4, 1200), true);
  assert.ok(calls.length > afterBack + 10);
});
