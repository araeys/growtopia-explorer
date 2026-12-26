const test = require("node:test");
const assert = require("node:assert/strict");
const { tintExpressionImageData } = require("../public/avatar_tint.js");

const SKIN = "#FFC3AA";
const CLEAR = [0, 0, 0, 0];

function tile(...pixels) {
  return {
    width: pixels.length,
    height: 1,
    data: Uint8ClampedArray.from(pixels.flat())
  };
}

function tint(facePixel, maskPixel, colorHex = SKIN) {
  const face = tile(facePixel);
  tintExpressionImageData(face, tile(maskPixel), colorHex);
  return Array.from(face.data);
}

test("face pixels outside the skin mask keep their own colour", () => {
  const cases = [
    ["eye shadow", [230, 230, 230, 255]],
    ["eye white", [255, 255, 255, 255]],
    ["pupil", [0, 0, 0, 255]],
    ["tongue", [236, 6, 27, 255]],
    ["empty", CLEAR]
  ];
  for (const [label, pixel] of cases) {
    assert.deepEqual(tint(pixel, CLEAR), pixel, label);
  }
});

test("every masked pixel follows the skin colour, whatever its shade", () => {
  const cases = [
    ["eyelid", 230, [230, 175, 153, 255]],
    ["closed-eye line and Derp wrinkle", 212, [212, 162, 141, 255]],
    ["mouth line", 120, [120, 91, 80, 255]]
  ];
  for (const [label, gray, expected] of cases) {
    assert.deepEqual(
      tint([gray, gray, gray, 255], [gray, gray, gray, 255]),
      expected,
      label
    );
  }
});

test("the mask shade wins over the face shade", () => {
  // The game draws the Normal mouth light in the face cell, dark in the mask.
  assert.deepEqual(
    tint([230, 230, 230, 255], [120, 120, 120, 255], "#ffffff"),
    [120, 120, 120, 255]
  );
});

test("skin that only exists in the mask is still drawn", () => {
  assert.deepEqual(
    tint(CLEAR, [212, 212, 212, 255], "#4da663"),
    [64, 138, 82, 255]
  );
});

test("short hex colours work and the same tile is returned", () => {
  const face = tile([1, 2, 3, 255]);
  const result = tintExpressionImageData(
    face,
    tile([255, 255, 255, 255]),
    "#f00"
  );
  assert.equal(result, face);
  assert.deepEqual(Array.from(face.data), [255, 0, 0, 255]);
});
