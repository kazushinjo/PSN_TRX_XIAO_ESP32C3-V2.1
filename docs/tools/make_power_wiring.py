# PSN_TRX V2.1 電源まわりの実体配線図（ケース上面から見た図）
# 使い方（リポジトリのトップで）: python3 docs/tools/make_power_wiring.py docs/images/電源実体配線図.svg のあと rsvg-convert で PNG に
# 座標はケース座標 mm（X: 左→右 0〜201、Y: 前→後 0〜180）。enclosure/psn_trx_case.scad と kicad/PSN_TRX.kicad_pcb の値
import sys
out = sys.argv[1]

S = 4.6            # px/mm
OX, OY = 70, 120   # ケース左前の角の位置（px）。Y は上下反転（後ろが上）
W, D = 201, 180
def P(x, y): return (OX + x * S, OY + (D - y) * S)

FONT = "Hiragino Sans, Hiragino Kaku Gothic ProN, sans-serif"
el = []
def add(s): el.append(s)
def rect(x0, y0, x1, y1, **a):
    (ax, ay), (bx, by) = P(x0, y1), P(x1, y0)
    attrs = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
    add(f'<rect x="{ax:.1f}" y="{ay:.1f}" width="{bx-ax:.1f}" height="{by-ay:.1f}" {attrs}/>')
