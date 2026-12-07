import random, html, asyncio, sys
sys.path.insert(0, '/home/claude/mocks')
from mockdata import MOCKS
from playwright.async_api import async_playwright

E = html.escape
CSS = """
@page { size: A4; margin: 18mm 18mm 20mm 18mm; }
body { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 10.5pt; color: #111; line-height: 1.4; }
h1 { font-size: 20pt; margin: 0 0 4px; } h2 { font-size: 13pt; margin: 22px 0 8px; border-bottom: 1.5px solid #111; padding-bottom: 3px; }
h3 { font-size: 11pt; margin: 18px 0 6px; }
.cover { height: 240mm; display: flex; flex-direction: column; justify-content: center; }
.tag { display: inline-block; border: 1px solid #555; border-radius: 4px; padding: 2px 8px; font-size: 9pt; color: #333; }
.box { border: 1px solid #111; padding: 10px 14px; margin: 14px 0; }
.q { margin: 10px 0 12px; break-inside: avoid; }
.qn { font-weight: 700; display: inline-block; width: 26px; }
.topic { font-style: italic; }
.opts { margin: 4px 0 0 26px; }
.opt { margin: 2px 0; display: flex; gap: 8px; }
.cb { width: 11px; height: 11px; border: 1px solid #111; display: inline-block; margin-top: 3px; flex: none; }
.tf { margin-left: 26px; display: flex; gap: 22px; margin-top: 3px; }
.tbl { margin: 6px 0 4px 26px; border-collapse: collapse; font-size: 9.5pt; }
.tbl td, .tbl th { border: 1px solid #888; padding: 2px 8px; }
.ans { border: 1px solid #111; height: var(--h); margin: 6px 0 4px; }
.pb { break-before: page; }
.sol { color: #0b4d2e; } .ex { color: #333; font-size: 9.5pt; margin-left: 26px; }
.key td { width: 26px; padding: 2px 4px; border: 1px solid #999; text-align: center; font-size: 9.5pt; }
.small { font-size: 9pt; color: #444; }
"""
TERMS = """<ul>
<li>The exam lasts 90 minutes and there are at most 90 points to be earned. As a guideline, allocate approximately one minute per point.</li>
<li>The exam consists of three parts: Part A with single-choice questions (15 points), Part B with multiple-choice questions (42 points), Part C with open questions (33 points).</li>
<li>This is a closed-book exam. Only writing utensils, a non-electronic dictionary and a non-programmable calculator without graphing capabilities are permitted.</li>
<li>Write your answers to Part C in the boxes provided.</li>
</ul>"""

def table_html(text):
    lines = [l for l in text.split('\n') if l.strip().startswith('|')]
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in lines if not set(l.replace('|', '').strip()) <= set('-')]
    head, body = rows[0], rows[1:]
    return '<table class="tbl"><tr>' + ''.join(f'<th>{E(c)}</th>' for c in head) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{E(c)}</td>' for c in r) + '</tr>' for r in body) + '</table>'

def rich(text):
    if '|' in text and '---' in text:
        before, rest = text.split('\n\n', 1) if '\n\n' in text else ('', text)
        parts = rest.split('\n\n')
        out = f'<p>{E(before)}</p>' if before else ''
        for p in parts:
            out += table_html(p) if p.strip().startswith('|') else f'<p>{E(p)}</p>'
        return out
    return f'<p>{E(text)}</p>'

def stem_html(stem):
    if '\nTable:' in stem:
        q, t = stem.split('\nTable:', 1)
        lines = [l.strip() for l in t.strip().split('\n')]
        cap, rows = lines[0], lines[1:]
        trs = ''.join('<tr>' + ''.join(f'<td>{E(c.strip())}</td>' for c in [r.split(':')[0]] + r.split(':', 1)[1].split(',')) + '</tr>' for r in rows)
        return f'{E(q)}<div class="small" style="margin:4px 0 0 26px">Table: {E(cap)}</div><table class="tbl">{trs}</table>'
    return E(stem)

def shuffled(n, q):
    rnd = random.Random(1000 * n + hash(q[1]) % 997)
    opts = list(enumerate(q[2]))
    rnd.shuffle(opts)
    correct = [i for i, (orig, _) in enumerate(opts) if orig == 0][0]
    return [o for _, o in opts], 'abcd'[correct]

