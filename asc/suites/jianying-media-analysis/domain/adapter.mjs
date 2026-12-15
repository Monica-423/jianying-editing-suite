import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

function sha(bytes) { return createHash('sha256').update(bytes).digest('hex'); }
export const steps = [{ name: 'handoff', run(input) { return Buffer.from(input); } }];
export function verify(output) { assert.ok(Buffer.isBuffer(output) || output instanceof Uint8Array); }
export function test({ root }) {
  const receipt = JSON.parse(readFileSync(join(root, 'domain/source-receipt.json'), 'utf8'));
  assert.equal(receipt.name, 'jianying-media-analysis');
  assert.ok(receipt.files.length > 0);
  for (const file of receipt.files) {
    const bytes = readFileSync(join(root, 'domain', file.path));
    assert.equal(bytes.length, file.bytes, 'byte count ' + file.path);
    assert.equal(sha(bytes), file.sha256, 'sha256 ' + file.path);
  }
  const sample = Buffer.from('skill handoff\n');
  assert.deepEqual(steps[0].run(sample), sample);
  verify(sample);
  return ['source-files-sha256', 'host-handoff-roundtrip'];
}
