(function exposeAvatarTint(root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  root.AvatarTint = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function createApi() {
  const FACE_SIZE = 32;
  // player_eyes.png holds every face twice: the face itself on the top half
  // (eyes, teeth, tongue: never tinted) and, 128 px lower, the skin that lies
  // over it (eyelids, closed eyes, mouth line, Derp's wrinkle).
  const SKIN_MASK_OFFSET_Y = 128;

  function parseHexColor(hex) {
    let value = hex.replace("#", "");
    if (value.length === 3) {
      value = value.split("").map(char => char + char).join("");
    }
    const number = parseInt(value, 16);
    return [(number >> 16) & 255, (number >> 8) & 255, number & 255];
  }

  function tintExpressionImageData(faceData, skinMaskData, colorHex) {
    const face = faceData.data;
    const mask = skinMaskData.data;
    const skin = parseHexColor(colorHex);
    for (let index = 0; index < face.length; index += 4) {
      if (mask[index + 3] === 0) continue;
      for (let channel = 0; channel < 3; channel += 1) {
        face[index + channel] = Math.floor(
          (mask[index + channel] * skin[channel]) / 255
        );
      }
      face[index + 3] = mask[index + 3];
    }
    return faceData;
  }

  function readTile(image, x, y) {
    const canvas = document.createElement("canvas");
    canvas.width = FACE_SIZE;
    canvas.height = FACE_SIZE;
    const context = canvas.getContext("2d", { willReadFrequently: true });
    context.imageSmoothingEnabled = false;
    context.drawImage(
      image, x, y, FACE_SIZE, FACE_SIZE, 0, 0, FACE_SIZE, FACE_SIZE
    );
    return {
      canvas,
      context,
      imageData: context.getImageData(0, 0, FACE_SIZE, FACE_SIZE)
    };
  }

  function createFaceTile(image, x, y, colorHex) {
    const face = readTile(image, x, y);
    const mask = readTile(image, x, y + SKIN_MASK_OFFSET_Y);
    tintExpressionImageData(face.imageData, mask.imageData, colorHex);
    face.context.putImageData(face.imageData, 0, 0);
    return face.canvas;
  }

  return { createFaceTile, tintExpressionImageData };
});
