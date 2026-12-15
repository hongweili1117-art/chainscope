#!/bin/bash
cd "$(dirname "$0")"
echo "正在更新行情数据并生成简报..."
python3 run_update.py
echo ""
read -p "按回车关闭"
