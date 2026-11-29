"""配線図で使う JST XH コネクタ（2.5mm ピッチ）の絵。make_mic_connector.py などから読み込む。

基板側はベース付ポスト B?B-XH-A（トップ型）、ケーブル側はハウジング XHP-?（コンタクト SXH-001T-P0.6）。
ハウジングには「回路 No.1 の表示」（▲）があり、これを基板の四角いパッド（1 番）に合わせる。
"""


def xh(x, y, ref, rows):
    """ハウジングを電線を入れる側から見た絵と、各電線の行き先。

    rows: 1 番から順に (色, 文字)。電線は右へ引き出して文字を並べる。
    戻り値: (svg 文字列, 絵の下端の y)
    """
    n = len(rows)
    pitch = 50
    w = n * pitch + 20
    s = [f'<text x="{x}" y="{y-16}" font-size="19" font-weight="bold" fill="#111">{ref} ケーブル側 XHP-{n}（電線側から）</text>',
         f'<rect x="{x}" y="{y}" width="{w}" height="60" rx="5" fill="#f5f5ef" stroke="#111" stroke-width="3"/>']
    xl = x + w + 24
    bottom = y
    for i, (c, t) in enumerate(rows):
        cx = x + 35 + i * pitch
        s.append(f'<rect x="{cx-15}" y="{y+12}" width="30" height="30" fill="#fff" stroke="#555" stroke-width="2"/>')
        s.append(f'<text x="{cx}" y="{y+33}" font-size="16" font-weight="bold" text-anchor="middle" fill="#111">{i+1}</text>')
        # 左の電線ほど下まで下ろしてから右へ（線が交わらない）
        wy = y + 92 + (n - 1 - i) * 34
        s.append(f'<polyline points="{cx},{y+42} {cx},{wy} {xl-6},{wy}" fill="none" stroke="{c}" stroke-width="5" stroke-linejoin="round"/>')
        s.append(f'<text x="{xl}" y="{wy+7}" font-size="19" font-weight="bold" fill="{c if c != "#111" else "#111"}">{i+1}  {t}</text>')
        bottom = max(bottom, wy)
    # 回路 No.1 の表示
    cx1 = x + 35
    s.append(f'<polygon points="{cx1-9},{y+57} {cx1+9},{y+57} {cx1},{y+46}" fill="#dc2626"/>')
    s.append(f'<text x="{x+w+10}" y="{y+24}" font-size="16" fill="#dc2626" font-weight="bold">▲ が 1 番</text>')
    return ''.join(s), bottom + 20
