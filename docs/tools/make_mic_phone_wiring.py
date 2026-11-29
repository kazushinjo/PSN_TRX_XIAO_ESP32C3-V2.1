"""パネル部品の配線図を A4 の PDF にまとめる。
  1 ページ目: マイクコネクタ（ケンウッド 8 ピン）とイヤホンジャック（MJ-352W-C）
  2 ページ目: ロータリーエンコーダ（EC11）と、ケースに組み込むときの配線の長さ

先に make_mic_connector.py・make_phone_jack.py・make_encoder.py を実行して、SVG を新しくしてから使う。

使い方（リポジトリのトップで）:
    python3 docs/tools/make_mic_connector.py
    python3 docs/tools/make_phone_jack.py
    python3 docs/tools/make_encoder.py
    python3 docs/tools/make_mic_phone_wiring.py
rsvg-convert が要る。出力は manual/images/mic-phone-wiring.svg・.png と manual/マイク・イヤホン・エンコーダの配線図.pdf。
"""
import os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMG = os.path.join(ROOT, 'manual', 'images')
FONT = 'font-family="Hiragino Sans, Hiragino Kaku Gothic ProN, sans-serif"'

def load(name):
    s = open(os.path.join(IMG, name)).read()
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
    body = s[s.index('>') + 1:s.rindex('</svg>')]   # 外側の <svg> を外す
    return w, h, body

parts = [load('mic-connector-kenwood8.svg'), load('phone-jack-mj352wc.svg')]
W = max(p[0] for p in parts)
y = 80
g = []
for i, (w, h, body) in enumerate(parts):
    if i:
        g.append(f'<line x1="40" y1="{y+20}" x2="{W-40}" y2="{y+20}" stroke="#9ca3af" stroke-width="2" stroke-dasharray="10 8"/>')
        y += 40
    g.append(f'<svg x="0" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')
    y += h
H = y + 10
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="40" y="52" font-size="34" font-weight="bold">PSN_TRX V2　マイク・イヤホン・スピーカーの配線</text>
<text x="{W-40}" y="52" font-size="20" fill="#555" text-anchor="end">J7（MIC-IN）・J6（SP-OUT）</text>
{''.join(g)}
</svg>'''
out = os.path.join(IMG, 'mic-phone-wiring.svg')
open(out, 'w').write(svg)
subprocess.run(['rsvg-convert', out, '-o', os.path.join(IMG, 'mic-phone-wiring.png')], check=True)

# 2 ページ目: エンコーダ（題名を付ける）
ew, eh, ebody = load('encoder-ec11.svg')
# 配線の長さの表（enclosure/psn_trx_case.scad の部品の位置と基板の J6・J7・J10 から見積もった値）
LEN = [
    ('J7 → マイクコネクタ（MIC）', 'J7 (47, 92) → MIC (97, 20)', '約 14cm', '約 25cm'),
    ('J6 → イヤホンジャック（PHN）', 'J6 (135, 43) → PHN (121, 20)', '約 6cm', '約 20cm'),
    ('イヤホンジャック → スピーカー（2 本）', 'PHN (121, 20) → スピーカー (46, 138)', '約 26cm', '約 30cm'),
    ('J10 → エンコーダ（TUNE）', 'J10 (109, 43) → TUNE (172, 45)', '約 9cm', '約 20cm'),
]
ty = eh + 120
cols = [40, 520, 1020, 1240]
tb = [f'<text x="40" y="{ty}" font-size="28" font-weight="bold">ケースに組み込むときの配線の長さ（目安）</text>']
ty += 50
for k, h in enumerate(['配線', '部品の位置（ケースの左前角から X, Y mm）', '最短の道のり', '切る長さ（余裕込み）']):
    tb.append(f'<text x="{cols[k]}" y="{ty}" font-size="19" font-weight="bold" fill="#444">{h}</text>')
tb.append(f'<line x1="40" y1="{ty+12}" x2="{ew-40}" y2="{ty+12}" stroke="#999" stroke-width="2"/>')
for r in LEN:
    ty += 44
    for k, v in enumerate(r):
        tb.append(f'<text x="{cols[k]}" y="{ty}" font-size="20" {"font-weight=\"bold\" " if k in (0, 3) else ""}fill="#111">{v}</text>')
    tb.append(f'<line x1="40" y1="{ty+14}" x2="{ew-40}" y2="{ty+14}" stroke="#ddd" stroke-width="1.5"/>')
ty += 40
tb.append(f'<text x="40" y="{ty+20}" font-size="21" font-weight="bold" fill="#dc2626">※ 表の長さは目安です。実際に基板に取り付けるときのことを考えて、実態に合わせた配線長にしてください。</text>')
ty += 10
for t in ['・MIC・PHN・TUNE・スピーカーはふた側、J6・J7・J10 は底の基板。ふたを外して横に置けるように、ふたと基板をつなぐ 3 本は約 10cm 足してある。',
          '・ふたの上の部品どうし（イヤホンジャックとスピーカー）は一緒に動くので、たるみは少しだけ。ふた裏で LCD（X 20〜145、Y 47〜109）の左側を回る。',
          '・道のりは XY を角を曲がる道で測り、基板上の XH（基板面から約 10mm）とふた裏の端子の高さの差を足した値。',
          '・長めに切り、XH のハウジング側で長さを合わせてから圧着する。組み立て後にふたを開けないなら、ふたと基板をつなぐ 3 本は 10cm 短くてよい。']:
    ty += 36
    tb.append(f'<text x="40" y="{ty+20}" font-size="18" fill="#222">{t}</text>')
EH = ty + 60
enc = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{ew}" height="{EH}" viewBox="0 0 {ew} {EH}" {FONT}>
<rect width="{ew}" height="{EH}" fill="#fff"/>
<text x="40" y="52" font-size="34" font-weight="bold">PSN_TRX V2　ロータリーエンコーダの配線</text>
<text x="{ew-40}" y="52" font-size="20" fill="#555" text-anchor="end">J10（Encoder）</text>
<svg x="0" y="80" width="{ew}" height="{eh}" viewBox="0 0 {ew} {eh}">{ebody}</svg>
{''.join(tb)}
</svg>'''
enc_p = os.path.join(IMG, 'encoder-ec11-page.svg')
open(enc_p, 'w').write(enc)

# A4 縦、余白 10mm、幅いっぱいに（ページごとに同じ大きさで）
pw, ph, m = 210, 297, 10
iw = pw - 2 * m
assert iw * H / W <= ph - 2 * m, '縦に収まらない'
pdf = os.path.join(ROOT, 'manual', 'マイク・イヤホン・エンコーダの配線図.pdf')
# rsvg-convert は複数の SVG を 1 ページずつにする。-w だけ渡して縦横比を保つ
subprocess.run(['rsvg-convert', '-f', 'pdf', '--page-width', f'{pw}mm', '--page-height', f'{ph}mm',
                '--left', f'{m}mm', '--top', f'{m}mm', '-w', f'{iw}mm', out, enc_p, '-o', pdf], check=True)
os.remove(enc_p)
print(os.path.relpath(out, ROOT)); print(os.path.relpath(pdf, ROOT))
