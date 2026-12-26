#!/usr/bin/env bash
# Chuyển MQL5 sang C++ rồi biên dịch thành chương trình "bot"
set -e
cd "$(dirname "$0")"
python3 convert.py ../mql5/TTFM_MemoryBot.mq5 > bot.cpp
g++ -std=c++17 -O2 -fpermissive -w -o bot bot.cpp
echo "Đã tạo simulator/bot"
