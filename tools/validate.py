#!/usr/bin/env python3
# 数据断言（只校验、不生成任何数据行）：读 app/assets/data.js，断言结构与完整性。
# 用：python3 tools/validate.py —— 全过输出 OK，任一失败以非零码退出并指出条目。
import json, subprocess, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'app', 'assets', 'data.js'), encoding='utf-8').read()
js = src + '\n;console.log(JSON.stringify({COUNTRIES:COUNTRIES,SERIES:SERIES,DEEP:DEEP,WORLD:WORLD}));'
open('/tmp/_mrd_validate.js', 'w', encoding='utf-8').write(js)
out = subprocess.run(['node', '/tmp/_mrd_validate.js'], capture_output=True, text=True)
if out.returncode != 0:
    sys.exit('data.js 解析失败：' + out.stderr)
D = json.loads(out.stdout)
CORE = ['pop', 'gdp', 'gdppc', 'life', 'urban', 'co2', 'net']
fails = []

assert len(D['COUNTRIES']) == 20, f"索引国家数应为 20，实际 {len(D['COUNTRIES'])}"
for c in D['COUNTRIES']:
    for k in CORE:
        p = c['v'].get(k)
        if not p or p[1] is None or not (1990 <= p[0] <= 2024):
            fails.append(f"{c['code']}.{k} 核心字段缺失或年份异常：{p}")
deep = [c['code'] for c in D['COUNTRIES'] if c['deep']]
assert len(deep) == 8, f'深做国家应为 8，实际 {len(deep)}'
for code in deep:
    for k in ('pop', 'gdp'):
        pts = D['SERIES'][code][k]
        years = [p[0] for p in pts]
        if years != list(range(2014, 2024)) or any(p[1] is None for p in pts):
            fails.append(f'{code}.{k} 十年序列不完整：{years}')
    age = D['DEEP'][code]['age']
    s = age['age014'][1] + age['age1564'][1] + age['age65'][1]
    if abs(s - 100) > 0.6:
        fails.append(f'{code} 年龄三段占比和为 {s}，偏离 100 过大')
for k, p in D['WORLD'].items():
    if not p or p[1] is None:
        fails.append(f'WORLD.{k} 缺失')

if fails:
    print('FAIL:'); [print(' -', f) for f in fails]; sys.exit(1)
print(f"OK：20 国核心字段全量断言通过；8 国十年序列完整；年龄结构占比自洽；全球头条 {len(D['WORLD'])} 项齐备。")
