"""イヤホンジャック（MJ-495-A、3.5mm ステレオ・5 ピン）と J6（SP-OUT）・スピーカーの配線図を作る。

イヤホンを挿すとスピーカーが切れるように、ジャックのチップ側の切れる接点（4 番）を通してスピーカーへ送る。
  MJ-495-A（データシートの P.C.B Layout の番号）:
    1 スリーブ（GND）  2 リング  3 リングの切れる接点  4 チップの切れる接点  5 チップ
    プラグがないとき 5–4、2–3 がつながり、挿すと離れる
  J6（基板）: 1 SP（C48 を通った出力）  2 GND
図はデータシートの P.C.B Layout と同じ「はんだ付け側から見た図」（差込口が左）。ピンの位置はおおよそ。

使い方（リポジトリのトップで）:
    python3 docs/tools/make_phone_jack.py
rsvg-convert が要る。出力は manual/images/phone-jack-mj495a.svg と .png。
"""
import os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = 'font-family="Hiragino Sans, Hiragino Kaku Gothic ProN, sans-serif"'
SIG, GND, SPK, RNG, GRY = '#2563eb', '#111', '#dc2626', '#7c3aed', '#9ca3af'

K, OX, OY = 36, 560, 170                     # mm → px、ボディ左上
def P(x, y):
    return OX + x * K, OY + y * K
PIN = {5: P(8.5, 1.3), 4: P(8.5, 3.3), 1: P(3.5, 5.0), 3: P(8.5, 7.0), 2: P(8.5, 9.0)}