def circ(x, y, r, **a):
    cx, cy = P(x, y)
    attrs = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in a.items())
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*S:.1f}" {attrs}/>')
def text(x, y, s, size=15, anchor="start", weight="normal", fill="#222", px=False):
    if not px: x, y = P(x, y)
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" font-family="{FONT}">{s}</text>')
def wire(pts, color, label=None):
    d = " ".join(f"{'M' if i == 0 else 'L'}{P(*p)[0]:.1f},{P(*p)[1]:.1f}" for i, p in enumerate(pts))
    add(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/>')
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>')
def dot(x, y, color="#222"):
    circ(x, y, 1.0, fill=color, stroke="#fff", stroke_width=1.5)

RED, ORG, BLK, YEL, GRY = "#d62828", "#f08c00", "#222222", "#e6b800", "#666"

# ---- ケース ----
rect(0, 0, W, D, fill="#f4f4f4", stroke="#555", stroke_width=2)
rect(3, 3, W - 3, D - 3, fill="#fbfbfb", stroke="#999", stroke_width=1)
text(W / 2, D + 4, "後面パネル", 17, "middle", "bold")
text(W / 2, -7, "前面", 17, "middle", "bold")
x, y = P(-6, D / 2); add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="17" font-weight="bold" text-anchor="middle" font-family="{FONT}" transform="rotate(-90 {x:.1f} {y:.1f})">左側面</text>')
x, y = P(W + 6, D / 2); add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="17" font-weight="bold" text-anchor="middle" font-family="{FONT}" transform="rotate(90 {x:.1f} {y:.1f})">右側面</text>')

# ---- 基板 ----
bx0, by0 = 38.3, 29.2
rect(bx0, by0, bx0 + 129.63, by0 + 134.0, fill="#dcefdc", stroke="#3c7d3c", stroke_width=2)
text(bx0 + 70, by0 + 75, "PSN_TRX V2.1 基板（部品面）", 22, "middle", "bold", "#3c7d3c")
text(bx0 + 70, by0 + 68, "電源の配線は基板の左前の J2・J12 だけ", 15, "middle", "normal", "#3c7d3c")
# 基板上の電源部品（参考）
rect(46.6, 42.0, 51.6, 49.6, fill="#c9c9c9", stroke="#777")
text(49.1, 51.0, "C109・C110", 11, "middle", fill="#555")

# J2・J12 のパッド
def pad(x, y, sq, lab, side="right"):
    if sq: rect(x - 1.4, y - 1.4, x + 1.4, y + 1.4, fill="#d4a017", stroke="#7a5c00")
    else:  circ(x, y, 1.4, fill="#d4a017", stroke="#7a5c00")
J2_1, J2_2 = (41.4, 46.7), (41.4, 41.6)
J12_1, J12_2 = (40.9, 60.7), (40.9, 58.1)
rect(39.4, 39.4, 43.4, 49.0, fill="none", stroke="#fff", stroke_width=1.5, stroke_dasharray="3,2")
rect(39.2, 56.4, 42.6, 62.4, fill="none", stroke="#fff", stroke_width=1.5, stroke_dasharray="3,2")

# ---- 後面パネル部品 ----
# ヒューズホルダ（X=21、パネル裏に約 35mm）
rect(13, 143, 29, 177, fill="#e8e0d0", stroke="#6b5a3a", stroke_width=1.5)
text(21, 166, "ヒューズ", 13, "middle", "bold")
text(21, 161, "ホルダ", 13, "middle", "bold")
text(21, 155, "2A 速断", 12, "middle")
text(21, 150.5, "5×20", 12, "middle")
# DC ジャック（後面、X=42）
rect(36, 165, 48, 177, fill="#ddd", stroke="#444", stroke_width=1.5)
text(42, 172, "DC", 12, "middle", "bold"); text(42, 168, "後面", 11, "middle")
# 側面 DC ジャック（左側面、Y=125）
rect(3, 119, 15, 131, fill="#ddd", stroke="#444", stroke_width=1.5)
text(9, 126.5, "DC", 12, "middle", "bold"); text(9, 122.5, "左側", 11, "middle")
# BNC（参考、灰色）
rect(150, 165, 162, 177, fill="#eee", stroke="#aaa", stroke_dasharray="4,3")
text(156, 170, "BNC", 12, "middle", fill="#999")

# ---- ふた（上面）の部品：破線 ----
circ(38.5, 20, 8, fill="#fff3e0", stroke="#b26a00", stroke_width=1.5, stroke_dasharray="5,3")
text(38.5, 9, "POWER", 13, "middle", "bold", "#b26a00")
circ(62.5, 20, 2.5, fill="#fff9c4", stroke="#8a7000", stroke_width=1.5, stroke_dasharray="4,2")
text(62.5, 9, "ON ランプ", 13, "middle", "bold", "#8a7000")

# ---- 配線 ----
# 端子位置
dcR_p, dcR_n = (40, 164), (44.5, 164)     # 後面 DC: 中心ピン(+)・スリーブ(−)
dcS_p, dcS_n = (16, 122.5), (16, 127.5)   # 側面 DC
fuA, fuB = (29.5, 158), (21, 142)         # ヒューズ: 入力（胴の横）・出力（後端）
swA, swB = (35, 20), (42, 20)             # 電源スイッチの 2 端子
led_a, led_k = (63.7, 20), (61.3, 20)

# +12V（ヒューズ前）: 2 つの DC ジャックの中心ピンをヒューズの入力へ
wire([dcS_p, (33.5, 122.5), (33.5, 158), fuA], RED)
wire([dcR_p, (40, 158), fuA], RED)
# +12V（ヒューズ後）→ 電源スイッチ → J2-1
wire([fuB, (21, 134), (26, 134), (26, 26), (35, 26), swA], ORG)
wire([swB, (42, 27), (36.5, 31), (36.5, J2_1[1]), J2_1], ORG)
# GND: 2 つの DC ジャックのスリーブを J2-2 へ
wire([dcR_n, (44.5, 150), (31, 150), (31, J2_2[1]), J2_2], BLK)
wire([dcS_n, (31, 127.5)], BLK)
# 電源 LED
wire([J12_1, (66, 60.7), (66, 24), led_a], YEL)
wire([J12_2, (59, 58.1), (59, 24), led_k], BLK)

for p in [fuA, (31, 127.5)]: dot(*p)
# パッドは最後に描く
pad(*J2_1, True, "J2-1"); pad(*J2_2, False, "J2-2")
pad(*J12_1, True, "J12-1"); pad(*J12_2, False, "J12-2")
for p in [dcR_p, dcR_n, dcS_p, dcS_n, fuA, fuB, swA, swB, led_a, led_k]:
    circ(*p, 0.9, fill="#bbb", stroke="#333", stroke_width=1)

# ---- 引き出し文字 ----
def callout(px_, py_, x, y, lines, color="#222"):
    ax, ay = P(px_, py_)
    add(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="#888" stroke-width="1.2"/>')
    for i, (s, sz, w) in enumerate(lines):
        text(x + 4, y + 5 + i * (sz + 4), s, sz, "start", w, color, px=True)
callout(43, 46.7, *P(75, 50), [("J2-1  +12V（スイッチ後）", 15, "bold"), ("AWG18 をじか付け（穴 φ1.6）", 13, "normal")])
callout(43, 41.6, *P(75, 40), [("J2-2  GND", 15, "bold"), ("AWG18 をじか付け（穴 φ1.6）", 13, "normal")])
callout(67, 60.7, *P(75, 65), [("J12-1 → ON ランプのアノード（長い足）", 15, "bold"), ("J12-2 → カソード（R80 10kΩ・約 1mA は基板上）", 13, "normal")])

# ---- 凡例・説明（右側） ----
LX = OX + W * S + 60
add(f'<text x="{LX}" y="{OY - 50}" font-size="28" font-weight="bold" font-family="{FONT}">PSN_TRX V2.1　電源の実体配線図</text>')
text(LX, OY - 22, "ケースをふたの側から見た図（ふたの部品は破線、後面が上）", 15, fill="#555", px=True)
y = OY + 20
text(LX, y, "線の色", 18, weight="bold", px=True); y += 14
for c, lab in [(RED, "+12V（ヒューズの前）　DC ジャックの中心ピン → ヒューズ"),
               (ORG, "+12V（ヒューズの後）　ヒューズ → POWER → J2-1"),
               (BLK, "GND　DC ジャックのスリーブ → J2-2、J12-2 → LED"),
               (YEL, "電源 LED　J12-1 → LED のアノード")]:
    y += 30
    add(f'<line x1="{LX}" y1="{y-5}" x2="{LX+46}" y2="{y-5}" stroke="{c}" stroke-width="6" stroke-linecap="round"/>')
    text(LX + 58, y, lab, 15, px=True)
y += 50
text(LX, y, "つなぎ方", 18, weight="bold", px=True)
steps = [
    "1. 後面と左側面の DC ジャック（MJ-14、センタープラス）は並列。",
    "    中心ピン（+）どうし、スリーブ（−）どうしをつなぐ。",
    "    スイッチ端子（3 本目）は使わない。",
    "2. + はヒューズの入力（胴の横の端子）にまとめる。",
    "    どちらのジャックから入れてもヒューズを通る。",
    "3. ヒューズの出力（後端の端子）→ POWER スイッチ → J2-1。",
    "4. − は 2 本とも J2-2 へ（ヒューズ・スイッチは通さない）。",
    "5. 電源線は AWG18（0.75sq）。5W 送信で全体 約 1A。",
    "    ケースの左側だけを通し、PA の LPF・BNC の上を通さない。",
    "6. ON ランプは J12 へ（高輝度の 3mm LED）。",
]
for s in steps:
    y += 26; ind = len(s) - len(s.lstrip()); text(LX + ind * 6, y, s.strip(), 15, px=True)
y += 46
text(LX, y, "注意", 18, weight="bold", fill=RED, px=True)
for s in ["・後面と左側面に同時に電源をつながない（並列のため、",
          "    2 台の電源がぶつかる）。",
          "・逆接続の保護はない。センタープラスを必ず確かめる。",
          "・ヒューズは原因を調べてから同じ 2A 速断に交換する。"]:
    y += 26; ind = len(s) - len(s.lstrip()); text(LX + ind * 4, y, s.strip(), 15, fill="#8b0000", px=True)
y += 46
text(LX, y, "使う部品（部品表より）", 18, weight="bold", px=True)
for s in ["DC ジャック MJ-14 ×2（秋月 106342）",
          "ヒューズホルダ MF-524M（秋月 107079）＋ 5×20 2A 速断",
          "電源スイッチ（φ13 穴に合うもの）",
          "3mm 高輝度 LED（ON ランプ）",
          "基板側: J2 PWR_IN（穴 φ1.6）、C109 0.1µ・C110 100µ 電解、",
          "       J12 POWER-LED・R80 10kΩ"]:
    y += 26; ind = len(s) - len(s.lstrip()); text(LX + ind * 9, y, s.strip(), 15, px=True)

Wpx = LX + 640
Hpx = max(OY + D * S + 70, y + 40)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wpx:.0f}" height="{Hpx:.0f}" viewBox="0 0 {Wpx:.0f} {Hpx:.0f}"><rect width="100%" height="100%" fill="#fff"/>' + "".join(el) + "</svg>"
open(out, "w").write(svg)
