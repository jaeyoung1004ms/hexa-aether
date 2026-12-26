#!/bin/bash
# 가상 기기에서 시험판을 깔고 켜서 화면을 찍음 (CI에서 실행)
P=com.hexaaether.game.trial; O=out; A="adb shell"
shot(){ adb exec-out screencap -p > $O/$1.png; }
alive(){ $A pidof $P >/dev/null && echo "$1: 켜져 있음" || echo "$1: 꺼짐"; }
exec > >(tee $O/try.txt) 2>&1
adb install -r $O/hexa-aether-trial.apk
$A dumpsys package $P | grep -E 'permission\.|versionName|targetSdk' | sort -u
$A dumpsys package com.google.android.webview | grep -m1 versionName
$A cmd connectivity airplane-mode enable
start(){ $A am start -W -n $P/com.hexaaether.game.MainActivity | grep -E 'TotalTime|Status'; }
start; sleep 1; shot 1_start; sleep 12; shot 2_first
$A input keyevent BACK; sleep 3; shot 3_back
front(){ $A dumpsys activity activities | grep -m1 -i 'ResumedActivity' | grep -q $P && echo "$1: 앞에 떠 있음" || echo "$1: 닫힘"; }
$A input keyevent BACK; sleep 1; shot 4_back2; front '뒤로 1번'
sleep 3; $A "input keyevent BACK; sleep 0.4; input keyevent BACK"; sleep 3; front '이어서 뒤로 2번'
$A am force-stop $P; sleep 1; start; sleep 14; shot 5_again
$A input tap 540 1500; sleep 2; shot 5b_tap1; sleep 8; shot 5c_tap1_later
$A input swipe 540 1500 540 1500 120; sleep 10; shot 5d_tap2
$A input tap 900 190; sleep 6; shot 5e_skip
$A input tap 540 1880; sleep 6; shot 5f_menu_tap
$A settings put system font_scale 1.5; sleep 2; $A am force-stop $P; start; sleep 14; shot 6_bigfont
$A settings put system font_scale 1.0
$A wm size 1600x2560; $A wm density 320; sleep 3; $A am force-stop $P; start; sleep 14; shot 7_tablet
$A wm size 2560x1600; sleep 5; $A am force-stop $P; start; sleep 14; shot 8_tablet_wide; $A wm size reset; $A wm density reset
$A input keyevent HOME; sleep 2; shot 9_home
adb logcat -d | grep -iE "FATAL|AndroidRuntime|chromium|Capacitor" | tail -60 > $O/log.txt
exit 0
