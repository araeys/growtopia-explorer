import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

import { GTRenderConverter, BLOCK_SIGNATURES } from '../public/render_converter.js';

const items = JSON.parse(readFileSync(new URL('../public/items_db.json', import.meta.url), 'utf8'));

test('GTRenderConverter: every signature points at the block it names', () => {
  assert.ok(BLOCK_SIGNATURES.length >= 10, 'Should have at least 10 core block signatures');
  for (const { id, name, layer } of BLOCK_SIGNATURES) {
    const item = items.find(entry => entry.id === id);
    assert.equal(item?.name, name, `#${id} should be ${name}`);
    assert.equal(layer === 'bg', item.action === 18, `${name} is on the wrong layer`);
  }
  assert.equal(typeof GTRenderConverter.convertRenderToWorldBlocks, 'function');
});
