(function exposeShirtSleeves(root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.ShirtSleeves = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function createApi() {
  const TILE_SIZE = 32;
  // player_sleeve.png holds grey sleeves the game colours per shirt: the
  // sleeve cell gets the first colour, its cuff cell the second.
  const SLEEVE_CELLS = Object.freeze({
    long: [[0, 0], [1, 0]],
    short: [[2, 1], [3, 1]]
  });
  // From a sheet cell to the arm it covers, in the player's 32x32 tile
  const ARM_OFFSETS = Object.freeze({
    front: { x: -7, y: 2 },
    back: { x: 8, y: 2 }
  });
  // player_puncharm.png has the same sleeves again, made for the flying fist
  const FIST_SLEEVE_CELLS = Object.freeze({ long: [0, 1], short: [6, 7] });
  // items.dat has no sleeve data, so these are measured from real renders.
  // A shirt that is not listed keeps bare arms.
  const SHIRT_SLEEVES = Object.freeze({
    7900: ["long", "#4e683e", "#edab50"], // Country Tweed Jacket
    10566: ["long", "#0098dc", "#ed7614"], // Tetra T-Shirt
    11396: ["long", "#c6cee4", "#2b2d3c"], // Varsity Jacket
    12488: ["long", "#0098dc", "#ffc825"], // Blue Star Shirt
    15366: ["short", "#425935", "#2d2d2d"], // Alibi's Shirt
    15976: ["short", "#e1e1ff", "#e20300"], // Clown Pirate Shirt
    16004: ["long", "#2e7e41", "#f6cc0c"] // Emerald Guard Vest
  });

  function getSleeveLayers(shirt, arm) {
    const sleeve = SHIRT_SLEEVES[shirt?.id];
    if (!sleeve) return [];
    const [type, ...colors] = sleeve;
    const { x, y } = ARM_OFFSETS[arm];
    return SLEEVE_CELLS[type].map(([cellX, cellY], index) => ({
      sx: cellX * TILE_SIZE,
      sy: cellY * TILE_SIZE,
      dx: x,
      dy: y,
      color: colors[index]
    }));
  }

  function getFistSleeveLayers(shirt) {
    const sleeve = SHIRT_SLEEVES[shirt?.id];
    if (!sleeve) return [];
    const [type, ...colors] = sleeve;
    return FIST_SLEEVE_CELLS[type].map((cell, index) => ({
      cell,
      color: colors[index]
    }));
  }

  return Object.freeze({
    SHIRT_SLEEVES,
    SLEEVE_CELLS,
    getSleeveLayers,
    getFistSleeveLayers
  });
});
