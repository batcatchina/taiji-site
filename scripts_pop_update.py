# -*- coding: utf-8 -*-
"""人口周期模型 K层登记 + assets.html + llms.txt + sitemap.xml 同步"""
import json, re, io, sys

ROOT = '/root/workspace/taiji-site-work'

SUMMARY = ("用户以国家统计局 1949-2022 出生序列为基础自建 Excel 模型（2023 年起按总和生育率 1.0 推算），"
           "并授权「做吧，做好了，去推广一波」（2026-12-08）。模型给出两条曲线：出生曲线（升学竞争分母）与死亡曲线（老龄化浪）。"
           "上线形态为双入口：/pop/ 查询页面向家长（滑杆选出生年份，直读同届人数与相对峰值百分比），"
           "/pop/api/cohort.json 数据集面向 AI（带 usage/assumptions/sources/boundaries 四件套，可被 agent 直接调用核验）。"
           "诚实边界：只给竞争分母，不给录取概率——分母缩小不自动等于竞争变小，名额那一半不在模型内。")

SECTIONS = [
 {"anchor":"pop-fenmu","title":"竞争分母：同届人数是升学的底坐标",
  "gist":"给定出生年份 y：中考在 y+15、高考在 y+18、本科毕业在 y+22，竞争分母即同届出生人数。关键读数：1963 年 2934 万为历史峰值；2016 年 1786 万是二孩堆积的最后高峰；2022 年 956 万，较 2016 年缩水 46%；按总和生育率 1.0 推算，2030 年出生 729 万（较峰值 -59%），2049 年谷底 461 万。注意：分母缩小不自动等于竞争变小——竞争强度取决于分母与优质名额的比值，本模型只负责分母这一半。",
  "terms":["竞争分母","同届人数","1963","2934万","2016","1786万","2022","956万","2030","729万","2049","461万","中考","高考"]},
 {"anchor":"pop-death-wave","title":"老龄化浪：死亡潮与出生谷相向而行",
  "gist":"死亡推算=78 年前出生人口。1949-1957 与 1962-1975 两段出生高峰将在 2027-2053 年间陆续进入终局：2041 年前后死亡数达峰 2934 万（1963 年队列），2050 年总人口模型推算降至约 10.9 亿。人口结构从金字塔转向倒金字塔，这是比出生谷更早兑现的确定性。",
  "terms":["死亡推算","寿命78","2041","2934万","1963队列","2050","10.9亿","倒金字塔","老龄化"]},
 {"anchor":"pop-usage","title":"人与 AI 怎么用：一份模型，两种入口",
  "gist":"家长用查询页 taiji.zheng-he.top/pop/：滑杆选出生年份，直接读同届人数与相对峰值百分比——家长要的是确定性；AI 用数据集 /pop/api/cohort.json：带 usage/assumptions/sources/boundaries 四件套的 JSON，agent 可直接调用核验。同一份数据，人要直觉、机器要可验证——这是 K 层「被调用即存在」的双入口落法。",
  "terms":["查询页","/pop/","cohort.json","AI调用","数据集","usage","assumptions","sources","boundaries","双入口"]},
 {"anchor":"pop-boundary","title":"诚实边界：只给分母，不给概率",
  "gist":"本模型不含招生名额、政策变量与地域差异，不构成录取概率预测；2023 年起出生数为模型推算（总和生育率 1.0、寿命 78、初育 27、性别比分母 2.06），引用须注明假设。竞争强度=分母÷名额，名额那一半不在本模型内——把这两件事分开，是本条目与一切「升学焦虑营销」的区别。",
  "terms":["诚实边界","录取概率","招生名额","生育率1.0","初育27","性别比2.06","模型推算","升学焦虑"]},
]

TAGS = ["人口周期","升学竞争","竞争分母","老龄化","出生人口","死亡潮","AI调用","数据集","查询页","人生跃迁","决策记录","K层"]
ENTITIES = ["国家统计局","taiji.zheng-he.top","人生跃迁"]

RELATIONS = [
 {"rel":"落点","target":"kpub-taiji-site","note":"已上线 /pop/ 查询页与 /pop/api/cohort.json 数据集"},
 {"rel":"应用","target":"kpub-hardcore-K","note":"一份模型两种入口：人读查询页 + AI 可调用 JSON，是「被调用即存在」的实例"},
]

SOURCE = {"kind":"decision","ref":"用户设计人口模型 Excel 并授权「做吧，做好了，去推广一波」（2026-12-08）","access":"public_web","origin":"user"}

BOUNDARIES = {
 "not_for":["**不构成录取概率预测**——本模型只给竞争分母（同届出生人数），不含招生名额、政策变量与地域差异",
            "**不用于个体升学决策**——具体到某个孩子，竞争强度还取决于所在省份、目标校与赛道选择"],
 "weak_at":["**2023 年及以后的出生数为模型推算**——按总和生育率 1.0 假设，实际生育率变化会使推算整体平移",
            "**1944-1948 为估算值**——统计局序列自 1949 年始"],
 "requires_human":["**模型参数（生育率、寿命、初育年龄、性别比）的调整须由人决定**——参数变则全部推算变",
                   "**是否将分母数据用于实际择校，须由家长结合名额端信息自行判断"],
 "verify":["1949-2022 出生人口可对照国家统计局历年公报与人口抽样调查",
           "死亡推算逻辑（=78 年前出生人口）可对照人口学标准队列存活法"],
}

