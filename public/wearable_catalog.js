(function wearableCatalogModule(root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.GTWearableCatalog = api;
  }
})(
  typeof window !== "undefined" ? window : globalThis,
  function createWearableCatalog() {
    const ZERO_OFFSET = Object.freeze({ x: 0, y: 0 });
    // Hat, hair and mask art sits in the lower half of its cell, so the game
    // lifts the whole cell onto the head.
    const HEAD_OFFSET = Object.freeze({ x: 0, y: -16 });
    const SLOT_CONFIG = Object.freeze([
      Object.freeze({
        key: "Back",
        label: "Back / Wings / Cape",
        icon: "🪽",
        phase: "behind-base",
        defaultOffset: ZERO_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Artifact",
        label: "Artifact",
        icon: "🔮",
        phase: "behind-base",
        defaultOffset: ZERO_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Pants",
        label: "Pants / Skirt / Shorts",
        icon: "👖",
        phase: "wearable",
        defaultOffset: ZERO_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Feet",
        label: "Feet / Shoes / Boots",
        icon: "👟",
        phase: "wearable",
        defaultOffset: ZERO_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Shirt",
        label: "Shirt / Jacket / Robe",
        icon: "👕",
        phase: "wearable",
        defaultOffset: ZERO_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Chest",
        label: "Chest / Armor / Vest",
        icon: "🦺",
        phase: "wearable",
        defaultOffset: ZERO_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Face",
        label: "Face / Glasses / Mask",
        icon: "🕶️",
        phase: "wearable",
        defaultOffset: ZERO_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Hair",
        label: "Hair / Style",
        icon: "💇",
        phase: "wearable",
        defaultOffset: HEAD_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Hat",
        label: "Hat / Crown / Helmet",
        icon: "🧢",
        phase: "wearable",
        defaultOffset: HEAD_OFFSET,
        randomizable: true
      }),
      Object.freeze({
        key: "Hand",
        label: "Hand Weapon / Tool",
        icon: "⚔️",
        phase: "hand", // over the front arm, so shields and bracelets show
        defaultOffset: Object.freeze({ x: -7, y: 18 }),
        randomizable: true
      })
    ]);

    // Sheets do not share one grid. Shoes are a left foot above a right foot in
    // a 32x64 cell, mounts keep their tail and head the same way, and long hand
    // items are 64x32.
    const profile = (sourceWidth, sourceHeight, pieces) =>
      Object.freeze({
        sourceWidth,
        sourceHeight,
        ...(pieces && { pieces: Object.freeze(pieces.map(Object.freeze)) })
      });
    const RENDER_PROFILES = Object.freeze({
      standard_32: profile(32, 32),
      feet_32x64: profile(32, 64, [{ y: 0 }, { y: 32 }]),
      mount_32x64: profile(32, 64, [{ y: 0, dx: -16, back: true }, { y: 32, dx: 16 }]),
      long_64x32: profile(64, 32),
      large_64: profile(64, 64)
    });
    const ZERO_FRAME = Object.freeze({ dx: 0, dy: 0 });
    const WHOLE_CELL = Object.freeze([Object.freeze({ y: 0 })]);

    const LONG_HAND_OFFSET = Object.freeze({ x: -23, y: 10 });

    // `kind` is the per-item visual effect byte from items.dat. The game uses
    // it to decide how an item sits on the body.
    const KIND_OFFSETS = Object.freeze({
      Face: Object.freeze({
        16: HEAD_OFFSET,
        23: HEAD_OFFSET,
        24: HEAD_OFFSET
      }),
      Hair: Object.freeze({
        12: ZERO_OFFSET,
        17: ZERO_OFFSET,
        19: Object.freeze({ x: 0, y: -22 }),
        47: Object.freeze({ x: 0, y: -6 })
      })
    });
    const KIND_BOTH_ARMS = 11;
    const KIND_OFF_HAND = 30;
    const BOTH_ARMS_BACK_OFFSET = Object.freeze({ x: 8, y: 18 });
    const OFF_HAND_OFFSET = Object.freeze({ x: 7, y: 12 });

    function groupWearablesBySlot(items) {
      const grouped = Object.fromEntries(
        SLOT_CONFIG.map((slot) => [slot.key, []])
      );
      for (const item of Array.isArray(items) ? items : []) {
        if (Object.hasOwn(grouped, item.slot)) {
          grouped[item.slot].push(item);
        }
      }
      return grouped;
    }

    function getRenderProfile(name) {
      return RENDER_PROFILES[name] || RENDER_PROFILES.standard_32;
    }

    function getPlacement(item) {
      if (item.offset) return item.offset;
      if (item.slot === "Hand" && item.render_profile === "long_64x32") {
        return LONG_HAND_OFFSET;
      }
      const byKind = KIND_OFFSETS[item.slot]?.[item.kind];
      if (byKind) return byKind;
      const slot = SLOT_CONFIG.find((entry) => entry.key === item.slot);
      return slot ? slot.defaultOffset : ZERO_OFFSET;
    }

    /**
     * Every sprite rectangle an item is made of, in draw order, with its
     * offset from the player origin. Preview, inventory and exports all draw
     * from this list, so an item can never look different between them.
     */
    function getWearableParts(item, frame = ZERO_FRAME) {
      const { sourceWidth, sourceHeight, pieces = WHOLE_CELL } =
        getRenderProfile(item.render_profile);
      const pieceHeight = sourceHeight / pieces.length;
      const parts = [];

      function addCell(cellX, cellY, offset, back) {
        (item.tints || [null]).forEach((tint, layer) => {
          for (const piece of pieces) {
            parts.push({
              sx: (cellX + layer) * sourceWidth,
              sy: cellY * sourceHeight + piece.y,
              sw: sourceWidth,
              sh: pieceHeight,
              dx: offset.x + (piece.dx || 0),
              dy: offset.y,
              back: back || Boolean(piece.back),
              tint
            });
          }
        });
      }

      const cellX = item.tx + frame.dx;
      const cellY = item.ty + frame.dy;
      if (item.slot === "Hand" && item.kind === KIND_BOTH_ARMS) {
        addCell(cellX, cellY, BOTH_ARMS_BACK_OFFSET, true);
      } else if (item.slot === "Hand" && item.kind === KIND_OFF_HAND) {
        addCell(item.tx + (item.second_cell || 1), item.ty, OFF_HAND_OFFSET, true);
      }
      addCell(cellX, cellY, getPlacement(item), false);
      return parts;
    }

    /**
     * The same parts, scaled into a square icon at a whole-number zoom so the
     * pixels stay square. The copy on the other arm is left out.
     */
    function getIconParts(item, size, frame) {
      const parts = getWearableParts(item, frame).filter(
        (part) => !part.back || item.slot !== "Hand"
      );
      const left = Math.min(...parts.map((part) => part.dx));
      const top = Math.min(...parts.map((part) => part.dy));
      const width = Math.max(...parts.map((part) => part.dx + part.sw)) - left;
      const height = Math.max(...parts.map((part) => part.dy + part.sh)) - top;
      const zoom = Math.max(1, Math.floor(size / Math.max(width, height)));
      return parts.map((part) => ({
        ...part,
        x: Math.floor((size - width * zoom) / 2) + (part.dx - left) * zoom,
        y: Math.floor((size - height * zoom) / 2) + (part.dy - top) * zoom,
        w: part.sw * zoom,
        h: part.sh * zoom
      }));
    }

    // Where the parts of a game recipe go, besides the item's own place
    const RECIPE_PHASES = Object.freeze({
      behind: "behind-base",
      back: "behind-base",
      backarm: "behind-body",
      main: "wearable",
      frontarm: "front-arm",
      front: "front"
    });

    /**
     * Slot layers in drawing order. Items with a part behind the body (mount
     * tail, off-hand sword) get an extra "back" layer, and a mount is drawn
     * over the shirt instead of under it. An item with a game recipe gets one
     * layer for every place the recipe draws in.
     */
    function getRenderLayers(equipped = {}, getRecipe = () => null) {
      const behind = [];
      const back = [];
      const overChest = []; // Back, Artifact and Feet all come before Chest
      const around = [];
      const layers = [];
      const hidesPants = Object.values(equipped).some(
        (item) => item && getRecipe(item)?.hidePants
      );

      function addRecipeLayers(slot, recipe) {
        for (const [place, phase] of Object.entries(RECIPE_PHASES)) {
          if (!recipe.layers.some((layer) => layer.at === place)) continue;
          const layer = { ...slot, defaultOffset: ZERO_OFFSET, phase, part: place };
          const isBackOrMain = place === "back" || place === "main";
          if (place === "behind") behind.push(layer);
          else if (!isBackOrMain) around.push(layer);
          else if (slot.phase === phase && !recipe.mount) layers.push(layer);
          else if (place === "back") back.push(layer);
          else if (slot.phase === "hand") layers.push({ ...layer, phase: "hand" });
          else overChest.push(layer);
        }
      }

      function addPlainLayers(slot, item) {
        const layer = { ...slot, defaultOffset: getPlacement(item) };
        if (getWearableParts(item).some((part) => part.back)) {
          back.push({ ...layer, phase: "behind-base", part: "back" });
          layer.part = "front";
        }
        layers.push(layer);
      }

      for (const slot of SLOT_CONFIG) {
        const item = equipped[slot.key];
        const recipe = item && getRecipe(item);
        if (recipe) addRecipeLayers(slot, recipe);
        else if (!item) layers.push(slot);
        else if (slot.key !== "Pants" || !hidesPants) addPlainLayers(slot, item);
        if (slot.key === "Chest") layers.push(...overChest);
      }
      const feet = equipped.Feet;
      if (feet?.render_profile === "mount_32x64" && !getRecipe(feet)) {
        const [mount] = layers.splice(
          layers.findIndex((layer) => layer.key === "Feet"),
          1
        );
        const shirt = layers.findIndex((layer) => layer.key === "Shirt");
        layers.splice(shirt + 1, 0, mount);
      }
      const front = layers.findIndex((layer) => layer.phase !== "behind-base");
      layers.splice(front, 0, ...back);
      return [...behind, ...layers, ...around];
    }

    return Object.freeze({
      SLOT_CONFIG,
      RENDER_PROFILES,
      groupWearablesBySlot,
      getRenderProfile,
      getPlacement,
      getWearableParts,
      getIconParts,
      getRenderLayers
    });
  }
);
