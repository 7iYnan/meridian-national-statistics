#!/usr/bin/env python3
# 衡 · MERIDIAN 页面生成器：读 app/assets/data.js（全站唯一数据源），生成全部静态 HTML。
# 生成物为纯静态文件，运行时零构建。用：python3 tools/generate.py
import json, subprocess, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, 'app')

def load_data():
    src = open(os.path.join(APP, 'assets', 'data.js'), encoding='utf-8').read()
    js = src + '\n;console.log(JSON.stringify({IND:IND,WORLD:WORLD,REGIONS:REGIONS,COUNTRIES:COUNTRIES,SERIES:SERIES,DEEP:DEEP}));'
    tmp = '/tmp/_mrd_data_dump.js'
    open(tmp, 'w', encoding='utf-8').write(js)
    out = subprocess.run(['node', tmp], capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit('data.js 解析失败：' + out.stderr)
    return json.loads(out.stdout)

D = load_data()
IND, WORLD, REGIONS, COUNTRIES, DEEP = D['IND'], D['WORLD'], D['REGIONS'], D['COUNTRIES'], D['DEEP']
BYCODE = {c['code']: c for c in COUNTRIES}
UNITS = {'people': '人', 'usd': '美元', 'pct': '%', 'years': '岁', 'per1000': '每千人', 't': '吨', 'idx': '指数'}

def fmt(key, v):
    if v is None: return None
    u = IND[key]['unit']; a = abs(v)
    if u == 'people':
        if a >= 1e8: return f'{v/1e8:.2f} 亿人'
        if a >= 1e4: return f'{v/1e4:.1f} 万人'
        return f'{round(v)} 人'
    if u == 'usd':
        if a >= 1e12: return f'{v/1e12:.2f} 万亿美元'
        if a >= 1e8: return f'{v/1e8:.1f} 亿美元'
        return f'{round(v):,} 美元'
    if u == 'pct': return f'{v:.1f}%'
    if u == 'years': return f'{v:.1f} 岁'
    if u == 'per1000': return f'{v:.1f}‰'
    if u == 't': return f'{v:.1f} 吨'
    if u == 'idx': return f'{v:.1f}'
    return str(v)

def cell(pair, key):
    if not pair or pair[1] is None:
        return '<span class="miss">暂无可用观测数据</span>'
    return f'{fmt(key, pair[1])} <span class="yr">({pair[0]})</span>'

def raw(pair):
    return '' if not pair or pair[1] is None else repr(pair[1])

NAV = [('index.html', '总览'), ('countries.html', '国别'), ('indicators.html', '指标'), ('compare.html', '对勘'), ('data.html', '出处')]

def chrome(title, active, body, extra=''):
    nav = ''.join(f'<a href="{h}"{" class=on" if h == active else ""}>{t}</a>' for h, t in NAV)
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · 衡 MERIDIAN 世界统计图鉴</title>
<link rel="stylesheet" href="assets/site.css">
</head>
<body>
<div class="wrap">
<header class="masthead">
  <div class="dateline"><span>第 1 卷 · 2026 年 11 月刊</span><span>数据来源：世界银行 WDI（观测年份逐项标注）</span><span>纯静态 · 零网络请求</span></div>
  <h1>衡 <span class="dot">·</span> MERIDIAN</h1>
  <div class="sub">世 界 统 计 图 鉴 — THE WORLD, MEASURED.</div>
</header>
<nav class="main">{nav}</nav>
{body}
<footer>
  <div class="cols">
    <div><h4>关于本刊</h4>「衡 · MERIDIAN」是一本在线统计年鉴：20 国入索引、8 国深做，每个数字都标来源与观测年份。设计、文字与排版均为原创。</div>
    <div><h4>数据来源</h4>世界银行 World Development Indicators（CC BY 4.0），2026-11-28 经官方 API 拉取；全球与大洲数字用 WDI 聚合行。人口结构所需的联合国 WPP 五岁组数据本版未能取得，年龄结构以 WDI 三段占比呈现。</div>
    <div><h4>纪律</h4>不估算、不插值、不以 0 补空、不以旧充新；年份不一致分别标注；缺失即明示「暂无可用观测数据」。详见<a href="data.html">出处页</a>。</div>
  </div>
</footer>
</div>
<script src="assets/data.js"></script>
<script src="assets/charts.js"></script>
<script src="assets/app.js"></script>
{extra}
</body>
</html>
'''

def w(name, html):
    open(os.path.join(APP, name), 'w', encoding='utf-8').write(html)
    print('wrote', name)

# ---------------- 首页 ----------------
def page_index():
    cells = [('世界人口', 'pop'), ('全球 GDP', 'gdp'), ('人均 GDP', 'gdppc'), ('预期寿命', 'life'), ('城镇化率', 'urban'), ('人均 CO₂ 排放', 'co2')]
    band = ''.join(f'<div class="cell"><div class="k">{n}</div><div class="v">{fmt(k, WORLD[k][1])}</div><div class="y">{WORLD[k][0]} 年 · 世界银行 WDI 世界聚合</div></div>' for n, k in cells)
    regrows = ''.join(f'<tr><td>{r["name"]}</td><td class="r" data-v="{r["pop"][1]}">{fmt("pop", r["pop"][1])}</td><td class="r" data-v="{r["gdp"][1]}">{fmt("gdp", r["gdp"][1])}</td></tr>' for r in REGIONS)
    deep = [c for c in COUNTRIES if c['deep']]
    dcards = ''.join(f'<div class="card"><div class="k">{c["region"]} · {c["en"]}</div><div class="v" style="font-size:21px"><a href="country-{c["code"].lower()}.html">{c["name"]}</a></div><div class="y">人口 {fmt("pop", c["v"]["pop"][1])}（{c["v"]["pop"][0]}）<br>GDP {fmt("gdp", c["v"]["gdp"][1])}（{c["v"]["gdp"][0]}）</div></div>' for c in deep)
    inds = [('population', 'pop'), ('gdp', 'gdp'), ('life-expectancy', 'life'), ('urbanization', 'urban'), ('co2', 'co2'), ('internet', 'net')]
    ilinks = ''.join(f'<div class="card"><div class="k">指标</div><div class="v" style="font-size:19px"><a href="indicator-{s}.html">{IND[k]["name"]}</a></div><div class="y">{IND[k]["def"]}</div></div>' for s, k in inds)
    body = f'''
<p class="kicker">总览 · OVERVIEW</p>
<p class="lede">查一个国家的统计，不该在五家机构的网站之间来回跳。本刊把 20 个国家的人口、经济、社会、教育与健康数字收进一本年鉴：每个数都带着它的来源与观测年份，缺了就明说缺了，绝不拿估算填版面。深做的 8 个国家另有十年趋势与分领域细表；两国之间，还可以在<a href="compare.html">对勘页</a>同指标、同年份地比一比。</p>
<h2 class="sec">全球头条数字 <span class="more">每卡独立标注年份</span></h2>
<div class="band">{band}</div>
<h2 class="sec">世界总览 · 七大洲（2023） <a class="more" href="countries.html">看 20 国索引 →</a></h2>
<div class="tblwrap"><table><tr><th>地区</th><th class="r">人口</th><th class="r">GDP（现价美元）</th></tr>{regrows}</table></div>
<p class="src">来源：世界银行 WDI 区域聚合行（2023 年观测），非各国手工加总。</p>
<div class="grid2">
  <div class="chart"><div class="ct">世界人口十年曲线（2014–2023）</div><div id="chart-world-pop"></div><div class="cs">来源：世界银行 WDI，SP.POP.TOTL，世界聚合行。</div></div>
  <div class="chart"><div class="ct">GDP 前十国家（最新观测）</div><div id="chart-gdp-top"></div><div class="cs">来源：世界银行 WDI，NY.GDP.MKTP.CD，各国最新观测值（年份见索引页）。</div></div>
</div>
<h2 class="sec">深做八国 <a class="more" href="countries.html">全部 20 国 →</a></h2>
<div class="cards">{dcards}</div>
<h2 class="sec">六大指标 <a class="more" href="indicators.html">指标总览 →</a></h2>
<div class="cards" style="grid-template-columns:repeat(3,1fr)">{ilinks}</div>
'''
    w('index.html', chrome('总览', 'index.html', body))

# ---------------- 国家索引 ----------------
def page_countries():
    rows = ''
    for c in COUNTRIES:
        v = c['v']
        name = f'<a href="country-{c["code"].lower()}.html">{c["name"]}</a>' if c['deep'] else c['name']
        rows += (f'<tr><td>{name} <span class="yr">{c["en"]}</span></td><td>{c["region"]}</td>'
                 f'<td class="r" data-v="{raw(v["pop"])}">{cell(v["pop"], "pop")}</td>'
                 f'<td class="r" data-v="{raw(v["gdp"])}">{cell(v["gdp"], "gdp")}</td>'
                 f'<td class="r" data-v="{raw(v["gdppc"])}">{cell(v["gdppc"], "gdppc")}</td>'
                 f'<td class="r" data-v="{raw(v["life"])}">{cell(v["life"], "life")}</td>'
                 f'<td class="r" data-v="{raw(v["urban"])}">{cell(v["urban"], "urban")}</td></tr>')
    body = f'''
<p class="kicker">国别 · COUNTRIES</p>
<h2 class="sec">国家索引 · 20 国</h2>
<p class="note">入选门槛：人口、GDP、人均 GDP、预期寿命、城镇化率、人均 CO₂、互联网普及率七项核心指标全部有真实观测值（字段完整断言）。点带下划线的国家名进深做页（十年趋势 + 五大领域细表）；点表头可排序。</p>
<div class="tools"><input type="search" id="csearch" placeholder="搜索国家（中文 / 英文）…" size="28"></div>
<div class="tblwrap"><table>
<thead><tr><th>国家</th><th>地区</th><th class="r" data-sort="2">总人口 ⇅</th><th class="r" data-sort="3">GDP ⇅</th><th class="r" data-sort="4">人均 GDP ⇅</th><th class="r" data-sort="5">预期寿命 ⇅</th><th class="r" data-sort="6">城镇化率 ⇅</th></tr></thead>
<tbody id="ctbody">{rows}</tbody></table></div>
<p class="src">来源：世界银行 WDI，各指标最新观测值，年份标于数值后。深做 8 国：中国、美国、印度、日本、德国、英国、法国、巴西。</p>
'''
    w('countries.html', chrome('国家索引', 'countries.html', body))

# ---------------- 国家详情页 ----------------
DOMAINS = [
    ('人口', 'pop', ['pop', 'popg', 'birth', 'urban']),
    ('经济', 'eco', ['gdp', 'gdppc', 'gdpg', 'cpi']),
    ('社会', 'soc', ['unemp', 'labor', 'urban', 'gini', 'pov']),
    ('教育', 'edu', ['prim', 'sec', 'ter', 'lit']),
    ('健康', 'hea', ['life', 'imr', 'health']),
]
def country_val(c, domkey, k):
    if domkey == 'pop' and k == 'pop': return c['v']['pop']
    if domkey == 'eco' and k in ('gdp', 'gdppc'): return c['v'][k]
    if domkey == 'hea' and k == 'life': return c['v']['life']
    if domkey == 'soc' and k == 'urban': return c['v']['urban']
    d = DEEP[c['code']].get(domkey, {})
    return d.get(k)

def page_country(c):
    code = c['code']; v = c['v']; deep = DEEP[code]
    cardkeys = [('pop', True), ('gdp', True), ('gdppc', False), ('life', False), ('urban', False), ('co2', False), ('net', False)]
    cards = ''
    for k, hot in cardkeys:
        p = v[k]
        cards += f'<div class="card{" hot" if hot else ""}"><div class="k">{IND[k]["name"]}</div><div class="v">{fmt(k, p[1]) if p and p[1] is not None else "—"}</div><div class="y">{p[0]} 年 · {IND[k]["code"]}</div></div>'
    age = deep['age']
    agebar = (f'<div class="agebar"><div class="a0" style="width:{age["age014"][1]}%">0–14 岁 {age["age014"][1]:.1f}%</div>'
              f'<div class="a1" style="width:{age["age1564"][1]}%">15–64 岁 {age["age1564"][1]:.1f}%</div>'
              f'<div class="a2" style="width:{age["age65"][1]}%">65 岁+ {age["age65"][1]:.1f}%</div></div>')
    tables = ''
    used_codes = []
    for dname, dkey, keys in DOMAINS:
        rows = ''
        for k in keys:
            p = country_val(c, dkey, k)
            used_codes.append(IND[k]['code'])
            rows += f'<tr><td>{IND[k]["name"]}</td><td class="r">{fmt(k, p[1]) if p and p[1] is not None else "<span class=miss>暂无可用观测数据</span>"}</td><td>{p[0] if p else "—"}</td><td class="yr">{IND[k]["code"]}</td></tr>'
        tables += f'<h3 class="blk">{dname}</h3><div class="tblwrap"><table><tr><th>指标</th><th class="r">数值</th><th>年份</th><th>WDI 代码</th></tr>{rows}</table></div>'
    body = f'''
<p class="kicker">国别 · {c["en"].upper()}（{code}）</p>
<h2 class="sec">{c["name"]} <span class="more">{c["region"]} · 深做国家页</span></h2>
<div class="cards">{cards}</div>
<div class="grid2">
  <div class="chart"><div class="ct">总人口十年趋势（2014–2023）</div><div data-trend="{code}" data-key="pop" data-unit="people" data-label="{c["name"]}总人口"></div><div class="cs">来源：世界银行 WDI，SP.POP.TOTL。</div></div>
  <div class="chart"><div class="ct">GDP 十年趋势（2014–2023，现价美元）</div><div data-trend="{code}" data-key="gdp" data-unit="usd" data-label="{c["name"]} GDP" data-color="#172B3A"></div><div class="cs">来源：世界银行 WDI，NY.GDP.MKTP.CD。</div></div>
</div>
<h3 class="blk">年龄结构（{age["age014"][0]} 年，三段占比）</h3>
{agebar}
<p class="src">来源：世界银行 WDI（SP.POP.0014.TO.ZS / SP.POP.1564.TO.ZS / SP.POP.65UP.TO.ZS）。人口金字塔所需的五岁年龄组数据出自联合国 WPP，本版未能取得，故以三段结构条呈现，不拼凑金字塔。</p>
{tables}
<p class="src" style="margin-top:14px">本页数据来源：世界银行 World Development Indicators，2026-11-28 拉取；指标代码见各表。基尼与贫困率的调查年份因国而异，已逐项标注；主要 GDP 数字已与 IMF WEO 公布值交叉核对（仅核对，未混用其数据）。</p>
'''
    w(f'country-{code.lower()}.html', chrome(c['name'], 'countries.html', body))

# ---------------- 指标页 ----------------
INDPAGES = [('population', 'pop'), ('gdp', 'gdp'), ('life-expectancy', 'life'), ('urbanization', 'urban'), ('co2', 'co2'), ('internet', 'net')]
def page_indicators():
    cards = ''
    for slug, k in INDPAGES:
        top = max((c for c in COUNTRIES if c['v'][k][1] is not None), key=lambda c: c['v'][k][1])
        cards += f'<div class="card"><div class="k">指标 · {IND[k]["code"]}</div><div class="v" style="font-size:20px"><a href="indicator-{slug}.html">{IND[k]["name"]}</a></div><div class="y">{IND[k]["def"]}<br>20 国之首：{top["name"]} {fmt(k, top["v"][k][1])}（{top["v"][k][0]}）</div></div>'
    body = f'''
<p class="kicker">指标 · INDICATORS</p>
<h2 class="sec">指标总览 · 六大指标</h2>
<p class="note">每个指标一页：20 国同口径排名（各行标观测年份）、前十条形图与口径说明。排名只在同一指标内进行，不同指标数值不可直接相比。</p>
<div class="cards" style="grid-template-columns:repeat(2,1fr)">{cards}</div>
'''
    w('indicators.html', chrome('指标总览', 'indicators.html', body))

def page_indicator(slug, k):
    rows_sorted = sorted(COUNTRIES, key=lambda c: -(c['v'][k][1] or -1))
    rows = ''
    for i, c in enumerate(rows_sorted, 1):
        p = c['v'][k]
        rows += f'<tr><td>{i}</td><td>{c["name"]}</td><td class="r">{fmt(k, p[1]) if p[1] is not None else "<span class=miss>暂无可用观测数据</span>"}</td><td>{p[0]}</td></tr>'
    body = f'''
<p class="kicker">指标 · INDICATOR</p>
<h2 class="sec">{IND[k]["name"]} <span class="more"><a href="indicators.html">← 指标总览</a></span></h2>
<p class="lede" style="font-size:15px">{IND[k]["def"]}</p>
<div class="chart"><div class="ct">前十名</div><div data-rank="{k}"></div><div class="cs">来源：世界银行 WDI，{IND[k]["code"]}，各国最新观测值。</div></div>
<div class="tblwrap"><table><tr><th>排名</th><th>国家</th><th class="r">数值</th><th>观测年份</th></tr>{rows}</table></div>
<h3 class="blk">口径说明</h3>
<p class="note">指标：{IND[k]["name"]}。WDI 代码：{IND[k]["code"]}。单位：{UNITS[IND[k]['unit']]}。来源机构：世界银行 World Development Indicators（2026-11-28 拉取）。各国年份可能不同，已逐行标注，不把混年最新值包装成同年排名。</p>
'''
    w(f'indicator-{slug}.html', chrome(IND[k]['name'], 'indicators.html', body))

# ---------------- 对比页 ----------------
def page_compare():
    body = '''
<p class="kicker">对勘 · COMPARE</p>
<h2 class="sec">国家对勘</h2>
<p class="note">一次只比一个指标、2–3 个国家：上表是各国最新观测值（年份各自标注）；趋势图只取共同年份（commonYears）绘制，不混年比。预置中国 vs 美国，可任意改选。</p>
<div class="tools">
  <label>国家甲 <select id="cmp-a"></select></label>
  <label>国家乙 <select id="cmp-b"></select></label>
  <label>国家丙（可空） <select id="cmp-c"><option value="">—</option></select></label>
  <label>指标 <select id="cmp-ind"></select></label>
</div>
<div id="cmp-table"></div>
<div class="chart"><div class="ct">共同年份趋势</div><div id="cmp-chart"></div><div class="cs" id="cmp-note"></div></div>
<p class="src">数据：世界银行 WDI；十年序列覆盖深做 8 国（中、美、印、日、德、英、法、巴），其余国家只有最新观测值入表。</p>
'''
    w('compare.html', chrome('国家对勘', 'compare.html', body))

# ---------------- 数据与来源页 ----------------
def page_data():
    body = '''
<p class="kicker">出处 · DATA &amp; METHOD</p>
<h2 class="sec">数据与来源</h2>
<h3 class="blk">数据集清单</h3>
<div class="tblwrap"><table><tr><th>数据集</th><th>机构</th><th>本刊用法</th><th>许可</th></tr>
<tr><td>World Development Indicators（WDI）</td><td>世界银行</td><td>全部指标与十年序列、世界与大洲聚合行；2026-11-28 经官方 API 拉取</td><td>CC BY 4.0</td></tr>
<tr><td>World Population Prospects 2024（WPP）</td><td>联合国人口司</td><td>原定用于五岁年龄组人口金字塔；本版未能取得其数据文件，故未采用、未拼凑，年龄结构改用 WDI 三段占比</td><td>—</td></tr>
<tr><td>World Economic Outlook（WEO）</td><td>国际货币基金组织</td><td>仅用于对主要 GDP 数字做交叉核对，不引入其数据、不拼序列</td><td>—</td></tr></table></div>
<h3 class="blk">方法</h3>
<p class="note">每个数字以 [观测年份, 数值] 成对保存，页面逐项标注年份；每条序列只有一个主来源。全球头条与大洲总览直接采用 WDI 的世界/区域聚合行，不做手工加总。国家索引的入选门槛是七项核心指标全部有真实观测值（字段完整断言）；深做 8 国另有十年序列与五大领域细表。国家页与指标页全部由同一份数据文件（assets/data.js）生成与驱动，不存在第二份口径。</p>
<h3 class="blk">缺失与红线</h3>
<p class="note">六禁令：不用 AI 估算、不插值、不以 0 补空、不以旧数据冒充最新、年份不一致分别标注、单位不同禁止比较。另有三条红线：数据发布年份不等于观测年份，页面只标观测年份；WDI 与 WPP 的人口序列不得无说明拼接；排名必须同时标明年份、单位与口径。缺失项一律明示「暂无可用观测数据」——例如中国的中学入学率、高收入国家的成人识字率，WDI 中确无近年观测，本刊照实留空标注。</p>
<h3 class="blk">导出</h3>
<p class="note">20 国核心指标表可导出为 CSV（UTF-8 带 BOM，Excel 可直接打开），含数值与年份两套列。</p>
<p><button class="btn" id="btn-csv">导出 CSV（20 国核心指标）</button></p>
'''
    w('data.html', chrome('数据与来源', 'data.html', body))

page_index()
page_countries()
for c in COUNTRIES:
    if c['deep']: page_country(c)
page_indicators()
for slug, k in INDPAGES: page_indicator(slug, k)
page_compare()
page_data()
print('pages done')
