#!/usr/bin/env python3
"""Readability probe v2 for a configured research page directory.

v2 changes:
- sentences split ONLY on CN sentence enders (。！？；) — Prettier's physical
  line breaks no longer fake-shorten sentences (site-wide ranking口径统一).
- adds translationese (欧化中文) metrics distilled from 余光中《怎样改进英式中文》:
  de3 (≥3 的 in one sentence), weak verbs (作出/进行+abstract noun),
  及-connector, 蛇足 (之一/成功地), passive 被.
Rank-only triage; human review decides the final verdict.
"""
import re, sys, json, html
from pathlib import Path

if len(sys.argv) < 2:
    raise SystemExit('Usage: readability_probe.py <research-root> [output-json]')
ROOT = Path(sys.argv[1])
# long sentence thresholds in CJK chars (a readable CN sentence: <= ~40 chars)
LONG, VERY = 60, 90
# words containing 及 that are NOT the connector usage
JI_STOP = r'及时|及早|及格|涉及|普及|顾及|触及|危及|来不及|来得及|及物动词'

def prose_of(p: Path) -> str:
    h = p.read_text(encoding='utf-8', errors='ignore')
    # keep only body prose: drop script/style/head/table/code/math/figcaption-lite
    h = re.sub(r'<(script|style|head|table|pre|code|svg)[^>]*>.*?</\1>', ' ', h, flags=re.S)
    h = re.sub(r'<math[^>]*>.*?</math>', ' ', h, flags=re.S)
    h = re.sub(r'<figcaption[^>]*>.*?</figcaption>', ' ', h, flags=re.S)
    h = re.sub(r'<header.*?</header>|<nav.*?</nav>|<footer.*?</footer>', ' ', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h)
    h = html.unescape(h)
    h = re.sub(r'https?://\S+|\$[^$]{1,80}\$|\\\(.*?\\\)|\\\[.*?\\\]', ' ', h)
    h = re.sub(r'[A-Za-z0-9_\-./\\]{2,}(?=[^A-Za-z0-9]|$)', ' EN ', h)
    return h

def sentences(prose: str):
    # v2: split ONLY on sentence enders; line breaks are layout, not syntax
    parts = re.split(r'(?<=[。！？；])', prose)
    out = []
    for s in parts:
        s = re.sub(r'\s+', '', s)
        if len(s) >= 15:
            out.append(s)
    return out

def trans_flags(s: str):
    """translationese flags for one sentence (rank-only heuristics)."""
    de3 = s.count('的') >= 3                      # 的字连缀
    weak = bool(re.search(r'(作出|进行)', s))       # 弱动词
    sheep = bool(re.search(r'(之一|成功地)', s))    # 蛇足
    ji = '及' in re.sub(JI_STOP, '', s)            # 及-connector
    bei = s.count('被') >= 1                       # 被动
    return de3, weak, ji, sheep, bei

rows = []
for p in sorted(ROOT.glob('*/*/*/index.html')):
    sents = sentences(prose_of(p))
    if not sents:
        continue
    n = len(sents)
    lens = [len(s) for s in sents]
    med = sorted(lens)[n // 2]
    very = sum(1 for l in lens if l > VERY) / n
    lng = sum(1 for l in lens if l > LONG) / n
    # comma-chain density: sentences with >=5 CN commas/顿号
    chain = sum(1 for s in sents if len(re.findall(r'[，、：]', s)) >= 5) / n
    # translationese rates
    fl = [trans_flags(s) for s in sents]
    de3 = sum(1 for f in fl if f[0]) / n
    weak = sum(1 for f in fl if f[1]) / n
    ji = sum(1 for f in fl if f[2]) / n
    sheep = sum(1 for f in fl if f[3]) / n
    bei = sum(1 for f in fl if f[4]) / n
    score = round((lng * 0.45 + very * 0.35 + chain * 0.20) * 100, 1)
    trans = round((de3 * 0.35 + weak * 0.25 + ji * 0.15 + sheep * 0.15 + bei * 0.10) * 100, 1)
    worst = max(sents, key=len)
    worst_de = max(sents, key=lambda s: s.count('的'))
    rel = p.relative_to(ROOT).parent.as_posix()
    rows.append(dict(page=rel, n=n, med=med, long_pct=round(lng*100,1),
                     very_pct=round(very*100,1), chain_pct=round(chain*100,1),
                     de3_pct=round(de3*100,1), weak_pct=round(weak*100,1),
                     ji_pct=round(ji*100,1), sheep_pct=round(sheep*100,1),
                     bei_pct=round(bei*100,1),
                     score=score, trans=trans, worst=worst[:110],
                     worst_de=worst_de[:110]))

rows.sort(key=lambda r: -(r['score'] * 0.6 + r['trans'] * 0.4))
out = Path(sys.argv[2] if len(sys.argv) > 2 else '/tmp/readability.json')
out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"{'ranks':>6} {'score':>6} {'trans':>6} {'long%':>6} {'de3%':>5} {'weak%':>5} {'page'}")
for r in rows:
    rank = round(r['score'] * 0.6 + r['trans'] * 0.4, 1)
    print(f"{rank:>6} {r['score']:>6} {r['trans']:>6} {r['long_pct']:>6} "
          f"{r['de3_pct']:>5} {r['weak_pct']:>5} {r['page']}")
