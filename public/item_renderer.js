/* Draws worn items the way the game's own recipe files describe them: wings that
   flap, mounts, weapons that turn the arm. The recipes come from
   build_item_renderers.py. Coordinates are sprite pixels inside the 32x32 player. */
(function itemRendererModule(root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.GTItemRenderer = api;
  }
})(
  typeof window !== "undefined" ? window : globalThis,
  function createItemRenderer() {
    const SHOULDERS = Object.freeze({
      front: Object.freeze({ x: 9, y: 18 }),
      back: Object.freeze({ x: 24, y: 18 })
    });
    const FRAME_REACH = Object.freeze({ min: -32, max: 64 });
    const MARGIN_STEP = 8;
    const MAX_MARGIN = 32;
    const EMPTY_BOOK = Object.freeze({ items: {}, recipes: {} });

    let book = EMPTY_BOOK;
    let currentPose = "stand";
    const descriptors = new Map();
    const punchRecipes = new Map();

    function setRecipes(value) {
      book = value && value.items && value.recipes ? value : EMPTY_BOOK;
      descriptors.clear();
      punchRecipes.clear();
    }

    /* "stand" or "punch" */
    function setPose(pose) {
      currentPose = pose;
    }

    function getRecipe(item, pose = currentPose) {
      if (!item) return null;
      const recipe = book.recipes[book.items[String(item.id)]] || null;
      if (pose !== "punch" || !recipe?.punch) return recipe;
      if (!punchRecipes.has(recipe)) {
        punchRecipes.set(recipe, { ...recipe, ...recipe.punch });
      }
      return punchRecipes.get(recipe);
    }

    /* An item with its own punch, like a sword that swings or gloves that hit
       with both arms, replaces the flying fist everyone else has. */
    function hasOwnPunch(item) {
      const recipe = getRecipe(item, "punch");
      if (!recipe) return false;
      return Boolean(recipe.arms?.back) ||
        "arms" in (recipe.punch || {}) ||
        Boolean(recipe.punch && item.slot === "Hand");
    }

    /* The playback controls count stills. A recipe has no cells to step
       through, so every still is just a moment in its loop. */
    function getDescriptor(recipe) {
      if (!recipe || recipe.frames < 2) return null;
      if (!descriptors.has(recipe)) {
        descriptors.set(recipe, {
          mode: "replace-frame",
          frames: Array.from({ length: recipe.frames }, () => ({ dx: 0, dy: 0 }))
        });
      }
      return descriptors.get(recipe);
    }

    function getTime(recipe, playback, nowMs) {
      const start = (playback.frame || 0) * recipe.interval;
      if (playback.mode !== "playing" || !recipe.interval) return start;
      const elapsed = Math.max(0, nowMs - (playback.startedAtMs ?? nowMs));
      return start + (elapsed * recipe.interval) / playback.intervalMs;
    }

    function getSheets(recipe) {
      return [...new Set(recipe.layers.map(layer => layer.sheet).filter(Boolean))];
    }

    // --- Values over time ---------------------------------------------------

    function sample([period, keys], time, column = 1) {
      const at = (((time % period) + period) % period) / period;
      for (let index = 1; index < keys.length; index += 1) {
        const from = keys[index - 1];
        const to = keys[index];
        if (at < from[0] || at > to[0]) continue;
        const share = to[0] > from[0] ? (at - from[0]) / (to[0] - from[0]) : 0;
        return from[column] + (to[column] - from[column]) * share;
      }
      return (at < keys[0][0] ? keys[0] : keys[keys.length - 1])[column];
    }

    function getArmAngle(recipe, arm, time) {
      const angle = recipe?.arms?.[arm] || 0;
      return Array.isArray(angle) ? sample(angle, time) : angle;
    }

    function getCell(layer, time) {
      if (!layer.durations) return layer.frames[0];
      const loop = layer.durations.reduce((sum, length) => sum + length, 0);
      let rest = time % loop;
      for (let index = 0; index < layer.frames.length; index += 1) {
        if (rest < layer.durations[index]) return layer.frames[index];
        rest -= layer.durations[index];
      }
      return layer.frames[layer.frames.length - 1];
    }

    // --- Matrices as [a, b, c, d, e, f], the order canvas uses ---------------

    function multiply(m, n) {
      return [
        m[0] * n[0] + m[2] * n[1],
        m[1] * n[0] + m[3] * n[1],
        m[0] * n[2] + m[2] * n[3],
        m[1] * n[2] + m[3] * n[3],
        m[0] * n[4] + m[2] * n[5] + m[4],
        m[1] * n[4] + m[3] * n[5] + m[5]
      ];
    }

    function turnAround(x, y, degrees) {
      const angle = (degrees * Math.PI) / 180;
      const cos = Math.cos(angle);
      const sin = Math.sin(angle);
      return [cos, sin, -sin, cos, x - cos * x + sin * y, y - sin * x - cos * y];
    }

    function getStepMatrix(step, time) {
      if (Array.isArray(step)) return step;
      if (step.turn) {
        return turnAround(0, 0, sample([step.period, step.turn], time));
      }
      const track = [step.period, step.move];
      return [1, 0, 0, 1, sample(track, time, 1), sample(track, time, 2)];
    }

    /* From the pixels of one sprite cell to the player. */
    function getLayerMatrix(layer, time, armAngle = 0) {
      let matrix = [1, 0, 0, 1, 0, 0];
      if (layer.arm && armAngle && layer.fixed === undefined) {
        const { x, y } = SHOULDERS[layer.arm];
        matrix = turnAround(x, y, armAngle);
      }
      layer.path.forEach(step => {
        matrix = multiply(matrix, getStepMatrix(step, time));
      });
      if (layer.line) return matrix;

      const value = (name, fallback) => {
        const track = layer.tracks?.[name];
        return track ? sample(track, time) : fallback;
      };
      const both = value("scale", 1);
      const [baseX, baseY] = layer.scale || [1, 1];
      const scaleX = baseX * value("scale.x", both);
      const scaleY = baseY * value("scale.y", both);
      const width = layer.size[0] * scaleX;
      const height = layer.size[1] * scaleY;
      const left = -layer.anchor[0] * width;
      const top = -layer.anchor[1] * height;
      const [offsetX, offsetY] = layer.offset || [0, 0];
      matrix = multiply(matrix, [
        1, 0, 0, 1, offsetX + value("pos.x", 0), offsetY + value("pos.y", 0)
      ]);
      const angle = value("rotation", 0) + (layer.fixed || 0);
      if (angle) {
        matrix = multiply(
          matrix,
          turnAround(left + width / 2, top + height / 2, angle)
        );
      }
      return multiply(matrix, [scaleX, 0, 0, scaleY, left, top]);
    }

    function getAlpha(layer, time) {
      const track = layer.tracks?.alpha;
      const tint = Array.isArray(layer.tint) ? layer.tint[3] ?? 255 : 255;
      const alpha =
        (layer.alpha ?? 1) * (track ? sample(track, time) : 1) * (tint / 255);
      return Math.max(0, Math.min(1, alpha));
    }

    // --- Drawing --------------------------------------------------------------

    /* getSprite(layer, cell) gives the picture of that one cell. */
    function drawLayers(ctx, layers, { origin, scale, time, arms = {}, getSprite }) {
      layers.forEach(layer => {
        const alpha = getAlpha(layer, time);
        if (!alpha) return;
        ctx.save();
        ctx.imageSmoothingEnabled = Boolean(layer.soft);
        ctx.globalAlpha *= alpha;
        if (layer.glow) ctx.globalCompositeOperation = "lighter";
        ctx.transform(scale, 0, 0, scale, origin.x * scale, origin.y * scale);
        ctx.transform(...getLayerMatrix(layer, time, arms[layer.arm] || 0));
        if (layer.line) {
          const [x0, y0, x1, y1] = layer.line;
          ctx.strokeStyle = `rgb(${layer.tint.join(",")})`;
          ctx.lineWidth = layer.width;
          ctx.beginPath();
          ctx.moveTo(x0, y0);
          ctx.lineTo(x1, y1);
          ctx.stroke();
        } else {
          const [width, height] = layer.size;
          const [flipX, flipY] = layer.flip || [0, 0];
          if (flipX) ctx.transform(-1, 0, 0, 1, width, 0);
          if (flipY) ctx.transform(1, 0, 0, -1, 0, height);
          ctx.drawImage(
            getSprite(layer, getCell(layer, time)), 0, 0, width, height
          );
        }
        ctx.restore();
      });
    }

    /* Extra room around the 96px frame, so wide wings and long mounts are not
       cut off at the edge. */
    function getFrameMargin(items) {
      const reach = items.reduce((most, item) => {
        const box = getRecipe(item)?.box;
        if (!box) return most;
        return Math.max(
          most,
          FRAME_REACH.min - box[0],
          FRAME_REACH.min - box[1],
          box[2] - FRAME_REACH.max,
          box[3] - FRAME_REACH.max
        );
      }, 0);
      return Math.min(MAX_MARGIN, Math.ceil(reach / MARGIN_STEP) * MARGIN_STEP);
    }

    return Object.freeze({
      SHOULDERS,
      setRecipes,
      setPose,
      getRecipe,
      hasOwnPunch,
      getDescriptor,
      getTime,
      getSheets,
      getArmAngle,
      getCell,
      getLayerMatrix,
      getAlpha,
      drawLayers,
      getFrameMargin
    });
  }
);
