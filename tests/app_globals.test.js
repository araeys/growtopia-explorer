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