def build(n, M):
    title = f'Mock Exam {n}'
    ex = [f'<div class="cover"><div><span class="tag">Practice exam written by Claude for Lion · not an official exam</span></div><h1 style="margin-top:20px">Principles of Macroeconomics</h1><div style="font-size:15pt">{title} · Fall Semester 2026</div><div class="box"><b>Exam Terms and Conditions</b>{TERMS}<b>Part A:</b> one point per correct answer, one point deducted per incorrect answer, no answer = 0 points; the total of Part A cannot be negative. <b>Part B:</b> exactly one correct answer per question, 1.5 points each, no deduction for wrong answers.</div><p>Good luck!</p></div>']
    so = [f'<h1>Solutions: {title}</h1><p class="small">Principles of Macroeconomics · practice exam by Claude · not an official solution</p>']
    ex.append('<h2 class="pb">Part A: Single Choice Questions (15 Points)</h2><p>Please indicate whether each statement is true or false. You earn one point for each correct answer. One point will be deducted for every incorrect answer. Non-answered questions earn zero points. If the cumulative sum of all answers is less than zero, you earn zero points for this part.</p>')
    so.append('<h2>Part A</h2>')
    keyA = []
    for i, (st, ans, why) in enumerate(M['A'], 1):
        ex.append(f'<div class="q"><span class="qn">{i}</span>{E(st)}<div class="tf"><span><span class="cb"></span> a True</span><span><span class="cb"></span> b False</span></div></div>')
        so.append(f'<div class="q"><span class="qn">{i}</span><b class="sol">{"True" if ans else "False"}</b> · {E(st)}<div class="ex">{E(why)}</div></div>')
        keyA.append('T' if ans else 'F')
    ex.append('<h2 class="pb">Part B: Multiple Choice Questions (42 Points)</h2><p>Select the correct answer for each question. In each question there is only one correct statement. Each correct answer earns one and a half points. There is no reduction in points for answering incorrectly. Non-answered questions earn zero points.</p>')
    so.append('<h2>Part B</h2>')
    keyB = []
    for j, q in enumerate(M['B'], 16):
        opts, c = shuffled(n, q)
        ex.append(f'<div class="q"><span class="qn">{j}</span><span class="topic">{E(q[0])}.</span> {stem_html(q[1])}<div class="opts">' + ''.join(f'<div class="opt"><span class="cb"></span><span><b>{l}</b> {E(o)}</span></div>' for l, o in zip('abcd', opts)) + '</div></div>')
        so.append(f'<div class="q"><span class="qn">{j}</span><b class="sol">{c}</b> · <span class="topic">{E(q[0])}</span>: {E(opts["abcd".index(c)])}<div class="ex">{E(q[3])}</div></div>')
        keyB.append(c)
    ex.append('<h2 class="pb">Part C: Open Questions (33 Points)</h2>')
    so.append('<h2>Part C</h2>')
    qn = 44
    for ci, C in enumerate(M['C'], 1):
        ex.append(f'<h3>C.{ci}. {E(C["title"])} ({C["points"]} Points)</h3>{rich(C["intro"])}')
        so.append(f'<h3>C.{ci}. {E(C["title"])} ({C["points"]} Points)</h3>')
        for lab, txt, pts, sol in C['parts']:
            h = 30 + pts * 14
            ex.append(f'<div class="q"><span class="qn" style="width:34px">{qn}{lab}</span>{E(txt)} <b>({pts} point{"s" if pts != 1 else ""})</b><div class="ans" style="--h:{h}mm"></div></div>')
            so.append(f'<div class="q"><span class="qn" style="width:34px">{qn}{lab}</span><i>{E(txt)}</i> ({pts} P.)<div class="ex sol" style="margin-top:3px">{E(sol)}</div></div>')
        qn += 1
    row = lambda lab, items: '<table class="key" style="margin-top:6px"><tr><td><b>' + lab + '</b></td>' + ''.join(f'<td>{i}<br><b>{k}</b></td>' for i, k in items) + '</tr></table>'
    kb = list(enumerate(keyB, 16))
    keyhtml = '<h2>Answer key</h2>' + row('A', list(enumerate(keyA, 1))) + row('B', kb[:14]) + row('B', kb[14:])
    so.insert(1, keyhtml)
    wrap = lambda body: f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'
    return wrap(''.join(ex)), wrap(''.join(so)), keyB

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for n, M in MOCKS.items():
            assert len(M['A']) == 15 and len(M['B']) == 28 and sum(c['points'] for c in M['C']) == 33, n
            for c in M['C']: assert sum(x[2] for x in c['parts']) == c['points'], (n, c['title'])
            exh, soh, keyB = build(n, M)
            from collections import Counter
            print(n, Counter(keyB))
            for kind, h in (('', exh), (' Lösung', soh)):
                pg = await b.new_page(); await pg.set_content(h)
                foot = '<div style="font-size:8px;width:100%%;text-align:center;color:#666">Principles of Macroeconomics · Mock Exam %d%s · <span class="pageNumber"></span> / <span class="totalPages"></span></div>' % (n, ' · Solutions' if kind else '')
                await pg.pdf(path=f'/home/claude/mocks/Mock Exam {n} (Claude){kind}.pdf', format='A4', display_header_footer=True, header_template='<div></div>', footer_template=foot, margin={'top': '18mm', 'bottom': '20mm', 'left': '18mm', 'right': '18mm'})
                await pg.close()
        await b.close()
asyncio.run(main())
