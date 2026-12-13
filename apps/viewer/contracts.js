'use strict';
// Pure data contracts shared by the viewer and deterministic regression tests.
const Observatory = (() => {
  const text = v => v == null ? '' : typeof v === 'object' ? JSON.stringify(v) : String(v);
  const integer = v => (typeof v === 'string' || Number.isSafeInteger(v)) && /^(0|-?[1-9][0-9]*)$/.test(text(v));
  const missing = v => v == null || typeof v === 'string' && v.trim() === '';
  // Number inputs mean their shortest round-trip decimal spelling, not an
  // unrecorded source integer or an arbitrary-precision binary rational.
  function decimal(v) {
    if (typeof v !== 'string' && typeof v !== 'number' || typeof v === 'number' && !Number.isFinite(v)) return null;
    const match = text(v).trim().match(/^([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:[eE]([+-]?\d+))?$/);
    if (!match) return null;
    const fraction = match[3] ?? match[4] ?? '';
    let digits = ((match[2] || '') + fraction).replace(/^0+/, '');
    if (!digits) return {sign: 0, digits: '0', exponent: 0n};
    const zeros = digits.length - digits.replace(/0+$/, '').length;
    digits = digits.slice(0, digits.length - zeros);
    return {sign: match[1] === '-' ? -1 : 1, digits,
      exponent: BigInt(match[5] || '0') - BigInt(fraction.length) + BigInt(zeros)};
  }
  function compareDecimal(a, b) {
    if (a.sign !== b.sign) return a.sign < b.sign ? -1 : 1;
    if (!a.sign) return 0;
    const ah = BigInt(a.digits.length) + a.exponent, bh = BigInt(b.digits.length) + b.exponent;
    if (ah !== bh) return (ah < bh ? -1 : 1) * a.sign;
    // Equal decimal order: align coefficients only, never materialise 10^exponent.
    const width = Math.max(a.digits.length, b.digits.length);
    const x = a.digits.padEnd(width, '0'), y = b.digits.padEnd(width, '0');
    return x === y ? 0 : (x < y ? -1 : 1) * a.sign;
  }
  function compareNumeric(a, b) {
    if (integer(a) && integer(b)) {
      const x = BigInt(a), y = BigInt(b);
      return x < y ? -1 : x > y ? 1 : 0;
    }
    const x = decimal(a), y = decimal(b);
    if (!x || !y) throw Error('数値比較には有限の十進数が必要');
    return compareDecimal(x, y);
  }
  function compareCategory(a, b) {
    const x = text(a), y = text(b);
    return Math.sign(x.localeCompare(y, undefined, {numeric: true})) || (x < y ? -1 : x > y ? 1 : 0);
  }
  // Fixed type buckets keep mixed numeric/category/missing ordering transitive.
  function compare(a, b) {
    const x = decimal(a), y = decimal(b);
    const ar = x ? 0 : missing(a) ? 2 : 1, br = y ? 0 : missing(b) ? 2 : 1;
    return ar !== br ? ar < br ? -1 : 1 : ar === 0 ? compareDecimal(x, y) : ar === 1 ? compareCategory(a, b) : 0;
  }
  function coordinate(v) {
    if (missing(v)) return {kind: 'missing', reason: '欠損'};
    if (typeof v === 'number' && !Number.isFinite(v)) return {kind: 'nonfinite', reason: '非数値・非有限値'};
    const exact = decimal(v);
    if (!exact) return {kind: 'nonnumeric', reason: '非数値・非有限値'};
    const value = Number(v);
    if (!Number.isFinite(value)) return {kind: 'overflow', reason: 'Number範囲外（overflow）'};
    if (value === 0 && exact.sign !== 0) return {kind: 'underflow', reason: 'Number範囲外（underflow）'};
    return {kind: exact.sign === 0 ? 'zero' : exact.sign > 0 ? 'positive' : 'negative', value};
  }
  function numeric(v) {
    const result = coordinate(v);
    return result.reason ? null : result.value;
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
      let reason = xx.reason ? 'X: ' + xx.reason : yy.reason ? 'Y: ' + yy.reason : log && yy.value <= 0 ? yy.kind === 'zero' ? 'Y: 対数ゼロ' : 'Y: 対数負値' : null;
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
  const viewKeys = ['version', 'dataset', 'provenance', 'filters', 'query', 'cmin', 'cmax', 'chart', 'x', 'y', 'z', 'series', 'scale', 'sort', 'descending', 'selected_record_id'];
  function validateViewHeader(v, datasetIDs) {
    require(object(v) && v.version === '3', '対応外のview.version');
    require(Object.keys(v).every(k => viewKeys.includes(k)), '未対応の表示条件field');
    require(typeof v.dataset === 'string' && datasetIDs.includes(v.dataset), '表示条件のdatasetが不正');
  }
  function validateRange(v) {
    for (const key of ['cmin', 'cmax']) require(typeof v[key] === 'string' && (v[key] === '' || integer(v[key])), 'c の範囲は厳密な十進整数で指定してください。');
    require(!v.cmin || !v.cmax || BigInt(v.cmin) <= BigInt(v.cmax), 'c の下限は上限以下にしてください。');
  }
  function filterRows(rows, v) {
    const filters = Object.entries(v.filters).filter(([, value]) => value !== ''), query = v.query.toLowerCase();
    return rows.filter(r => filters.every(([key, value]) => text(r[key]) === value)
      && (!query || JSON.stringify(r).toLowerCase().includes(query))
      && (!v.cmin || integer(r.c) && BigInt(r.c) >= BigInt(v.cmin))
      && (!v.cmax || integer(r.c) && BigInt(r.c) <= BigInt(v.cmax)));
  }
  function validateView(v, c) {
    validateViewHeader(v, [c.defaults.dataset]);
    const out = {...c.defaults, ...v, filters: {...c.defaults.filters}};
    require(typeof out.query === 'string', '全文検索条件が不正');
    validateRange(out);
    require(['scatter', 'line', 'heatmap', 'histogram'].includes(out.chart), 'グラフ種別が不正');
    require(['linear', 'log'].includes(out.scale), '尺度が不正');
    for (const key of ['x', 'y', 'z']) require(typeof out[key] === 'string' && c.numericFields.includes(out[key]), '数値軸fieldが不正: ' + key);
    require(typeof out.series === 'string' && (out.series === '' || c.fields.includes(out.series)), '系列fieldが不正');
    require(typeof out.sort === 'string' && c.fields.includes(out.sort), 'ソートfieldが不正');
    require(typeof out.descending === 'boolean', '昇降順はbooleanで指定してください。');
    if (Object.hasOwn(v, 'filters')) {
      require(object(v.filters), 'フィルタはobjectで指定してください。');
      for (const [key, value] of Object.entries(v.filters)) {
        require(Object.hasOwn(c.filterOptions, key) && typeof value === 'string' && (value === '' || c.filterOptions[key].includes(value)), 'フィルタfield/valueが不正: ' + key);
        out.filters[key] = value;
      }
    }
    if (Object.hasOwn(v, 'provenance')) {
      require(object(v.provenance), '保存来歴が不正');
      require(['dataset', 'dataset_sha256', 'implementation_sha', 'input_hash'].every(k => Object.hasOwn(v.provenance, k)), '保存来歴の必須fieldが欠落');
      for (const [key, value] of Object.entries(v.provenance)) require(Object.hasOwn(c.provenance, key) && value === c.provenance[key], '保存表示条件と検証済みデータの来歴が不一致: ' + key);
    }
    out.provenance = c.provenance;
    require(out.selected_record_id == null || typeof out.selected_record_id === 'string' && filterRows(c.rows, out).some(r => r.record_id === out.selected_record_id), '選択レコードが抽出集合に存在しない');
    return out;
  }
  return {text, integer, missing, decimal, compareNumeric, compareCategory, compare, coordinate, numeric, plotData, axis,
    validateManifest, validateRows, canonicalJSON, validateViewHeader, validateView, validateRange, filterRows};
})();
if (typeof module !== 'undefined') module.exports = Observatory;