o, top = [], []
def line(pts, c, w=5, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{d}/>')
def dot(x, y, c):
    top.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{c}"/>')
def text(x, y, t, fs=20, c='#111', anc='start', b=True):
    top.append(f'<text x="{x}" y="{y}" font-size="{fs}" fill="{c}" text-anchor="{anc}"{" font-weight=\"bold\"" if b else ""}>{t}</text>')

# ジャックのボディ（はんだ付け側から）と差込口
bx0, by0 = P(0, 0); bx1, by1 = P(10, 10)
o.append(f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" rx="6" fill="#f3f4f6" stroke="#111" stroke-width="3"/>')
mx0, my0 = P(-3.3, 2); mx1, my1 = P(0, 8)
o.append(f'<rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0}" fill="#e5e7eb" stroke="#111" stroke-width="3"/>')
text((mx0 + mx1) / 2, (my0 + my1) / 2 - 6, '差込口', 18, '#374151', 'middle')
text((mx0 + mx1) / 2, (my0 + my1) / 2 + 18, '（前）', 16, '#374151', 'middle', False)
text(1080, 160, 'MJ-495-A（はんだ付け側から見た図）', 21, '#111')

# J6（ピンヘッダ 1×2）
JX, J1Y, J2Y = 140, 290, 350
o.append(f'<rect x="{JX-30}" y="{J1Y-30}" width="60" height="{J2Y-J1Y+60}" rx="6" fill="#1f2937"/>')
for yy in (J1Y, J2Y):
    o.append(f'<rect x="{JX-12}" y="{yy-12}" width="24" height="24" fill="#d4a017"/>')
text(JX, J1Y - 46, 'J6（SP-OUT）', 21, '#111', 'middle')
text(JX - 42, J1Y + 8, '1', 22, '#111', 'end'); text(JX - 42, J2Y + 8, '2', 22, '#111', 'end')
text(JX - 60, J1Y + 8, 'SP', 18, SIG, 'end'); text(JX - 60, J2Y + 8, 'GND', 18, GND, 'end')

# 配線
x5, y5 = PIN[5]; x4, y4 = PIN[4]; x1, y1 = PIN[1]; x2, y2 = PIN[2]
line([(JX + 30, J1Y), (250, J1Y), (250, 110), (x5, 110), (x5, y5)], SIG)            # J6-1 → 5（チップ）
text(560, 100, 'J6-1 → 5 番（チップ）', 19, SIG, 'middle')
line([(x5, y5), (1000, y5), (1000, 300)], RNG); line([(1000, 380), (1000, y2), (x2, y2)], RNG)  # 5 → 22Ω → 2（リング）
o.append(f'<rect x="985" y="300" width="30" height="80" fill="#fff" stroke="{RNG}" stroke-width="4"/>')
text(1030, 336, '22Ω', 22, RNG); text(1030, 362, '（1/4W）', 17, RNG, 'start', False)
line([(JX + 30, J2Y), (x1, J2Y), (x1, y1)], GND)                                     # J6-2 → 1（スリーブ）
SPY = 690
line([(x1, y1), (x1, SPY - 40)], GND)                                                # 1 → スピーカー −
line([(x4, y4), (780, y4), (780, SPY - 40)], SPK)                                    # 4 → スピーカー ＋

# スピーカー
cx = (x1 + 780) / 2
o.append(f'<rect x="{cx-40}" y="{SPY-40}" width="80" height="40" fill="#fff" stroke="#111" stroke-width="3"/>')
o.append(f'<polygon points="{cx-40},{SPY} {cx+40},{SPY} {cx+80},{SPY+50} {cx-80},{SPY+50}" fill="#fff" stroke="#111" stroke-width="3"/>')
text(x1 - 8, SPY - 50, '−', 26, GND, 'end'); text(788, SPY - 50, '＋', 22, SPK)
text(cx, SPY + 82, 'スピーカー 8Ω（ふたの裏）', 20, '#111', 'middle')

# ピン
NAME = {5: ('5 チップ（L）', SIG), 4: ('4 チップの切れる接点 → スピーカー ＋', SPK),
        3: ('3 リングの切れる接点（空き）', GRY), 2: ('2 リング（R）', RNG), 1: ('1 スリーブ', GND)}
for n, (x, y) in PIN.items():
    used = n != 3
    c = NAME[n][1]
    top.append(f'<rect x="{x-16}" y="{y-16}" width="32" height="32" rx="4" fill="{c if used else "#fff"}" stroke="{c}" stroke-width="3"/>')
    top.append(f'<text x="{x}" y="{y+8}" font-size="22" font-weight="bold" text-anchor="middle" fill="{"#fff" if used else "#6b7280"}">{n}</text>')
for n in (5, 4, 3, 2):
    x, y = PIN[n]
    text(1080, y + 7, NAME[n][0], 19, NAME[n][1] if n != 3 else '#6b7280')
text(x1 - 14, y1 + 46, '1 スリーブ（GND）', 18, GND, 'end')

# 切れる接点の説明（小さな図）
SX, SY = 1110, 610
o.append(f'<rect x="{SX-20}" y="{SY-36}" width="420" height="200" rx="8" fill="#fafafa" stroke="#d1d5db"/>')
text(SX, SY - 8, 'プラグがないとき', 18); text(SX + 210, SY - 8, 'イヤホンを挿したとき', 18)
for i, (gap, lab) in enumerate([(False, ''), (True, '')]):
    bx = SX + i * 210
    # 5（チップばね）と 4（接点）
    o.append(f'<line x1="{bx+10}" y1="{SY+40}" x2="{bx+150}" y2="{SY+40 + (-22 if gap else 0)}" stroke="{SIG}" stroke-width="5"/>')
    o.append(f'<line x1="{bx+10}" y1="{SY+62}" x2="{bx+150}" y2="{SY+62}" stroke="{SPK}" stroke-width="5"/>')
    text(bx + 10, SY + 28, '5', 16, SIG); text(bx + 10, SY + 90, '4', 16, SPK)
    text(bx + 80, SY + 128, 'スピーカーが切れる' if gap else 'スピーカーが鳴る', 17, SPK if not gap else '#6b7280', 'middle')

notes = [
    '・プラグがないときは J6 → 5 番 → 4 番 → スピーカーと流れ、イヤホンを挿すと 5 番のばねが 4 番から離れてスピーカーが切れる。',
    '・リング（2 番）にも 22Ω を通して送るので、ステレオのイヤホンでも両耳から聞こえる。',
    '　モノラルのプラグ（外部スピーカー等）を挿すとリングが GND に落ちるが、22Ω があるので出力は短絡しない。',
    '・3 番は使わない。J6 の 2 番（GND）はジャックの 1 番だけにつなぎ、スピーカーの − は 1 番から取る。',
    '・図はデータシートの P.C.B Layout と同じ向き（はんだ付け側、差込口が左）。ピンの位置はおおよそ。',
    '・はんだ付けの前にテスターで、プラグなしで 5–4 がつながり、挿すと切れることを確かめる。',
]
ny = 830
nt = [f'<text x="40" y="{ny+i*32}" font-size="19" fill="#222">{t}</text>' for i, t in enumerate(notes)]

W, H = 1560, ny + len(notes) * 32 + 10
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="40" y="50" font-size="28" font-weight="bold">イヤホンジャック（MJ-495-A）と J6・スピーカーの配線　— イヤホンを挿すとスピーカーが切れる</text>
{''.join(o + top)}
{''.join(nt)}
</svg>'''
d = os.path.join(ROOT, 'manual', 'images')
open(os.path.join(d, 'phone-jack-mj495a.svg'), 'w').write(svg)
subprocess.run(['rsvg-convert', os.path.join(d, 'phone-jack-mj495a.svg'), '-o',
                os.path.join(d, 'phone-jack-mj495a.png')], check=True)
print('manual/images/phone-jack-mj495a.png')
