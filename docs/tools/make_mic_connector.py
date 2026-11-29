"""マイクコネクタ（ケンウッド 8 ピン）と J7（MIC-IN）の配線図を作る。

ケースに付ける 8 ピンのジャック（無線機本体と同じ側）を、はんだ付け側（裏）から見た図。
正面から見た配置（V/U モービル機の向き、切込みが上）を左右反転している。
  ケンウッド 8 ピン: 1 マイク信号, 2 PTT, 3 DOWN, 4 UP, 5 DC8V, 6 検波出力, 7 GND(MIC), 8 GND
  J7（基板）       : 1 +5V, 2 MIC, 3 PTT, 4 GND

使い方（リポジトリのトップで）:
    python3 docs/tools/make_mic_connector.py
rsvg-convert が要る。出力は manual/images/mic-connector-kenwood8.svg と .png。
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xh_parts import xh

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = 'font-family="Hiragino Sans, Hiragino Kaku Gothic ProN, sans-serif"'

# 正面から見た位置（x 右・y 下、半径 1 の円に対して）。はんだ側は x を反転する
FRONT = {1: (-0.55, -0.55), 7: (0.55, -0.55), 2: (-0.80, 0.0), 6: (0.80, 0.0),
         3: (-0.55, 0.55), 5: (0.55, 0.55), 4: (0.0, 0.80), 8: (0.0, 0.0)}
KW = {1: 'マイク信号', 2: 'PTT', 3: 'DOWN', 4: 'UP', 5: 'DC8V', 6: '検波出力', 7: 'GND（MIC）', 8: 'GND'}
RED, BLU, ORG, BLK, GRY = '#dc2626', '#2563eb', '#d97706', '#111', '#9ca3af'
# ケンウッドのピン → (色, J7 のピン, 説明)
WIRE = {1: (BLU, 'J7-2', 'MIC'), 2: (ORG, 'J7-3', 'PTT'), 5: (RED, 'J7-1', '+5V'),
        7: (BLK, 'J7-4', 'GND・シールド'), 8: (BLK, 'J7-4', 'GND')}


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

CX, CY, R = 570, 330, 190     # コネクタの外形
PR = 0.70 * R                 # ピン位置の半径の倍率

o = []
o.append(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="#f3f4f6" stroke="#111" stroke-width="4"/>')
o.append(f'<circle cx="{CX}" cy="{CY}" r="{R-14}" fill="none" stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="6 5"/>')
# 切込み（キー）は上
o.append(f'<path d="M{CX-30},{CY-R+2} L{CX-14},{CY-R+26} L{CX+14},{CY-R+26} L{CX+30},{CY-R+2}" fill="none" stroke="#111" stroke-width="3"/>')
o.append(f'<text x="{CX}" y="{CY-R-14}" font-size="20" text-anchor="middle" font-weight="bold">切込み（上）</text>')

# 引き出し線の行き先（ラベルの位置）
LBL = {1: (CX + 270, CY - 150, 'start'), 2: (CX + 270, CY - 10, 'start'), 3: (CX + 270, CY + 130, 'start'),
       7: (CX - 270, CY - 150, 'end'), 6: (CX - 270, CY - 10, 'end'), 5: (CX - 270, CY + 110, 'end'),
       4: (CX + 120, CY + R + 70, 'start'), 8: (CX - 120, CY + R + 70, 'end')}

top = []
for n, (fx, fy) in FRONT.items():
    x, y = CX - fx * PR, CY + fy * PR          # はんだ側 = 左右反転
    c, jp, nm = WIRE.get(n, (GRY, None, None))
    lx, ly, anc = LBL[n]
    if n == 8:
        o.append(f'<line x1="{x}" y1="{y}" x2="{lx+10}" y2="{ly-20}" stroke="{c}" stroke-width="4"/>')
    elif n == 4:
        o.append(f'<line x1="{x}" y1="{y}" x2="{lx-10}" y2="{ly-20}" stroke="{c}" stroke-width="2" stroke-dasharray="5 4"/>')
    else:
        ex = lx - 10 if anc == 'start' else lx + 10
        w = 4 if jp else 2
        da = '' if jp else ' stroke-dasharray="5 4"'
        o.append(f'<polyline points="{x},{y} {ex},{ly-6}" fill="none" stroke="{c}" stroke-width="{w}"{da}/>')
    # はんだカップ
    top.append(f'<circle cx="{x}" cy="{y}" r="22" fill="{c if jp else "#fff"}" stroke="{c if jp else GRY}" stroke-width="3"/>')
    top.append(f'<text x="{x}" y="{y+8}" font-size="24" font-weight="bold" text-anchor="middle" fill="{"#fff" if jp else "#6b7280"}">{n}</text>')
    # ラベル
    t1 = f'{n}  {KW[n]}'
    t2 = f'→ {jp}（{nm}）' if jp else '空き（つながない）'
    top.append(f'<text x="{lx}" y="{ly}" font-size="21" font-weight="bold" text-anchor="{anc}" fill="#111">{t1}</text>')
    top.append(f'<text x="{lx}" y="{ly+27}" font-size="20" font-weight="bold" text-anchor="{anc}" fill="{c if jp else "#6b7280"}">{t2}</text>')

# J7: ケーブル側の XH ハウジングと、基板を表から見た並び
xs, _ = xh(1080, 170, 'J7', [(RED, '+5V → 5 番'), (BLU, 'MIC → 1 番'), (ORG, 'PTT → 2 番'), (BLK, 'GND → 7・8 番')])
j = [xs, mini(1080, 450, 'J7', [4, 3, 2, 1], True)]

notes = [
    '・図はケースに付ける 8 ピンのジャック（無線機と同じ側）を、はんだ付け側（裏）から見たもの。',
    '　正面から見た図（V/U モービル機の向き、切込みが上）を左右反転しています。',
    '・MIC（1 番）と GND（7 番）はシールド線で。シールドは 7 番だけにつなぎ、J7 の 4 番へ。',
    '・8 番は PTT のスイッチが落とす GND。7 番と一緒に J7 の 4 番へ。',
    '・5 番（DC8V）は J7 の +5V につなぐ。ケンウッドの 8V で動くアンプ内蔵マイクは 5V で',
    '　動かないことがある。ダイナミックマイク（MC-43S など）は 5 番を使わないので、つながなくてよい。',
    '・3 番 DOWN・4 番 UP・6 番 検波出力は使わない。',
    '・J7 は XH（基板に B4B-XH-A、ケーブルに XHP-4＋SXH-001T-P0.6）。ハウジングの ▲（1 番）を基板の □ の側に。',
    '・はんだ付けの前に、コネクタに刻まれた番号と図が合っているか確かめる。',
]
ny = 730
nt = [f'<text x="40" y="{ny+i*32}" font-size="20" fill="#222">{t}</text>' for i, t in enumerate(notes)]

W, H = 1560, ny + len(notes) * 32 + 20
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="40" y="50" font-size="28" font-weight="bold">マイクコネクタ（ケンウッド 8 ピン）と J7 の配線　— はんだ付け側から見た図</text>
<g transform="translate(0,40)">{''.join(o + top)}</g>
{''.join(j)}
{''.join(nt)}
</svg>'''
d = os.path.join(ROOT, 'manual', 'images')
open(os.path.join(d, 'mic-connector-kenwood8.svg'), 'w').write(svg)
subprocess.run(['rsvg-convert', os.path.join(d, 'mic-connector-kenwood8.svg'), '-o',
                os.path.join(d, 'mic-connector-kenwood8.png')], check=True)
print('manual/images/mic-connector-kenwood8.png')
