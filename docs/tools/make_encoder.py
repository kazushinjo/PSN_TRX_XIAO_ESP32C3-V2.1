"""ロータリーエンコーダ（EC11、押しスイッチ付き）と J10（Encoder）の配線図を作る。

EC11 を裏（はんだ付け側、軸と反対側）から見た図。3 本の列（A・C・B）を下、スイッチの 2 本を上に描く。
正面（軸の側）から見ると 3 本の列は左から A・C・B なので、裏からは B・C・A になる。
  J10（基板）: 1 ENC_A（XIAO D3）  2 ENC_B（XIAO D1）  3 ENC_SW（XIAO D9）  4 GND
  XIAO の内部プルアップを使うので、抵抗やコンデンサは要らない。

使い方（リポジトリのトップで）:
    python3 docs/tools/make_encoder.py
rsvg-convert が要る。出力は manual/images/encoder-ec11.svg と .png。
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xh_parts import xh

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = 'font-family="Hiragino Sans, Hiragino Kaku Gothic ProN, sans-serif"'
CA, CB, CS, CG = '#2563eb', '#16a34a', '#d97706', '#111'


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

CX, CY = 560, 400            # 本体の中心
o, top = [], []
def text(x, y, t, fs=20, c='#111', anc='start', b=True):
    top.append(f'<text x="{x}" y="{y}" font-size="{fs}" fill="{c}" text-anchor="{anc}"{" font-weight=\"bold\"" if b else ""}>{t}</text>')

# 本体（裏から）と取付け爪
o.append(f'<rect x="{CX-180}" y="{CY-180}" width="360" height="360" rx="10" fill="#f3f4f6" stroke="#111" stroke-width="4"/>')
for sx in (-1, 1):
    o.append(f'<rect x="{CX+sx*180-(0 if sx>0 else 24)}" y="{CY-40}" width="24" height="80" fill="#d1d5db" stroke="#111" stroke-width="3"/>')
o.append(f'<circle cx="{CX}" cy="{CY}" r="70" fill="none" stroke="#9ca3af" stroke-width="3" stroke-dasharray="8 6"/>')
text(CX, CY - 6, '軸は向こう側', 18, '#6b7280', 'middle', False)
text(CX, CY + 20, '（裏から見た図）', 16, '#6b7280', 'middle', False)
text(CX + 215, CY + 6, '取付け爪', 16, '#6b7280', 'start', False)

# ピン: (x, y, 名前, 色, 行き先, ラベル位置)
P = [
    (CX - 75, CY + 205, 'B', CB, 'J10-2（ENC_B）', (CX - 200, CY + 300, 'end')),
    (CX, CY + 205, 'C', CG, 'J10-4（GND）', (CX, CY + 330, 'middle')),
    (CX + 75, CY + 205, 'A', CA, 'J10-1（ENC_A）', (CX + 200, CY + 300, 'start')),
    (CX - 75, CY - 205, 'SW', CS, 'J10-3（ENC_SW）', (CX - 200, CY - 280, 'end')),
    (CX + 75, CY - 205, 'SW', CG, 'J10-4（GND）', (CX + 200, CY - 280, 'start')),
]
for x, y, n, c, dst, (lx, ly, anc) in P:
    ex = lx + (10 if anc == 'end' else -10 if anc == 'start' else 0)
    ey = ly - 30 if y > CY else ly + 10
    o.append(f'<polyline points="{x},{y} {x},{y + (30 if y > CY else -30)} {ex},{ey}" fill="none" stroke="{c}" stroke-width="5" stroke-linejoin="round"/>')
    top.append(f'<rect x="{x-26}" y="{y-22}" width="52" height="44" rx="6" fill="{c}"/>')
    top.append(f'<text x="{x}" y="{y+8}" font-size="{22 if len(n) == 1 else 18}" font-weight="bold" text-anchor="middle" fill="#fff">{n}</text>')
    nm = {'A': 'A 相', 'B': 'B 相', 'C': 'C（共通）', 'SW': 'スイッチ'}[n]
    text(lx, ly, nm, 21, '#111', anc)
    text(lx, ly + 27, '→ ' + dst, 20, c if c != CG else '#111', anc)

# J10: ケーブル側の XH ハウジングと、基板を表から見た並び
xs, _ = xh(1110, 170, 'J10', [(CA, 'A（D3）'), (CB, 'B（D1）'), (CS, 'SW（D9）'), (CG, 'GND（C・SW）')])
j = [xs, mini(1110, 450, 'J10', [1, 2, 3, 4], False)]

notes = [
    '・図は EC11 を裏（はんだ付け側）から見たもの。正面（軸の側）から見ると 3 本の列は左から A・C・B。',
    '・C（3 本の真ん中）とスイッチの片方は、どちらも J10 の 4 番（GND）へ。スイッチの 2 本はどちらを GND にしてもよい。',
    '・XIAO の内部プルアップを使うので、抵抗やコンデンサは付けなくてよい。',
    '・J10 は XH（基板に B4B-XH-A、ケーブルに XHP-4＋SXH-001T-P0.6）。ハウジングの ▲（1 番）を基板の □ の側に。',
    '・ダイヤルを右に回して周波数が下がるときは、A と B の線（J10 の 1 番と 2 番）を入れ替える。',
    '・メーカーによって A・B の表記が違うことがある。はんだ付けの前にデータシートか本体の刻印で確かめる。',
]
# スケッチに 1 クリックあたりの状態数の設定があるとき（V2）だけ書く
ino = os.path.join(ROOT, 'PSN_TRX_XIAO_ESP32C3', 'PSN_TRX_XIAO_ESP32C3.ino')
if os.path.exists(ino) and 'ENC_STATES_PER_DETENT' in open(ino).read():
    notes.insert(4, '・2 クリックに 1 回しか周波数が動かないときは、スケッチの ENC_STATES_PER_DETENT（初期値 4）を 2 にする。')
ny = 830
nt = [f'<text x="40" y="{ny+i*32}" font-size="19" fill="#222">{t}</text>' for i, t in enumerate(notes)]
W, H = 1560, ny + len(notes) * 32 + 10
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="40" y="50" font-size="28" font-weight="bold">ロータリーエンコーダ（EC11、押しスイッチ付き）と J10 の配線　— はんだ付け側から見た図</text>
{''.join(o + top)}{''.join(j)}{''.join(nt)}
</svg>'''
d = os.path.join(ROOT, 'manual', 'images')
open(os.path.join(d, 'encoder-ec11.svg'), 'w').write(svg)
subprocess.run(['rsvg-convert', os.path.join(d, 'encoder-ec11.svg'), '-o', os.path.join(d, 'encoder-ec11.png')], check=True)
print('manual/images/encoder-ec11.png')
