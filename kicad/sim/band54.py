"""band.py の計算を 53.5MHz・54.0MHz まで延ばす（2026-11-29、上限を 54MHz に切り替えられるようにしたときの確認）
  使い方: kicad/sim で  python3 band54.py（Windows では PYTHONUTF8=1 を付ける。net.json が UTF-8 のため）
  回路・仮定は band.py と同じ。計算する周波数に 53.5MHz・54.0MHz を足すだけ。
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'band.py'), encoding='utf-8').read()
src = src.replace('52.5e6, 52.9e6]', '52.5e6, 52.9e6, 53.5e6, 54.0e6]')
src = src.replace('（50.07〜52.90MHz）での確認（band.py）', '（50.07〜54.00MHz）での確認（band54.py）')
exec(compile(src, os.path.join(HERE, 'band.py'), 'exec'))
