'use strict';
// Pure data contracts shared by the viewer and deterministic regression tests.
const Observatory = (() => {
  const text = v => v == null ? '' : typeof v === 'object' ? JSON.stringify(v) : String(v);
  const integer = v => (typeof v === 'string' || Number.isSafeInteger(v)) && /^(0|-?[1-9][0-9]*)$/.test(text(v));
  function compare(a, b) {
    if (a == null) return b == null ? 0 : 1;
    if (b == null) return -1;
    if (integer(a) && integer(b)) {
      const x = BigInt(a), y = BigInt(b);
      return x < y ? -1 : x > y ? 1 : 0;
    }
    return text(a).localeCompare(text(b), undefined, {numeric: true});
  }
  function numeric(v) {
    if (!['string', 'number'].includes(typeof v) || text(v).trim() === '') return null;
    const n = Number(v);
    return Number.isFinite(n) ? n : null;
  }
  function coordinate(v) {
    if (v == null || v === '') return {reason: '欠損'};
    if (numeric(v) !== null) return {value: numeric(v)};
    return {reason: integer(v) ? 'Number範囲外' : '非数値・非有限値'};
  }
  // Exact grouping precedes coordinate conversion and the display limit.
  function plotData(rows, {chart, x, y, z, series, log = false, limit = 2500}) {
    const reasons = {}, groups = new Map();
    const omit = reason => { reasons[reason] = (reasons[reason] || 0) + 1; };
    let missingX = 0;
    if (chart === 'histogram') for (const r of rows) {
      if (r[x] == null || r[x] === '') { missingX++; continue; }
      const exact = integer(r[x]) ? BigInt(r[x]).toString() : text(r[x]);
      const s = series ? text(r[series]) : '全系列', key = JSON.stringify([exact, s]);
      if (!groups.has(key)) groups.set(key, {r, s, exact, frequency: 0});
      groups.get(key).frequency++;
    }
    const source = chart === 'histogram' ? [...groups.values()] : rows.map(r => ({r, s: series ? text(r[series]) : '全系列'}));
    const valid = [];
    for (const d of source) {
      const xx = coordinate(d.r[x]), yy = coordinate(chart === 'histogram' ? d.frequency : d.r[y]);
      let reason = xx.reason ? 'X: ' + xx.reason : yy.reason ? 'Y: ' + yy.reason : log && yy.value <= 0 ? 'Y: 対数非正値' : null;
      let zz;
      if (!reason && chart === 'heatmap') { zz = coordinate(d.r[z]); if (zz.reason) reason = '色: ' + zz.reason; }
      if (reason) { omit(reason); continue; }
      valid.push({...d, x: xx.value, y: yy.value, z: zz?.value});
    }
    return {data: valid.slice(0, limit), inputRows: rows.length, missingX,
      aggregatedRows: chart === 'histogram' ? rows.length - missingX : null,
      groups: chart === 'histogram' ? source.map(d => ({x: d.exact, series: d.s, frequency: d.frequency})) : [],
      validPoints: valid.length, truncated: Math.max(0, valid.length - limit), reasons};
  }
  // Scale before subtracting: max-min can overflow for opposite huge signs.
  // A constant (including rounded-equal integers) occupies the axis centre.
  function axis(values) {
    const low = Math.min(...values), high = Math.max(...values);
    const magnitude = Math.max(Math.abs(low), Math.abs(high)) || 1;
    const a = low / magnitude, b = high / magnitude;
    return {
      unit: v => low === high || a === b ? 0.5 : Math.max(0, Math.min(1, (v / magnitude - a) / (b - a))),
      tick: t => low === high ? low : (a * (1 - t) + b * t) * magnitude,
    };
  }
  const datasets = {
    'power-residues': ['n', 'modulus', 'residue_count', 'residues'],
    'reachable-residues': ['n', 'p', 'q', 'modulus', 'residues'],
    'constant-fibers': ['subject', 'c', 'count'],
    'finite-solvability': ['subject', 'c', 'count', 'existence'],
    'image-growth': ['distinct_constants', 'image_min', 'image_max'],
    'fiber-frequency': ['fiber_size', 'constants_with_size'],
    'constant-classes': ['modulus', 'residue', 'tuple_count'],
    'search-pruning': ['subject', 'algorithm', 'raw_result_id'],
    'search-results': ['schema_version', 'subject', 'algorithm', 'solutions', 'guarantee'],
    'algorithm-performance': ['subject', 'algorithm', 'repeat', 'total_seconds'],
    'forward-inverse': ['subject', 'task', 'c', 'inverse_seconds'],
    'forward-cost': ['n', 'c', 'forward_seconds'],
    'accepted-map': ['subject', 'existence', 'evidence'],
  };
  const object = v => v !== null && typeof v === 'object' && !Array.isArray(v);
  const require = (ok, message) => { if (!ok) throw Error(message); };
  function canonicalJSON(v) {
    if (Array.isArray(v)) return '[' + v.map(canonicalJSON).join(',') + ']';
    if (object(v)) return '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + canonicalJSON(v[k])).join(',') + '}';
    return JSON.stringify(v);
  }
  function validateManifest(m) {
    require(object(m) && m.schema_version === '3' && m.specification?.version === '3', '対応外のmanifest schema/version');
    require(typeof m.implementation_sha === 'string' && /^[0-9a-f]{40}$/.test(m.implementation_sha), '実装SHAが不正');
    require(typeof m.input_hash === 'string' && /^[0-9a-f]{64}$/.test(m.input_hash), '入力hashが不正');
    require(object(m.source_hashes) && Object.keys(m.source_hashes).length > 0 && Object.values(m.source_hashes).every(h => typeof h === 'string' && /^[0-9a-f]{64}$/.test(h)), 'source hash契約が不正');
    require(object(m.normalized_record_defaults) && m.record_resolution === 'metadata defaults + dataset entry + row. Search-results carry their full solver records; accepted-map preserves original scope and guarantee.', '来歴継承契約が不正');
    require(Array.isArray(m.datasets) && m.datasets.length === Object.keys(datasets).length, 'データセット一覧が不正');
    const ids = new Set();
    for (const e of m.datasets) {
      require(object(e) && Object.hasOwn(datasets, e.id) && !ids.has(e.id), '未知・重複データセットentry');
      ids.add(e.id);
      require(e.path === e.id + '.jsonl.gz' && e.csv === e.id + '.csv.gz' && e.compression === 'gzip; sha256 binds decompressed JSONL bytes', 'entry path/compression契約が不一致');
      require(Number.isSafeInteger(e.rows) && e.rows > 0 && Number.isSafeInteger(e.bytes) && e.bytes > 0 && Number.isSafeInteger(e.compressed_bytes) && e.compressed_bytes > 0, 'entry行数/bytesが不正');
      require(typeof e.sha256 === 'string' && /^[0-9a-f]{64}$/.test(e.sha256), 'entry hashが不正');
      require(Array.isArray(e.fields) && e.fields.every(k => typeof k === 'string' && k.length) && new Set(e.fields).size === e.fields.length, 'entry fieldsが不正');
      const required = ['record_id', ...datasets[e.id], ...(e.id === 'search-results' ? [] : ['experiment_id', 'implementation_sha', 'input_hash'])];
      require(required.every(k => e.fields.includes(k)), 'entry必須fieldsが欠落');
      for (const k of ['implementation_sha', 'input_hash']) if (Object.hasOwn(e, k)) require(e[k] === m[k], 'entry来歴がmanifestと不一致: ' + k);
    }
    require(Number.isSafeInteger(m.total_rows) && m.total_rows === m.datasets.reduce((n, e) => n + e.rows, 0), 'manifest総行数が不一致');
    return m;
  }
  function validateRows(m, e, rows) {
    require(rows.length === e.rows, '行数がmanifestと一致しない');
    const ids = new Set(), union = new Set();
    for (const r of rows) {
      require(object(r), 'レコードはobjectである必要がある');
      require(typeof r.record_id === 'string' && !ids.has(r.record_id), 'record_idが欠落・重複');
      ids.add(r.record_id);
      if (e.id === 'search-results') {
        require(/^search-[0-9]{3}-(direct|mitm_hash|mitm_sort|modular_dfs|symmetric)$/.test(r.record_id) && r.record_id.endsWith('-' + r.algorithm) && r.schema_version === '3', 'search-results識別情報/versionが不一致');
      } else {
        require(r.record_id.startsWith(e.id + '-') && /^[0-9]{6}$/.test(r.record_id.slice(e.id.length + 1)) && r.experiment_id === e.id && r.raw_data_id === r.record_id, '別データセットのレコード・識別情報');
      }
      for (const k of ['implementation_sha', 'input_hash']) {
        // Full solver records alone inherit absent provenance from the manifest.
        if (e.id === 'search-results' && !Object.hasOwn(r, k)) continue;
        require(typeof r[k] === 'string' && r[k] === m[k], '行の来歴がmanifestと不一致: ' + k);
      }
      for (const k of Object.keys(r)) { require(e.fields.includes(k), '未宣言field: ' + k); union.add(k); }
    }
    require(e.fields.every(k => union.has(k)), 'fieldsと行のfield unionが不一致');
    return Object.freeze({dataset: e.id, dataset_sha256: e.sha256, rows: e.rows,
      implementation_sha: m.implementation_sha, input_hash: m.input_hash,
      schema_version: m.schema_version, specification_version: m.specification.version,
      provenance_contract: e.id === 'search-results' ? 'manifest inheritance; explicit row values must agree' : 'explicit row/manifest equality'});
  }
  return {text, integer, compare, numeric, plotData, axis, validateManifest, validateRows, canonicalJSON};
})();
if (typeof module !== 'undefined') module.exports = Observatory;
