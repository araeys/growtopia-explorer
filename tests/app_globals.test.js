const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

/* app.js runs in the browser only, so a missing `const` shows up as a crash
   when someone clicks an item. This catches it here instead. */
test("app.js declares every avatar element it uses", () => {
  const source = fs
    .readFileSync(path.join(__dirname, "../public/app.js"), "utf8")
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/(^|\s)\/\/.*$/gm, "");
  const used = new Set(source.match(/(?<![.\w$"'`-])avatar[A-Z]\w*/g));
  const missing = [...used].filter(
    name => !new RegExp(`(?:const|let|function)\\s+${name}\\b`).test(source)
  );
  assert.deepEqual(missing, []);
});

/* On slow internet a sheet has a width long before it has its pixels. Cutting
   an item out of it that early left the item invisible until a refresh. */
test("a sheet counts as loaded only once it is complete", async () => {
  const source = fs.readFileSync(path.join(__dirname, "../public/app.js"), "utf8");
  const [loader] = source.match(/function loadTextureImage[\s\S]*?\r?\n}/);
  const cache = {};
  let image;
  class SlowImage {
    constructor() {
      image = this;
      this.naturalWidth = 512;
      this.complete = false;
    }
  }
  const load = new Function(
    "textureImageCache", "textureImagePromises", "Image", `return ${loader}`
  )(cache, {}, SlowImage);

  const loading = load("tilesheets/particles.png");
  assert.deepEqual(cache, {});
  image.complete = true;
  image.onload();
  assert.equal(await loading, image);
  assert.equal(cache["tilesheets/particles.png"], image);
});