entry = {
 "id": "kpub-population-cycle-model",
 "layer": "K_pub",
 "kind": "knowledge",
 "title": "人口周期模型 · 升学竞争推演（2026-12-08 决策记录）",
 "summary": SUMMARY,
 "tags": TAGS,
 "entities": ENTITIES,
 "sections": SECTIONS,
 "relations": RELATIONS,
 "source": SOURCE,
 "updated": "2026-12-08",
 "status": "live",
 "valid_until": "2027-03-01",
 "review_cadence": "每年（国家统计局公布上一年出生人口后复核）",
 "boundaries": BOUNDARIES,
 "file": "pop/api/cohort.json",
 "inbound": [],
}

# ---------- 1. k/index.json ----------
p = f'{ROOT}/k/index.json'
d = json.load(open(p))
ids = [e['id'] for e in d['pub']]
assert 'kpub-population-cycle-model' not in ids, 'entry already exists'
# insert sorted
pos = next(i for i,e in enumerate(d['pub']) if e['id'] > entry['id'])
d['pub'].insert(pos, entry)
d['counts']['K_pub'] = len([e for e in d['pub'] if e['layer']=='K_pub'])
d['counts']['sections'] += len(SECTIONS)
kk = d['kinds']['knowledge']
if entry['id'] not in kk:
    kk.append(entry['id']); kk.sort()
for t in TAGS:
    d['tags'].setdefault(t, [])
    if entry['id'] not in d['tags'][t]:
        d['tags'][t].append(entry['id'])
d['tags'] = dict(sorted(d['tags'].items()))
for t in ENTITIES:
    d['entities'].setdefault(t, [])
    if entry['id'] not in d['entities'][t]:
        d['entities'][t].append(entry['id'])
d['entities'] = dict(sorted(d['entities'].items()))
d['freshness'][entry['id']] = {"declared": True, "state": "有效", "valid_until": "2027-03-01", "days_left": 83}
for rel in RELATIONS:
    d['reverse_relations'].setdefault(rel['target'], [])
    d['reverse_relations'][rel['target']].append({"id": entry['id'], "rel": rel['rel'], "note": rel['note']})
json.dump(d, open(p,'w'), ensure_ascii=False, indent=1)
print('k/index.json updated: K_pub =', d['counts']['K_pub'], 'sections =', d['counts']['sections'])

# ---------- 2. assets.html (ASSETS array) ----------
p = f'{ROOT}/assets.html'
html = open(p, encoding='utf-8').read()
assert 'kpub-population-cycle-model' not in html, 'assets already updated'
a = {
 "id": entry['id'], "layer": "K_pub", "kind": "knowledge", "title": entry['title'],
 "summary": SUMMARY, "tags": TAGS,
 "sections": [[s['anchor'], s['title'], s['gist']] for s in SECTIONS],
 "relations": RELATIONS, "source": SOURCE,
 "price": None, "status": "live", "updated": "2026-12-08", "file": "pop/api/cohort.json",
}
m = re.search(r'const ASSETS = (\[.*?\]);\n', html, re.S)
arr = json.loads(m.group(1))
pos = next(i for i,e in enumerate(arr) if e['id'] > a['id'])
arr.insert(pos, a)
new_js = 'const ASSETS = ' + json.dumps(arr, ensure_ascii=False) + ';\n'
html = html[:m.start()] + new_js + html[m.end():]
open(p, 'w', encoding='utf-8').write(html)
print('assets.html updated: ASSETS len =', len(arr))

# ---------- 3. llms.txt ----------
p = f'{ROOT}/llms.txt'
txt = open(p, encoding='utf-8').read()
assert 'kpub-population-cycle-model' not in txt and '人口周期模型' not in txt, 'llms already updated'
lines = [f"- **{entry['title']}** — {SUMMARY}",
         "  标签：" + ", ".join(TAGS)]
for s in SECTIONS:
    lines.append(f"  - §{s['anchor']} {s['title']}：{s['gist']}")
block = "\n".join(lines) + "\n"
anchor = "- **《道德经》关道版 · 第一章：道可道也，非恒道也**"
i = txt.index(anchor)
txt = txt[:i] + block + txt[i:]
open(p, 'w', encoding='utf-8').write(txt)
print('llms.txt updated')

# ---------- 4. sitemap.xml ----------
p = f'{ROOT}/sitemap.xml'
sm = open(p, encoding='utf-8').read()
assert '/pop/' not in sm, 'sitemap already updated'
block = """  <!-- 人口周期模型：查询页 + AI 数据集 -->
  <url>
    <loc>https://taiji.zheng-he.top/pop/</loc>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://taiji.zheng-he.top/pop/api/cohort.json</loc>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
  </url>

</urlset>"""
sm = sm.replace("</urlset>", block)
open(p, 'w', encoding='utf-8').write(sm)
print('sitemap.xml updated')
