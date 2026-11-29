"""イヤホンジャック（秋月 MJ-352W-C、3.5mm ステレオ・スイッチ付き・5 端子）と J6（SP-OUT）・スピーカーの配線図を作る。

イヤホンを挿すとスピーカーが切れるように、チップの切れる接点を通してスピーカーへ送る。
  MJ-352W-C（データシートの CIRCUIT・HOLE LAYOUT の番号）:
    1 スリーブ（GND）  2 ばね（チップ）  3 ばね（リング）  4 2 番の切れる接点  5 3 番の切れる接点
    プラグがないとき 2–4、3–5 がつながり、挿すと離れる
    データシートの絵からはどちらのばねがチップかがはっきりしないので、2 番をチップとして描き、テスターで確かめるよう書く
  J6（基板）: 1 SP（C48 を通った出力）  2 GND
図はデータシートの HOLE LAYOUT（BOTTOM VIEW、端子側から見た図、差込口が左）。端子の位置はデータシートの寸法どおり。

使い方（リポジトリのトップで）:
    python3 docs/tools/make_phone_jack.py
rsvg-convert が要る。出力は manual/images/phone-jack-mj352wc.svg と .png。
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xh_parts import xh

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = 'font-family="Hiragino Sans, Hiragino Kaku Gothic ProN, sans-serif"'
SIG, GND, SPK, RNG, GRY = '#2563eb', '#111', '#dc2626', '#7c3aed', '#9ca3af'


def pad(x, y, sq, r=15):
    """基板のパッド。1 番は四角、ほかは丸。真ん中に穴。"""
    s = (f'<rect x="{x-r}" y="{y-r}" width="{2*r}" height="{2*r}" fill="#d4a017"/>' if sq
         else f'<circle cx="{x}" cy="{y}" r="{r}" fill="#d4a017"/>')
    return s + f'<circle cx="{x}" cy="{y}" r="{r*0.45}" fill="#1f2937"/>'

def mini(x, y, ref, order, horiz):
    """基板を表（部品面）から見たときのピンの並び。order は左（または上）からのピン番号。"""
    n = len(order); step = 46
    w, h = (n * step + 20, 66) if horiz else (66, n * step + 20)
    s = [f'<text x="{x}" y="{y-14}" font-size="18" font-weight="bold" fill="#111">基板を表から見た {ref} の並び</text>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#166534"/>']
    for k, pn in enumerate(order):
        px, py = (x + 33 + k * step, y + 33) if horiz else (x + 33, y + 33 + k * step)
        s.append(pad(px, py, pn == 1, 13))
        tx, ty, anc = (px, y + h + 24, 'middle') if horiz else (x + w + 12, py + 7, 'start')
        s.append(f'<text x="{tx}" y="{ty}" font-size="19" font-weight="bold" text-anchor="{anc}" fill="#111">{pn}</text>')
    ny = y + h + (54 if horiz else 26)
    s.append(f'<text x="{x}" y="{ny}" font-size="17" fill="#333">四角いパッド（□）が 1 番</text>')
    return ''.join(s)

K = 30                                       # mm → px
OX, OYC = 560, 335                            # ボディの前端（ねじの付け根）の X と、軸の中心の Y
def P(x, y):                                  # x: 前端から奥へ、y: 軸から 2 番の側へ（mm、データシートの寸法）
    return OX + x * K, OYC - y * K
PIN = {1: P(2.1, 0), 2: P(5.4, 4.55), 5: P(8.5, -2.65), 3: P(9.9, -5.05), 4: P(13.1, 4.0)}

o, top = [], []
def line(pts, c, w=5, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{d}/>')
def text(x, y, t, fs=20, c='#111', anc='start', b=True):
    top.append(f'<text x="{x}" y="{y}" font-size="{fs}" fill="{c}" text-anchor="{anc}"{" font-weight=\"bold\"" if b else ""}>{t}</text>')

# ボディ（14.1 × 11.5mm、軸から 2 番の側へ 5.5・反対へ 6）と M6 のねじ
bx0, by0 = P(0, 5.5); bx1, by1 = P(14.1, -6)
o.append(f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" rx="6" fill="#f3f4f6" stroke="#111" stroke-width="3"/>')
mx0, my0 = P(-3.5, 3); mx1, my1 = P(0, -3)
o.append(f'<rect x="{mx0}" y="{my0}" width="{mx1-mx0}" height="{my1-my0}" fill="#e5e7eb" stroke="#111" stroke-width="3"/>')
text((mx0 + mx1) / 2, OYC - 30, 'M6', 16, '#374151', 'middle')
text((mx0 + mx1) / 2, OYC + 50, '差込口', 16, '#374151', 'middle')
text(1080, 150, 'MJ-352W-C（端子側から見た図）', 21, '#111')

# J6（ピンヘッダ 1×2）
JX, J1Y, J2Y = 140, 290, 350
o.append(f'<rect x="{JX-30}" y="{J1Y-30}" width="60" height="{J2Y-J1Y+60}" rx="6" fill="#1f2937"/>')
for k, yy in enumerate((J1Y, J2Y)):
    o.append(pad(JX, yy, k == 0))
text(JX, J2Y + 60, '□ が 1 番', 17, '#333', 'middle', False)
xs, _ = xh(40, 470, 'J6', [(SIG, 'SP → ジャック 2 番'), (GND, 'GND → ジャック 1 番')])
top.append(xs)
top.append(mini(60, 660, 'J6', [1, 2], True))
text(JX, J1Y - 46, 'J6（SP-OUT）', 21, '#111', 'middle')
text(JX - 42, J1Y + 8, '1', 22, '#111', 'end'); text(JX - 42, J2Y + 8, '2', 22, '#111', 'end')
text(JX - 60, J1Y + 8, 'SP', 18, SIG, 'end'); text(JX - 60, J2Y + 8, 'GND', 18, GND, 'end')

# 配線
x1, y1 = PIN[1]; x2, y2 = PIN[2]; x3, y3 = PIN[3]; x4, y4 = PIN[4]
line([(JX + 30, J1Y), (250, J1Y), (250, 110), (1030, 110)], SIG)                   # J6-1 → 上を通って
line([(x2, 110), (x2, y2)], SIG)                                                    # → 2（チップ）
top.append(f'<circle cx="{x2}" cy="110" r="7" fill="{SIG}"/>')
text(480, 100, 'J6-1 → 2 番（チップ）', 19, SIG, 'middle')
line([(1030, 110), (1030, 280)], RNG); line([(1030, 360), (1030, 560), (x3, 560), (x3, y3)], RNG)  # → 22Ω → 3（リング）
o.append(f'<rect x="1015" y="280" width="30" height="80" fill="#fff" stroke="{RNG}" stroke-width="4"/>')
text(1056, 316, '22Ω', 22, RNG); text(1056, 342, '（1/4W）', 17, RNG, 'start', False)
line([(JX + 30, J2Y), (x1 - 40, J2Y), (x1 - 40, y1), (x1, y1)], GND)               # J6-2 → 1（スリーブ）
SPY = 690
line([(x1, y1), (x1, SPY - 40)], GND)                                               # 1 → スピーカー −
line([(x4, y4), (x4, 260), (780, 260), (780, SPY - 40)], SPK)                       # 4 → スピーカー ＋

# スピーカー
cx = (x1 + 780) / 2
o.append(f'<rect x="{cx-40}" y="{SPY-40}" width="80" height="40" fill="#fff" stroke="#111" stroke-width="3"/>')
o.append(f'<polygon points="{cx-40},{SPY} {cx+40},{SPY} {cx+80},{SPY+50} {cx-80},{SPY+50}" fill="#fff" stroke="#111" stroke-width="3"/>')
text(x1 - 8, SPY - 50, '−', 26, GND, 'end'); text(788, SPY - 50, '＋', 22, SPK)
text(cx, SPY + 82, 'スピーカー 8Ω（ふたの裏）', 20, '#111', 'middle')

# 端子
NAME = {1: ('1 スリーブ（GND）', GND), 2: ('2 チップ（L）※', SIG), 3: ('3 リング（R）', RNG),
        4: ('4 2 番の切れる接点 → スピーカー ＋', SPK), 5: ('5 3 番の切れる接点（空き）', GRY)}
for n, (x, y) in PIN.items():
    used = n != 5
    c = NAME[n][1]
    top.append(f'<rect x="{x-16}" y="{y-16}" width="32" height="32" rx="4" fill="{c if used else "#fff"}" stroke="{c}" stroke-width="3"/>')
    top.append(f'<text x="{x}" y="{y+8}" font-size="22" font-weight="bold" text-anchor="middle" fill="{"#fff" if used else "#6b7280"}">{n}</text>')
for k, n in enumerate((1, 2, 3, 4, 5)):
    text(1120, 410 + k * 30, NAME[n][0], 18, NAME[n][1] if n != 5 else '#6b7280')

# 切れる接点の説明（小さな図）
SX, SY = 1110, 610
o.append(f'<rect x="{SX-20}" y="{SY-36}" width="420" height="200" rx="8" fill="#fafafa" stroke="#d1d5db"/>')
text(SX, SY - 8, 'プラグがないとき', 18); text(SX + 210, SY - 8, 'イヤホンを挿したとき', 18)
for i, gap in enumerate((False, True)):
    bx = SX + i * 210
    o.append(f'<line x1="{bx+10}" y1="{SY+40}" x2="{bx+150}" y2="{SY+40 + (-22 if gap else 0)}" stroke="{SIG}" stroke-width="5"/>')
    o.append(f'<line x1="{bx+10}" y1="{SY+62}" x2="{bx+150}" y2="{SY+62}" stroke="{SPK}" stroke-width="5"/>')
    text(bx + 10, SY + 28, '2', 16, SIG); text(bx + 10, SY + 90, '4', 16, SPK)
    text(bx + 80, SY + 128, 'スピーカーが切れる' if gap else 'スピーカーが鳴る', 17, SPK if not gap else '#6b7280', 'middle')

notes = [
    '・プラグがないときは J6 → 2 番 → 4 番 → スピーカーと流れ、イヤホンを挿すと 2 番のばねが 4 番から離れてスピーカーが切れる。',
    '・リング（3 番）にも 22Ω を通して送るので、ステレオのイヤホンでも両耳から聞こえる。',
    '　モノラルのプラグ（外部スピーカー等）を挿すとリングが GND に落ちるが、22Ω があるので出力は短絡しない。',
    '・※ 2 番がチップかどうかは、データシートの絵だけでははっきりしない。ステレオプラグを挿し、プラグの先と 2 番が導通するか',
    '　テスターで確かめる。3 番の側がチップなら、2↔3、4↔5 を入れ替えてつなぐ（J6 からじかにつなぐのは必ずチップ）。',
    '・プラグなしで 2–4・3–5 がつながり、挿すと切れることも確かめる。5 番は使わない。',
    '・J6 は XH（基板に B2B-XH-A、ケーブルに XHP-2＋SXH-001T-P0.6）。ハウジングの ▲（1 番）を基板の □ の側に。',
    '・図はデータシートの HOLE LAYOUT（端子側から見た図、差込口が左）。M6 のねじをふたの φ6.2 の穴に通しナットで留める。',
]
ny = 830
nt = [f'<text x="40" y="{ny+i*32}" font-size="19" fill="#222">{t}</text>' for i, t in enumerate(notes)]

W, H = 1560, ny + len(notes) * 32 + 10
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="40" y="50" font-size="28" font-weight="bold">イヤホンジャック（MJ-352W-C）と J6・スピーカーの配線　— イヤホンを挿すとスピーカーが切れる</text>
{''.join(o + top)}
{''.join(nt)}
</svg>'''
d = os.path.join(ROOT, 'manual', 'images')
open(os.path.join(d, 'phone-jack-mj352wc.svg'), 'w').write(svg)
subprocess.run(['rsvg-convert', os.path.join(d, 'phone-jack-mj352wc.svg'), '-o',
                os.path.join(d, 'phone-jack-mj352wc.png')], check=True)
print('manual/images/phone-jack-mj352wc.png')
