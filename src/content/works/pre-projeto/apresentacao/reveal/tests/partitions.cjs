const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const stateModule = { exports: {} };
new Function('module', fs.readFileSync(path.join(__dirname, '../interactions.js'), 'utf8'))(stateModule);
const { partition, step } = stateModule.exports;
for (let day = 1; day <= 4; day++) {
  const rf = partition('rf', day);
  const fo = partition('fo', day);
  assert.equal(rf[day - 1], 'active');
  assert.ok(rf.slice(0, day - 1).every(state => state === 'fixed'));
  assert.ok(rf.slice(day).every(state => state === 'relaxed'));
  assert.equal(fo[day - 1], 'active');
  assert.equal(fo.filter(state => state === 'fixed').length, 3);
  assert.ok(!fo.includes('relaxed'), 'Liberar em FO não significa relaxar.');
}
assert.equal(step(1, -1), 1);
assert.equal(step(4, 1), 4);
assert.equal(step(2, 1), 3);
assert.throws(() => partition('rf', 0), RangeError);
assert.throws(() => partition('invalid', 2), TypeError);
console.log('RF/FO: partições e limites verificados.');
