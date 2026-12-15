#!/usr/bin/env python3
# ============================================================================
#  run_web.py  ——  启动网页仪表盘
#  运行后浏览器打开 http://127.0.0.1:5000
# ============================================================================
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from web.app import app

if __name__ == "__main__":
    print("=" * 60)
    print("  ChainScope 仪表盘启动中...")
    print("  浏览器打开： http://127.0.0.1:5000")
    print("  按 Ctrl+C 停止")
    print("=" * 60)
    app.run(host="127.0.0.1", port=5000, debug=False)
