'use strict';
// Reference expectations are formed independently of the viewer's aggregation.
const assert = require('node:assert/strict');
const fs = require('node:fs'), zlib = require('node:zlib'), crypto = require('node:crypto');
const C = require('../analysis/contracts.js');
const root = require('node:path').resolve(__dirname, '..');
const manifest = JSON.parse(fs.readFileSync(root + '/datasets/phase-3/manifest.json'));
const records = new Map(manifest.datasets.map(e => [e.id, zlib.gunzipSync(fs.readFileSync(root + '/datasets/phase-3/' + e.path)).toString().trim().split('\n').map(JSON.parse)]));
const tests = [];
function test(name, fn) { fn(); tests.push(name); }
const options = {chart: 'histogram', x: 'count', y: 'c', z: 'count', series: '', log: true};
const sample = records.get('constant-fibers').filter(r => r.n === 2 && r.p === 1 && r.q === 1 && r.H === 6);
test('M01 audit sample and unused Y invariance', () => {
  assert.equal(sample.length, 39);
  for (const log of [false, true]) for (const y of ['c', 'count', 'missing']) {
    const result = C.plotData(sample, {...options, y, log});
    assert.deepEqual(result.groups.map(d => [d.x, d.frequency]).sort(), [['1', 34], ['2', 4], ['7', 1]]);
  }
  for (const y of [null, 0, -1, 'garbage', false, {}, '1e999']) {
    const result = C.plotData(sample.map(r => ({...r, ignored: y})), {...options, y: 'ignored'});
    assert.equal(result.aggregatedRows, 39); assert.equal(result.validPoints, 3);
  }
});
test('M01 full population, exact grouping, series and display limit', () => {
  const rows = Array.from({length: 7000}, (_, i) => ({record_id: '' + i, count: String(i % 3000), g: String(i % 2)}));
  const expected = new Map();
  for (const r of rows) { const key = r.count + ':' + r.g; expected.set(key, (expected.get(key) || 0) + 1); }
  const result = C.plotData(rows, {...options, series: 'g'});
  assert.equal(result.aggregatedRows, 7000); assert.equal(result.groups.length, 3000);
  assert.equal(result.data.length, 2500); assert.equal(result.truncated, 500);
  for (const g of result.groups) assert.equal(g.frequency, expected.get(g.x + ':' + g.series));
  assert.equal(result.groups.reduce((n, g) => n + g.frequency, 0), 7000);
  const big = ['9007199254740992', '9007199254740993'];
  assert.equal(C.plotData(big.map(count => ({count})), options).groups.length, 2);
});
test('M01 missing X and unplottable X remain distinguished', () => {
  const result = C.plotData([null, '', 'bad', '9'.repeat(400), '1', '1'].map(count => ({count})), options);
  assert.equal(result.inputRows, 6); assert.equal(result.missingX, 2); assert.equal(result.aggregatedRows, 4);
  assert.equal(result.groups.length, 3); assert.equal(result.validPoints, 1);
  assert.equal(result.data[0].frequency, 2);
});
test('M02 constant axes, opposite huge signs, near limits and rounding collisions', () => {
  const huge = Number('1219760487635835700138573862562971820755615294131238401');
  for (const v of [0, 1, -1, huge, -huge, 1e308, -1e308, Number.MIN_VALUE]) {
    const axis = C.axis([v, v]); assert.equal(axis.unit(v), 0.5);
    for (let i = 0; i <= 5; i++) assert(Number.isFinite(axis.tick(i / 5)));
  }
  for (const values of [[-1e308, 0, 1e308], [Number.MIN_VALUE, 2 * Number.MIN_VALUE], [1e308, 1.0000000000000002e308]]) {
    const axis = C.axis(values);
    assert.equal(axis.unit(values[0]), 0); assert.equal(axis.unit(values.at(-1)), 1);
    for (const v of values) assert(Number.isFinite(axis.unit(v)));
    for (let i = 0; i <= 5; i++) assert(Number.isFinite(axis.tick(i / 5)));
  }
  const a = '9007199254740992', b = '9007199254740993';
  assert.equal(Number(a), Number(b)); assert.equal(C.compare(a, b), -1);
  assert.equal(C.axis([Number(a), Number(b)]).unit(Number(a)), 0.5);
});
test('M02 omission reasons and all graph transformations', () => {
  const rows = [null, 0, -1, '1e999', 'bad', '9'.repeat(400), 1].map((x, i) => ({record_id: '' + i, x, y: x, z: x}));
  for (const chart of ['scatter', 'line', 'heatmap', 'histogram']) for (const log of [false, true]) {
    const result = C.plotData(rows, {chart, x: 'x', y: 'y', z: 'z', log});
    for (const r of result.data) assert(Number.isFinite(r.x) && Number.isFinite(r.y));
    assert(Object.keys(result.reasons).length);
  }
});
test('M03 all 13 heterogeneous datasets and inherited solver provenance', () => {
  C.validateManifest(manifest);
  const hash = crypto.createHash('sha256').update(C.canonicalJSON({specification: manifest.specification, sources: manifest.source_hashes})).digest('hex');
  assert.equal(hash, manifest.input_hash);
  let count = 0;
  for (const e of manifest.datasets) {
    const provenance = C.validateRows(manifest, e, records.get(e.id));
    assert.equal(provenance.dataset_sha256, e.sha256); count += e.rows;
    if (e.id === 'search-results') assert.match(provenance.provenance_contract, /inheritance/);
  }
  assert.equal(count, 16921);
});
test('M03 manifest identity, schema/version, entry contracts', () => {
  const mutations = [m => m.schema_version = '4', m => m.specification.version = '4',
    m => m.datasets[0].id = m.datasets[1].id, m => m.datasets[0].path = '../bad.gz',
    m => m.datasets[0].csv = 'other.csv.gz', m => m.datasets[0].fields = ['record_id'],
    m => m.datasets[0].rows = -1, m => m.datasets[0].sha256 = 'bad',
    m => m.datasets[0].implementation_sha = 'f'.repeat(40), m => m.record_resolution = 'inherit everything',
    m => m.input_hash = null, m => m.total_rows++, m => m.source_hashes = null];
  for (const change of mutations) { const m = structuredClone(manifest); change(m); assert.throws(() => C.validateManifest(m)); }
});
test('M03 hash/count-preserving header provenance mutations', () => {
  const e = manifest.datasets.find(e => e.id === 'constant-fibers');
  for (const k of ['implementation_sha', 'input_hash']) {
    const m = structuredClone(manifest); m[k] = k === 'implementation_sha' ? 'f'.repeat(40) : 'a'.repeat(64);
    assert.throws(() => C.validateRows(m, e, records.get(e.id)), /来歴/);
  }
});
test('M03 per-row missing, wrong type, mixed identity, field unions and solver exception', () => {
  for (const id of ['constant-fibers', 'search-results']) {
    const e = manifest.datasets.find(e => e.id === id), source = records.get(id);
    const mutations = [r => r.implementation_sha = 'f'.repeat(40), r => r.input_hash = 'a'.repeat(64),
      r => r.implementation_sha = null, r => r.input_hash = 7, r => r.record_id = 'other-000000',
      r => r.extra = 1];
    if (id !== 'search-results') mutations.push(r => delete r.implementation_sha, r => delete r.input_hash, r => r.experiment_id = 'other');
    else mutations.push(r => r.schema_version = '2');
    for (const change of mutations) { const rows = structuredClone(source); change(rows[0]); assert.throws(() => C.validateRows(manifest, e, rows)); }
    assert.throws(() => C.validateRows(manifest, e, source.slice(1)));
  }
});
test('L01 original wording retained, corrected scope and undetermined monotonicity', () => {
  const h = JSON.parse(fs.readFileSync(root + '/research/conjectures/phase3-hypotheses.json')).hypotheses.find(h => h.id === 'H304');
  assert.match(h.history[0].original_formal, /monotonically/);
  assert.equal(h.monotonicity_question.status, 'undetermined');
  assert.match(h.formal, /degree alone/); assert.equal(h.related_proofs[0], 'T307');
});
console.log(JSON.stringify({status: 'PASS', groups: tests.length, tests}));
