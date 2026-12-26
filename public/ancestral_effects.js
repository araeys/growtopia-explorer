(function ancestralEffectsModule(root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) {
    module.exports = api;
  }
  if (root) {
    root.AncestralEffects = api;
  }
})(
  typeof window !== "undefined" ? window : globalThis,
  function createAncestralEffects() {
    const ANCESTRAL_THEMES = Object.freeze({
      tesseract: Object.freeze({
        key: "tesseract",
        label: "Tesseract of Dimensions",
        primary: "#38bdf8",
        secondary: "#0284c7",
        highlight: "#e0f2fe",
        flame: "#06b6d4",
        flameCore: "#cffafe",
        badgeBg: "#0c3547",
        badgeColor: "#7dd3fc",
        match: "tesseract of dimensions"
      }),
      totem: Object.freeze({
        key: "totem",
        label: "Totem of Wisdom",
        primary: "#f59e0b",
        secondary: "#b45309",
        highlight: "#fef08a",
        flame: "#eab308",
        flameCore: "#fef9c3",
        badgeBg: "#3f2a09",
        badgeColor: "#fcd34d",
        match: "totem of wisdom"
      }),
      lens: Object.freeze({
        key: "lens",
        label: "Lens of Riches",
        primary: "#ef4444",
        secondary: "#991b1b",
        highlight: "#fde047",
        flame: "#f97316",
        flameCore: "#fef08a",
        badgeBg: "#451212",
        badgeColor: "#fca5a5",
        match: "lens of riches"
      }),
      seed: Object.freeze({
        key: "seed",
        label: "Seed of Life",
        primary: "#22c55e",
        secondary: "#15803d",
        highlight: "#bbf7d0",
        flame: "#10b981",
        flameCore: "#d1fae5",
        badgeBg: "#0d3522",
        badgeColor: "#86efac",
        match: "seed of life"
      }),
      orb: Object.freeze({
        key: "orb",
        label: "Orb of Time",
        primary: "#a855f7",
        secondary: "#6b21a8",
        highlight: "#fde68a",
        flame: "#d946ef",
        flameCore: "#fae8ff",
        badgeBg: "#34144c",
        badgeColor: "#e9d5ff",
        match: "orb of time"
      })
    });

    const LEVEL_PATTERN = /:\s*level\s+(\d+)\b/i;

    function parseAncestral(item) {
      if (!item || typeof item !== "object") return null;
      const name = String(item.name || "").trim();
      const lower = name.toLowerCase();
      if (!lower.startsWith("ancestral ")) return null;

      const theme = Object.values(ANCESTRAL_THEMES).find(entry =>
        lower.includes(entry.match)
      );
      if (!theme) return null;

      const match = name.match(LEVEL_PATTERN);
      const parsedLevel = match ? Number(match[1]) : 1;
      const level = Math.max(1, Math.min(6, Number.isFinite(parsedLevel) ? Math.trunc(parsedLevel) : 1));

      return {
        key: theme.key,
        label: theme.label,
        level,
        theme
      };
    }

    function isAnimatedArtifact(item) {
      return Boolean(item && item.slot === "Artifact");
    }

    function getLevelScale(level) {
      const lvl = Math.max(1, Math.min(6, Math.trunc(Number(level) || 1)));
      return {
        level: lvl,
        flameHeight: 6 + lvl * 2.2,
        shardCount: 2 + lvl,
        auraAlpha: 0.16 + lvl * 0.055,
        orbitRadiusX: 16 + lvl * 1.4,
        orbitRadiusY: 8 + lvl * 0.8,
        showHalo: lvl >= 4,
        showFootFlames: lvl >= 2
      };
    }

    function getArtifactBobOffsetY(nowMs, phase = 0) {
      const sec = (Number(nowMs) || 0) / 1000;
      return Math.sin(sec * 2.8 + phase) * 1.4;
    }

    function pxRect(ctx, scale, x, y, w, h, color, alpha) {
      if (alpha !== undefined) ctx.globalAlpha = Math.max(0, Math.min(1, alpha));
      ctx.fillStyle = color;
      ctx.fillRect(
        Math.round(x) * scale,
        Math.round(y) * scale,
        Math.max(1, Math.round(w)) * scale,
        Math.max(1, Math.round(h)) * scale
      );
    }

    function drawFlamePillar(ctx, scale, cx, footY, height, wave, outerColor, coreColor, alpha) {
      const steps = Math.max(4, Math.round(height));
      for (let i = 0; i < steps; i += 1) {
        const u = i / steps;
        const sway = Math.round(Math.sin(wave + u * 4.5) * (0.6 + u * 1.2));
        const width = Math.max(1, Math.round((1 - u * 0.72) * 5));
        const x = cx - Math.floor(width / 2) + sway;
        const y = footY - i - 1;
        pxRect(ctx, scale, x, y, width, 1, outerColor, alpha * (1 - u * 0.65));
        if (width >= 3 && u < 0.7) {
          pxRect(ctx, scale, x + 1, y, width - 2, 1, coreColor, alpha * (0.9 - u * 0.5));
        }
      }
    }

    function drawFloatingRelic(ctx, info, scale, cx, cy, sec) {
      const { key, theme, level } = info;
      const pulse = 0.75 + 0.25 * Math.sin(sec * 5.0);

      // Soft radial glow halo for upgraded levels (Lv 4-6) — fades cleanly to zero (no hard circle!)
      if (level >= 4) {
        ctx.save();
        const haloRadius = (8.0 + (level - 4) * 1.1) * scale;
        if (typeof ctx.createRadialGradient === "function") {
          const hGrad = ctx.createRadialGradient(
            cx * scale,
            cy * scale,
            1 * scale,
            cx * scale,
            cy * scale,
            haloRadius
          );
          hGrad.addColorStop(0, theme.highlight);
          hGrad.addColorStop(0.45, theme.primary);
          hGrad.addColorStop(1, "rgba(0, 0, 0, 0)");
          ctx.globalAlpha = 0.28 + (level - 4) * 0.08 + pulse * 0.08;
          ctx.fillStyle = hGrad;
        } else {
          ctx.globalAlpha = 0.22 + (level - 4) * 0.06;
          ctx.fillStyle = theme.primary;
        }
        ctx.beginPath();
        ctx.arc(cx * scale, cy * scale, haloRadius, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }

      ctx.save();
      if (key === "orb") {
        // Golden & violet hourglass hovering cleanly above the player's head
        pxRect(ctx, scale, cx - 4, cy - 5, 9, 1, theme.highlight, 1);
        pxRect(ctx, scale, cx - 3, cy - 4, 7, 1, theme.highlight, 0.95);
        pxRect(ctx, scale, cx - 3, cy - 3, 7, 2, theme.primary, 0.95);
        pxRect(ctx, scale, cx - 1, cy - 1, 3, 1, theme.highlight, 0.95);
        pxRect(ctx, scale, cx, cy, 1, 1, pulse > 0.8 ? "#ffffff" : theme.highlight, 1);
        pxRect(ctx, scale, cx - 1, cy + 1, 3, 1, theme.primary, 0.95);
        pxRect(ctx, scale, cx - 3, cy + 2, 7, 2, theme.secondary, 0.95);
        pxRect(ctx, scale, cx - 2, cy + 3, 5, 1, theme.highlight, 0.92);
        pxRect(ctx, scale, cx - 4, cy + 4, 9, 1, theme.highlight, 1);
      } else if (key === "tesseract") {
        // Glowing floating cyan hypercube
        pxRect(ctx, scale, cx - 3, cy - 3, 7, 7, theme.secondary, 0.95);
        pxRect(ctx, scale, cx - 2, cy - 2, 5, 5, theme.primary, 1);
        pxRect(ctx, scale, cx - 1, cy - 1, 3, 3, theme.highlight, 0.85 + pulse * 0.15);
        // Corner frame edges
        pxRect(ctx, scale, cx - 3, cy - 3, 7, 1, theme.highlight, 0.9);
        pxRect(ctx, scale, cx - 3, cy + 3, 7, 1, theme.highlight, 0.9);
        pxRect(ctx, scale, cx - 3, cy - 3, 1, 7, theme.highlight, 0.9);
        pxRect(ctx, scale, cx + 3, cy - 3, 1, 7, theme.highlight, 0.9);
      } else if (key === "totem") {
        // Hovering golden scroll/totem
        pxRect(ctx, scale, cx - 4, cy - 3, 9, 6, theme.secondary, 0.95);
        pxRect(ctx, scale, cx - 3, cy - 2, 7, 4, theme.primary, 1);
        pxRect(ctx, scale, cx - 4, cy - 3, 1, 6, theme.highlight, 1);
        pxRect(ctx, scale, cx + 4, cy - 3, 1, 6, theme.highlight, 1);
        pxRect(ctx, scale, cx - 1, cy - 1, 3, 2, theme.highlight, 0.85 + pulse * 0.15);
      } else if (key === "lens") {
        // Gleaming ruby lens set in gold rim
        pxRect(ctx, scale, cx - 2, cy - 4, 5, 9, theme.highlight, 0.95);
        pxRect(ctx, scale, cx - 4, cy - 2, 9, 5, theme.highlight, 0.95);
        pxRect(ctx, scale, cx - 2, cy - 2, 5, 5, theme.primary, 1);
        pxRect(ctx, scale, cx - 1, cy - 2, 2, 2, "#fecaca", 0.9);
        pxRect(ctx, scale, cx + 1, cy + 1, 1, 1, theme.highlight, pulse);
      } else if (key === "seed") {
        // Glowing emerald seed crystal
        pxRect(ctx, scale, cx, cy - 5, 1, 10, theme.secondary, 0.95);
        pxRect(ctx, scale, cx - 1, cy - 4, 3, 8, theme.primary, 0.95);
        pxRect(ctx, scale, cx - 2, cy - 2, 5, 4, theme.primary, 1);
        pxRect(ctx, scale, cx - 1, cy - 2, 2, 3, theme.highlight, 0.9);
        // Tiny sprouting wings/leaves
        pxRect(ctx, scale, cx - 3, cy - 3, 2, 1, theme.highlight, 0.85);
        pxRect(ctx, scale, cx + 2, cy - 3, 2, 1, theme.highlight, 0.85);
      }
      ctx.restore();
    }

    function drawAncestralBackLayer(ctx, item, origin, scale, nowMs) {
      const info = parseAncestral(item);
      if (!info) return false;

      const sec = (Number(nowMs) || 0) / 1000;
      const spec = getLevelScale(info.level);
      const centerX = origin.x + 16;
      const centerY = origin.y + 16;
      const footY = origin.y + 32;

      ctx.save();
      // Ambient circular aura behind player body
      const auraPulse = 0.88 + 0.12 * Math.sin(sec * 3.4);
      const gradRadius = (20 + info.level * 2.5) * auraPulse * scale;
      if (typeof ctx.createRadialGradient === "function") {
        const grad = ctx.createRadialGradient(
          centerX * scale,
          centerY * scale,
          2 * scale,
          centerX * scale,
          centerY * scale,
          gradRadius
        );
        grad.addColorStop(0, info.theme.primary);
        grad.addColorStop(1, "rgba(0, 0, 0, 0)");
        ctx.globalAlpha = spec.auraAlpha;
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(centerX * scale, centerY * scale, gradRadius, 0, Math.PI * 2);
        ctx.fill();
      }

      // Flanking animated elemental flame pillars behind the avatar
      const pillarOffset = 15 + info.level * 0.6;
      const flameAlpha = 0.55 + info.level * 0.06;
      drawFlamePillar(
        ctx,
        scale,
        centerX - pillarOffset,
        footY,
        spec.flameHeight,
        sec * 6.2,
        info.theme.flame,
        info.theme.flameCore,
        flameAlpha
      );
      drawFlamePillar(
        ctx,
        scale,
        centerX + pillarOffset,
        footY,
        spec.flameHeight,
        sec * 6.2 + 1.9,
        info.theme.flame,
        info.theme.flameCore,
        flameAlpha
      );
      ctx.restore();
      return true;
    }

    function drawAncestralFrontLayer(ctx, item, origin, scale, nowMs) {
      const info = parseAncestral(item);
      if (!info) return false;

      const sec = (Number(nowMs) || 0) / 1000;
      const spec = getLevelScale(info.level);
      const centerX = origin.x + 16;
      const bob = Math.sin(sec * 2.8) * 1.3;
      const relicY = origin.y - 6 + bob;

      ctx.save();
      // Orbiting pixel shards / motes around the head and torso
      for (let i = 0; i < spec.shardCount; i += 1) {
        const angle = sec * (1.7 + info.level * 0.12) + (i * Math.PI * 2) / spec.shardCount;
        const ox = centerX + Math.cos(angle) * spec.orbitRadiusX;
        const oy = origin.y + 8 + Math.sin(angle) * spec.orbitRadiusY;
        const depthAlpha = 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(angle));
        const size = (i % 2 === 0 && info.level >= 3) ? 2 : 1;
        const col = i % 2 === 0 ? info.theme.highlight : info.theme.primary;
        pxRect(ctx, scale, ox, oy, size, size, col, depthAlpha);
      }

      // Rising sparkles around the feet for Level 2+
      if (spec.showFootFlames) {
        const emberCount = 2 + Math.floor(info.level / 2);
        for (let i = 0; i < emberCount; i += 1) {
          const cycle = (sec * 1.15 + i / emberCount) % 1;
          const side = i % 2 === 0 ? -1 : 1;
          const ex = centerX + side * (11 + ((i * 3) % 7)) + Math.sin(cycle * Math.PI * 2) * 1.5;
          const ey = origin.y + 30 - cycle * (14 + info.level * 2);
          const ea = (1 - cycle) * 0.85;
          pxRect(ctx, scale, ex, ey, 1, 2, i % 2 === 0 ? info.theme.flameCore : info.theme.flame, ea);
        }
      }

      // Floating main Ancestral relic hovering cleanly above the head
      drawFloatingRelic(ctx, info, scale, centerX, relicY, sec);
      ctx.restore();
      return true;
    }

    return Object.freeze({
      ANCESTRAL_THEMES,
      parseAncestral,
      isAnimatedArtifact,
      getLevelScale,
      getArtifactBobOffsetY,
      drawAncestralBackLayer,
      drawAncestralFrontLayer
    });
  }
);
