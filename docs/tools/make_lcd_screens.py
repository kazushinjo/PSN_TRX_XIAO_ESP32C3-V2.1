# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 JA6FUF (kazushinjo)
"""README の「LCD の表示」の画像を作る（Nextion Editor のシミュレータで表示させて取り込む）。

スケッチ（PSN_TRX_XIAO_ESP32C3.ino の updateDisplay・drawStepMark・drawNeedle・updateMeter）が
LCD に送るのと同じ命令を場面ごとに作り、シミュレータの Instruction Input Area に貼り付けて
Run all commands を押し、表示部分を取り込んで docs/images/lcd/<場面>.png に保存する。

使い方（Windows、pywinauto・pywin32・Pillow の入った Python で）:
  1. Nextion Editor 1.68.2 で PSN_TRX_XIAO_ESP32C3/nextion/PSN_TRX_K035.HMI を開き、Debug でシミュレータを開く
  2. python docs/tools/make_lcd_screens.py [場面名 ...]（省略すると全部）
  am・out_of_band・no_tx は docs/images/lcd_am.png・lcd_am_out_of_band.png・lcd_no_tx.png に保存する（操作説明書などから参照）。
  シミュレータの位置は、Windows の表示倍率 125%（480x320 が 599x399 で表示）・ウィンドウの既定の配置で合わせてある。
"""
import math, os, time, sys
import win32clipboard
from PIL import ImageGrab
from pywinauto import Desktop, mouse, keyboard

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'lcd')
WHITE, RED, GREEN = 65535, 63488, 2016
PIV_X, PIV_Y, R0, R1, ANG_L, ANG_R, S9 = 168, 318, 50, 160, 135.0, 45.0, 0.6

def meter_pos(db):                         # meterPos()
    p = (db + 54) / 54 * S9 if db <= 0 else S9 + db / 60 * (1 - S9)
    return int(min(max(p, 0), 1) * 1000 + 0.5)
def pt(pos, r):
    a = (ANG_L + pos / 1000 * (ANG_R - ANG_L)) * math.pi / 180
    return PIV_X + int(r * math.cos(a)), PIV_Y - int(r * math.sin(a))
def needle(db, peak_db=None):              # drawNeedle()
    c = ['picq 16,112,305,181,0']
    pos = meter_pos(db)
    (x0, y0), (x1, y1) = pt(pos, R0), pt(pos, R1)
    c += [f'line {x0+d},{y0},{x1+d},{y1},0' for d in (0, 1)]
    if peak_db is not None:
        pp = meter_pos(peak_db)
        (a0, b0), (a1, b1) = pt(pp, R1 - 25), pt(pp, R1)
        c += [f'line {a0+d},{b0},{a1+d},{b1},63488' for d in (0, 1)]
    return c
def step_mark(col):                        # drawStepMark()  col: 10Hz=8 100Hz=7 1k=5 10k=4 100k=3
    return ['picq 16,72,240,3,0', f'fill {16+col*24+2},72,20,3,65535']

def screen(t0='50.150.000 MHz', t0c=WHITE, t1='SSB', t3='S7', t4='AGC FAST', t4c=WHITE,
           t5='', t6='AGC -12dB', t6c=WHITE, t7='13.8V', t7c=GREEN, meter=(-12, 0), col=5):
    c = ['page 0', f't0.pco={t0c}', f't0.txt="{t0}"']
    if col is not None: c += step_mark(col)
    c += [f't7.pco={t7c}', f't7.txt="{t7}"', f't1.txt="{t1}"', f't5.txt="{t5}"',
          't2.txt="6m PSN TRX"', f't3.txt="{t3}"', f't4.pco={t4c}', f't4.txt="{t4}"',
          f't6.pco={t6c}', f't6.txt="{t6}"']
    if meter is not None: c += needle(*meter)
    return c

SCENES = {
 'welcome':     ['page 0', 't0.txt="Hello 6m World"', 't1.txt="50MHz PSN SSB TRX V2.1"', 't2.txt="6m PSN TRX"',
                 't3.txt=""', 't4.txt=""', 't5.txt=""', 't6.txt=""', 't7.txt=""'] + needle(0),
 'rx':          screen(),
 'rx_rit_lock': screen(t1='SSB  LOCK', t5='RIT +0.25k', t3='S9+20', t6='AGC -21dB', meter=(20, None)),
 'tx':          screen(t3='ALC 6dB', t4='TX', t4c=RED, t6='TX 0:42', t7='13.2V', meter=(6, None)),
 'tx_long':     screen(t3='ALC 4dB', t4='TX', t4c=RED, t6='TX 3:05', t6c=RED, t7='13.1V', meter=(4, None)),
 'am':          screen(t0='51.050.000 MHz', t1='AM', t4='AGC SLOW', t6='AGC -6dB', meter=(-12, None)),
 'out_of_band': screen(t0='50.620.000 MHz', t0c=RED, t1='AM', t4='AGC SLOW', t6='AGC -6dB', meter=(-12, None)),
 'low_voltage': screen(t7='11.2V', t7c=RED, meter=(-18, None)),
 'hold_menu':   screen(t1='> MENU', meter=(-12, None)),
 'hold_rit':    screen(t1='> RIT CLEAR', t5='RIT +0.25k', meter=(-12, None)),
 'hold_max':    screen(t1='> MAX 54.000 MHz', meter=(-12, None)),
 'max_notice':  screen(t1='MAX 54.000 MHz', meter=(-12, None)),
 'menu':        screen(t1='MENU > AGC', meter=(-12, None)),
 'edit_agc':    screen(t1='> AGC SLOW [OK]', meter=(-12, None)),
 'edit_rit':    screen(t1='MENU > RIT', t5='RIT +0.25k', meter=(-12, None)),
 'edit_step':   screen(t1='MENU > STEP', meter=(-12, None), col=7),
 'no_tx':       screen(t0='50.000.000 MHz', t0c=RED, t1='AM', t3='', t4='NO TX', t4c=RED, t6='BAND OUT', t6c=RED, meter=(-60, None)),   # V2.1: アマチュアバンドの外で PTT
 'band_plan':   screen(t1='> 50.070-51.000 NARROW', meter=(-12, None)),
}

def clip(text):
    win32clipboard.OpenClipboard(); win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardText(text, win32clipboard.CF_UNICODETEXT); win32clipboard.CloseClipboard()

sim = [w for w in Desktop(backend='win32').windows() if w.window_text() == 'Nextion Editor' and w.is_visible()][0]
r = sim.rectangle(); L, T = r.left, r.top
DISP = (L + 388, T + 189, L + 987, T + 588)       # 480x320 が 125% で 599x399
INPUT = (L + 290, T + 785)
RUNALL = (L + 513, T + 857)
names = sys.argv[1:] or list(SCENES)
for name in names:
    sim.set_focus(); time.sleep(0.3)
    mouse.click(coords=INPUT); time.sleep(0.2)
    keyboard.send_keys('^a{DELETE}'); time.sleep(0.2)
    clip('\r\n'.join(SCENES[name])); keyboard.send_keys('^v'); time.sleep(0.4)
    mouse.click(coords=RUNALL); time.sleep(2.5)
    mouse.move(coords=(L + 1300, T + 300))
    path = os.path.join(OUT, name + '.png')
    named = {'am': 'lcd_am.png', 'out_of_band': 'lcd_am_out_of_band.png', 'no_tx': 'lcd_no_tx.png'}
    if name in named:
        path = os.path.join(os.path.dirname(OUT), named[name])
    ImageGrab.grab(bbox=DISP).save(path)
    print('saved', name)
