/* 衡 · MERIDIAN 交互：数字格式化、索引排序/搜索、对比工具、CSV 导出、图表装配。
   全部本地运行，零网络请求。数据来自同目录 data.js 的全局变量。 */
(function () {
  'use strict';

  /* ---------- 格式化 ---------- */
  function fmtVal(key, v) {
    if (v === null || v === undefined || isNaN(v)) return null;
    var u = IND[key] ? IND[key].unit : '';
    var a = Math.abs(v);
    if (u === 'people') {
      if (a >= 1e8) return (v / 1e8).toFixed(2) + ' 亿人';
      if (a >= 1e4) return (v / 1e4).toFixed(1) + ' 万人';
      return Math.round(v) + ' 人';
    }
    if (u === 'usd') {
      if (a >= 1e12) return (v / 1e12).toFixed(2) + ' 万亿美元';
      if (a >= 1e8) return (v / 1e8).toFixed(1) + ' 亿美元';
      return Math.round(v).toLocaleString('en-US') + ' 美元';
    }
    if (u === 'pct') return v.toFixed(1) + '%';
    if (u === 'years') return v.toFixed(1) + ' 岁';
    if (u === 'per1000') return v.toFixed(1) + '‰';
    if (u === 't') return v.toFixed(1) + ' 吨';
    if (u === 'idx') return v.toFixed(1);
    return '' + v;
  }
  function valYear(pair) { return pair ? pair[0] : null; }
  function valNum(pair) { return pair ? pair[1] : null; }
  function cell(pair, key) {
    if (!pair || pair[1] === null || pair[1] === undefined) return '<span class="miss">暂无可用观测数据</span>';
    return fmtVal(key, pair[1]) + ' <span class="yr">(' + pair[0] + ')</span>';
  }
  window.MRD_FMT = { fmtVal: fmtVal, cell: cell };

  function byId(id) { return document.getElementById(id); }
  function country(code) {
    for (var i = 0; i < COUNTRIES.length; i++) if (COUNTRIES[i].code === code) return COUNTRIES[i];
    return null;
  }

  /* ---------- 首页图表 ---------- */
  var wp = byId('chart-world-pop');
  if (wp && SERIES.WLD) {
    MRD.lineChart(wp, [{ label: '世界总人口', color: '#B94736', points: SERIES.WLD.pop }], { unit: 'people' });
  }
  var gt = byId('chart-gdp-top');
  if (gt) {
    var rows = COUNTRIES.slice().sort(function (a, b) { return (b.v.gdp[1] || 0) - (a.v.gdp[1] || 0); }).slice(0, 10)
      .map(function (c) { return { label: c.name, value: c.v.gdp[1], color: '#172B3A' }; });
    MRD.barChart(gt, rows, { unit: 'usd' });
  }

  /* ---------- 国家页趋势图 ---------- */
  document.querySelectorAll('[data-trend]').forEach(function (mount) {
    var code = mount.getAttribute('data-trend');
    var s = SERIES[code];
    if (!s) return;
    var unit = mount.getAttribute('data-unit') || 'people';
    var key = mount.getAttribute('data-key') || 'pop';
    var label = mount.getAttribute('data-label') || '';
    var color = mount.getAttribute('data-color') || '#B94736';
    MRD.lineChart(mount, [{ label: label, color: color, points: s[key] }], { unit: unit });
  });

  /* ---------- 指标页条形图 ---------- */
  document.querySelectorAll('[data-rank]').forEach(function (mount) {
    var key = mount.getAttribute('data-rank');
    var rows = COUNTRIES.filter(function (c) { return c.v[key] && c.v[key][1] !== null; })
      .sort(function (a, b) { return b.v[key][1] - a.v[key][1]; }).slice(0, 10)
      .map(function (c, i) { return { label: (i + 1) + '. ' + c.name, value: c.v[key][1], color: i === 0 ? '#B94736' : '#65877B' }; });
    MRD.barChart(mount, rows, { unit: IND[key].unit });
  });

  /* ---------- 国家索引：搜索 + 排序 ---------- */
  var ctbody = byId('ctbody');
  if (ctbody) {
    var search = byId('csearch');
    if (search) search.addEventListener('input', function () {
      var q = search.value.trim().toLowerCase();
      Array.prototype.forEach.call(ctbody.rows, function (r) {
        r.style.display = r.textContent.toLowerCase().indexOf(q) >= 0 ? '' : 'none';
      });
    });
    document.querySelectorAll('th[data-sort]').forEach(function (th) {
      th.style.cursor = 'pointer';
      th.addEventListener('click', function () {
        var idx = +th.getAttribute('data-sort'), asc = th.getAttribute('data-asc') !== '1';
        th.setAttribute('data-asc', asc ? '1' : '0');
        var rows = Array.prototype.slice.call(ctbody.rows);
        rows.sort(function (a, b) {
          var x = parseFloat(a.cells[idx].getAttribute('data-v')), y = parseFloat(b.cells[idx].getAttribute('data-v'));
          if (isNaN(x) && isNaN(y)) return 0; if (isNaN(x)) return 1; if (isNaN(y)) return -1;
          return asc ? x - y : y - x;
        });
        rows.forEach(function (r) { ctbody.appendChild(r); });
      });
    });
  }

  /* ---------- 对比工具 ---------- */
  var cmpA = byId('cmp-a'), cmpB = byId('cmp-b'), cmpC = byId('cmp-c'), cmpInd = byId('cmp-ind');
  if (cmpA && cmpInd) {
    var cmpKeys = ['pop', 'gdp', 'gdppc', 'life', 'urban', 'co2', 'net'];
    COUNTRIES.forEach(function (c) {
      [cmpA, cmpB, cmpC].forEach(function (sel) {
        var o = document.createElement('option'); o.value = c.code; o.textContent = c.name; sel.appendChild(o);
      });
    });
    cmpKeys.forEach(function (k) {
      var o = document.createElement('option'); o.value = k; o.textContent = IND[k].name; cmpInd.appendChild(o);
    });
    cmpA.value = 'CHN'; cmpB.value = 'USA'; cmpC.value = ''; cmpInd.value = 'gdp';
    function renderCmp() {
      var codes = [cmpA.value, cmpB.value, cmpC.value].filter(Boolean);
      var key = cmpInd.value;
      var colors = ['#B94736', '#172B3A', '#65877B'];
      var html = '<table><tr><th>国家</th><th class="r">' + IND[key].name + '（最新观测）</th><th>年份</th></tr>';
      codes.forEach(function (cd) {
        var c = country(cd);
        html += '<tr><td>' + c.name + '</td><td class="r">' + (fmtVal(key, c.v[key][1]) || '暂无可用观测数据') + '</td><td>' + (c.v[key][0] || '—') + '</td></tr>';
      });
      html += '</table>';
      byId('cmp-table').innerHTML = html;
      /* 趋势：只用共同年份（commonYears），两国都有序列才画 */
      var mount = byId('cmp-chart'); mount.innerHTML = '';
      var withSeries = codes.filter(function (cd) { return SERIES[cd] && SERIES[cd][key]; });
      if (withSeries.length >= 2) {
        var sets = withSeries.map(function (cd) { return SERIES[cd][key]; });
        var common = sets[0].map(function (p) { return p[0]; }).filter(function (y) {
          return sets.every(function (s) { return s.some(function (p) { return p[0] === y && p[1] !== null; }); });
        });
        var series = withSeries.map(function (cd, i) {
          return { label: country(cd).name, color: colors[i], points: SERIES[cd][key].filter(function (p) { return common.indexOf(p[0]) >= 0; }) };
        });
        MRD.lineChart(mount, series, { unit: IND[key].unit });
        byId('cmp-note').textContent = '趋势图只取两国共同年份 ' + (common.length ? common[0] + '–' + common[common.length - 1] : '') + ' 绘制（commonYears），最新值各自标注年份，不混年比。';
      } else {
        byId('cmp-note').textContent = '所选国家暂无十年序列，趋势图略；上表最新观测值可比（年份各自标注）。深做 8 国（中、美、印、日、德、英、法、巴）带完整十年序列。';
      }
    }
    [cmpA, cmpB, cmpC, cmpInd].forEach(function (s) { s.addEventListener('change', renderCmp); });
    renderCmp();
  }

  /* ---------- CSV 导出（数据页） ---------- */
  var exp = byId('btn-csv');
  if (exp) exp.addEventListener('click', function () {
    var keys = ['pop', 'gdp', 'gdppc', 'life', 'urban', 'co2', 'net'];
    var head = ['国家', '代码'].concat(keys.map(function (k) { return IND[k].name; })).concat(keys.map(function (k) { return IND[k].name + '年份'; }));
    var lines = [head.join(',')];
    COUNTRIES.forEach(function (c) {
      var row = [c.name, c.code].concat(keys.map(function (k) { return c.v[k][1] === null ? '' : c.v[k][1]; }))
        .concat(keys.map(function (k) { return c.v[k][0] || ''; }));
      lines.push(row.join(','));
    });
    var blob = new Blob(['\ufeff' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = 'meridian-statistics.csv'; a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
  });
})();
