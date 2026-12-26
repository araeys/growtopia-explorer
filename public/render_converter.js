/**
 * Growtopia Render Blueprint to Editable Blocks Converter
 * Rough color matcher for /renderworld PNG images: one common block per 16px tile
 */
(function(window) {
  'use strict';

  const BLOCK_SIGNATURES = [
    {
      id: 8,
      name: 'Bedrock',
      layer: 'fg',
      targetRGB: [22, 22, 26],
      maxDist: 40,
      condition: (r, g, b) => (r < 55 && g < 55 && b < 60)
    },
    {
      id: 4,
      name: 'Lava',
      layer: 'fg',
      targetRGB: [225, 80, 20],
      maxDist: 60,
      condition: (r, g, b) => (r > 165 && g > 35 && g < 135 && b < 55)
    },
    {
      id: 164,
      name: 'Grey Block',
      layer: 'fg',
      targetRGB: [155, 155, 160],
      maxDist: 45,
      condition: (r, g, b) => (r > 120 && r < 195 && g > 120 && g < 195 && b > 125 && b < 200 && Math.abs(r - g) < 24)
    },
    {
      id: 556,
      name: 'Grey Wallpaper',
      layer: 'bg',
      targetRGB: [95, 95, 102],
      maxDist: 38,
      condition: (r, g, b) => (r > 70 && r < 125 && g > 70 && g < 125 && b > 75 && b < 130 && Math.abs(r - g) < 18)
    },
    {
      id: 550,
      name: 'Bookcase',
      layer: 'fg',
      targetRGB: [120, 65, 35],
      maxDist: 55,
      condition: (r, g, b, varR, varG, varB) => (r > 85 && r < 165 && g > 40 && g < 105 && b > 15 && b < 65 && (varR + varG + varB) > 180)
    },
    {
      id: 100,
      name: 'Wood Block',
      layer: 'fg',
      targetRGB: [135, 78, 36],
      maxDist: 48,
      condition: (r, g, b) => (r > 95 && r < 170 && g > 45 && g < 105 && b > 15 && b < 60)
    },
    {
      id: 52,
      name: 'Wooden Background',
      layer: 'bg',
      targetRGB: [82, 48, 22],
      maxDist: 38,
      condition: (r, g, b) => (r > 55 && r < 110 && g > 30 && g < 70 && b > 10 && b < 40)
    },
    {
      id: 554,
      name: 'Ladder',
      layer: 'fg',
      targetRGB: [140, 90, 45],
      maxDist: 50,
      condition: (r, g, b, varR, varG, varB) => (r > 105 && g > 65 && b > 25 && varR > 300)
    },
    {
      id: 2,
      name: 'Dirt',
      layer: 'fg',
      targetRGB: [92, 56, 32],
      maxDist: 45,
      condition: (r, g, b) => (r > 60 && r < 125 && g > 35 && g < 85 && b > 15 && b < 55)
    },
    {
      id: 14,
      name: 'Cave Background',
      layer: 'bg',
      targetRGB: [42, 26, 16],
      maxDist: 32,
      condition: (r, g, b) => (r > 24 && r < 62 && g > 14 && g < 42 && b > 6 && b < 30)
    },
    {
      id: 10,
      name: 'Rock',
      layer: 'fg',
      targetRGB: [112, 108, 102],
      maxDist: 42,
      condition: (r, g, b) => (r > 80 && r < 140 && g > 80 && g < 140 && b > 75 && b < 135 && Math.abs(r - g) < 18)
    },
    {
      id: 16,
      name: 'Grass',
      layer: 'fg',
      targetRGB: [52, 165, 42],
      maxDist: 65,
      condition: (r, g, b) => (g > 100 && g > r * 1.2 && g > b * 1.2)
    },
    {
      id: 56,
      name: 'Glass Pane',
      layer: 'bg',
      targetRGB: [130, 210, 240],
      maxDist: 65,
      condition: (r, g, b) => (b > 175 && g > 145 && b >= g && r < 210)
    },
    {
      id: 168,
      name: 'White Block',
      layer: 'fg',
      targetRGB: [225, 225, 230],
      maxDist: 55,
      condition: (r, g, b) => (r > 190 && g > 190 && b > 190)
    }
  ];

  class GTRenderConverter {
    static convertRenderToWorldBlocks(imageSource, options = {}) {
      const worldW = options.width || 100;
      const worldH = options.height || 60;
      const sensitivity = options.sensitivity || 1.15;

      const totalTiles = worldW * worldH;
      const fg = new Uint16Array(totalTiles);
      const bg = new Uint16Array(totalTiles);

      const srcW = imageSource.naturalWidth || imageSource.width;
      const srcH = imageSource.naturalHeight || imageSource.height;

      // Draw original image into an offscreen canvas
      const canvas = document.createElement('canvas');
      canvas.width = srcW;
      canvas.height = srcH;
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      if (!ctx) return { fg, bg, detectedCount: 0, stats: {} };

      ctx.drawImage(imageSource, 0, 0, srcW, srcH);

      // Detect border margins (official GT renders have ~50px border on 1700x1060 base)
      let marginLeft = 0, marginTop = 0, innerW = srcW, innerH = srcH;
      const aspectRatio = srcW / srcH;

      // If aspect ratio is around 1.603 (1700 / 1060)
      if (aspectRatio >= 1.50 && aspectRatio <= 1.70) {
        marginLeft = 50 * (srcW / 1700);
        marginTop = 50 * (srcH / 1060);
        innerW = 1600 * (srcW / 1700);
        innerH = 960 * (srcH / 1060);
      }

      const tileW = innerW / worldW;
      const tileH = innerH / worldH;

      let detectedCount = 0;
      const stats = { bedrock: 0, stone: 0, dirt: 0, wood: 0, bookcase: 0, lava: 0, background: 0, other: 0 };

      for (let ty = 0; ty < worldH; ty++) {
        for (let tx = 0; tx < worldW; tx++) {
          const tileIdx = ty * worldW + tx;

          const sampleX = Math.floor(marginLeft + tx * tileW);
          const sampleY = Math.floor(marginTop + ty * tileH);
          const sampleW = Math.max(1, Math.floor(tileW));
          const sampleH = Math.max(1, Math.floor(tileH));

          let imgData;
          try {
            imgData = ctx.getImageData(sampleX, sampleY, sampleW, sampleH);
          } catch (e) {
            console.error('getImageData error:', e);
            break;
          }

          const data = imgData.data;
          let sumR = 0, sumG = 0, sumB = 0, sumA = 0;
          const pixelCount = sampleW * sampleH;

          for (let i = 0; i < data.length; i += 4) {
            sumR += data[i];
            sumG += data[i + 1];
            sumB += data[i + 2];
            sumA += data[i + 3];
          }

          const avgR = sumR / pixelCount;
          const avgG = sumG / pixelCount;
          const avgB = sumB / pixelCount;
          const avgA = sumA / pixelCount;

          if (avgA < 30) continue;

          let varR = 0, varG = 0, varB = 0;
          for (let i = 0; i < data.length; i += 4) {
            varR += Math.pow(data[i] - avgR, 2);
            varG += Math.pow(data[i + 1] - avgG, 2);
            varB += Math.pow(data[i + 2] - avgB, 2);
          }
          varR /= pixelCount;
          varG /= pixelCount;
          varB /= pixelCount;

          // Sky & Mountain Backdrop Filter
          if (avgB > 170 && avgG > 140 && avgR > 80 && (varR + varG + varB) < 160 && ty < 40) {
            continue;
          }
          if (avgG > 135 && avgR > 65 && avgB > 55 && (varR + varG + varB) < 90 && ty < 35) {
            continue;
          }

          // Match against Block Signatures
          let bestMatch = null;
          let minDistance = Infinity;

          for (const sig of BLOCK_SIGNATURES) {
            const dist = Math.sqrt(
              Math.pow(avgR - sig.targetRGB[0], 2) +
              Math.pow(avgG - sig.targetRGB[1], 2) +
              Math.pow(avgB - sig.targetRGB[2], 2)
            );

            const satisfiesCondition = sig.condition ? sig.condition(avgR, avgG, avgB, varR, varG, varB) : true;

            if (satisfiesCondition && dist <= sig.maxDist * sensitivity && dist < minDistance) {
              minDistance = dist;
              bestMatch = sig;
            }
          }

          // Game Rules: Bottom 2 rows are Bedrock
          if (ty >= worldH - 2 && avgR < 65 && avgG < 65 && avgB < 70) {
            bestMatch = { id: 8, layer: 'fg', name: 'Bedrock' };
          }

          // Assign to FG or BG layer
          if (bestMatch) {
            if (bestMatch.layer === 'bg') {
              bg[tileIdx] = bestMatch.id;
              stats.background += 1;
            } else {
              fg[tileIdx] = bestMatch.id;
              if (bestMatch.id === 8) stats.bedrock += 1;
              else if (bestMatch.id === 164) stats.stone += 1;
              else if (bestMatch.id === 2) stats.dirt += 1;
              else if (bestMatch.id === 100) stats.wood += 1;
              else if (bestMatch.id === 550) stats.bookcase += 1;
              else if (bestMatch.id === 4) stats.lava += 1;
              else stats.other += 1;
            }
            detectedCount += 1;
          }
        }
      }

      return { fg, bg, detectedCount, stats };
    }
  }

  if (typeof window !== 'undefined') {
    window.GTRenderConverter = GTRenderConverter;
  }
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { GTRenderConverter, BLOCK_SIGNATURES };
  }
})(typeof window !== 'undefined' ? window : globalThis);
