/* 衡 · MERIDIAN 图表引擎：原生 SVG 运行时内联生成，零依赖、零网络请求。
   折线 / 条形 / 分组条形三种图，全部由真实数据数组驱动；缺失年份断点不连线。 */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  function el(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function txt(parent, x, y, s, attrs) {
    var t = el('text', Object.assign({ x: x, y: y, 'font-size': 11, fill: '#4A463C' }, attrs || {}), parent);
    t.textContent = s;
    return t;
  }
  function fmtShort(v, unit) {
    if (v === null || v === undefined || isNaN(v)) return '—';
    var a = Math.abs(v);
    if (unit === 'usd') {
      if (a >= 1e12) return (v / 1e12).toFixed(2) + '万亿';
      if (a >= 1e8) return (v / 1e8).toFixed(1) + '亿';
      if (a >= 1e4) return (v / 1e4).toFixed(1) + '万';
      return '' + Math.round(v);
    }
    if (unit === 'people') {
      if (a >= 1e8) return (v / 1e8).toFixed(2) + '亿';
      if (a >= 1e4) return (v / 1e4).toFixed(1) + '万';
      return '' + Math.round(v);
    }
    if (a >= 1000) return v.toLocaleString('en-US', { maximumFractionDigits: 0 });
    if (a >= 100) return v.toFixed(0);
    if (a >= 10) return v.toFixed(1);
    return v.toFixed(2);
  }

  /* 折线图：series=[{label,color,points:[[year,value|null],...]}]，unit 用于纵轴刻度格式 */
  function lineChart(mount, series, opts) {
    opts = opts || {};
    var W = 720, H = 300, L = 64, R = 14, T = 14, B = 30;
    var xs = [], ys = [];
    series.forEach(function (s) {
      s.points.forEach(function (p) { xs.push(p[0]); if (p[1] !== null && p[1] !== undefined) ys.push(p[1]); });
    });
    if (!ys.length) { mount.textContent = '暂无可用观测数据'; return; }
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs);
    var y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    if (opts.zeroBase) y0 = Math.min(0, y0);
    var pad = (y1 - y0) * 0.08 || 1; y0 -= pad; y1 += pad;
    var X = function (x) { return L + (x - x0) / (x1 - x0 || 1) * (W - L - R); };
    var Y = function (y) { return T + (y1 - y) / (y1 - y0 || 1) * (H - T - B); };
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img' }, mount);
    for (var i = 0; i <= 4; i++) {
      var gy = y0 + (y1 - y0) * i / 4, yy = Y(gy);
      el('line', { x1: L, x2: W - R, y1: yy, y2: yy, stroke: '#D8D2BE', 'stroke-width': 1 }, svg);
      txt(svg, L - 6, yy + 4, fmtShort(gy, opts.unit), { 'text-anchor': 'end' });
    }
    for (var xi = x0; xi <= x1; xi += Math.max(1, Math.round((x1 - x0) / 5))) {
      txt(svg, X(xi), H - 8, '' + xi, { 'text-anchor': 'middle' });
    }
    el('line', { x1: L, x2: L, y1: T, y2: H - B, stroke: '#222321', 'stroke-width': 1 }, svg);
    el('line', { x1: L, x2: W - R, y1: H - B, y2: H - B, stroke: '#222321', 'stroke-width': 1 }, svg);
    series.forEach(function (s) {
      var run = [];
      function flush() {
        if (run.length > 1) {
          el('polyline', { points: run.map(function (p) { return X(p[0]) + ',' + Y(p[1]); }).join(' '), fill: 'none', stroke: s.color, 'stroke-width': 2.2 }, svg);
        }
        run.forEach(function (p) {
          var c = el('circle', { cx: X(p[0]), cy: Y(p[1]), r: 3, fill: s.color }, svg);
          var tt = document.createElementNS(NS, 'title');
          tt.textContent = s.label + ' ' + p[0] + '：' + fmtShort(p[1], opts.unit);
          c.appendChild(tt);
        });
        run = [];
      }
      s.points.forEach(function (p) {
        if (p[1] === null || p[1] === undefined) { flush(); } else { run.push(p); }
      });
      flush();
    });
  }

  /* 横向条形图：rows=[{label,value,color}]，按传入顺序绘制 */
  function barChart(mount, rows, opts) {
    opts = opts || {};
    var W = 720, rh = 26, L = 92, R = 86, T = 6;
    var H = T + rows.length * rh + 6;
    var max = Math.max.apply(null, rows.map(function (r) { return r.value || 0; })) || 1;
    var svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img' }, mount);
    rows.forEach(function (r, i) {
      var y = T + i * rh;
      txt(svg, L - 8, y + rh / 2 + 4, r.label, { 'text-anchor': 'end', fill: '#222321', 'font-size': 12 });
      var w = Math.max(2, (r.value || 0) / max * (W - L - R));
      el('rect', { x: L, y: y + 4, width: w, height: rh - 9, fill: r.color || '#B94736' }, svg);
      txt(svg, L + w + 6, y + rh / 2 + 4, fmtShort(r.value, opts.unit), { fill: '#222321', 'font-size': 12 });
    });
  }

  window.MRD = { lineChart: lineChart, barChart: barChart, fmtShort: fmtShort };
})();
