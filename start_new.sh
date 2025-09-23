#!/bin/bash

# 激活虚拟环境
source venv/bin/activate

# 启动AI工具集应用
echo "启动AI工具集..."
echo "功能包括："
echo "  - 背景移除工具 (主页)"
echo "  - 文本生成图片 (/text-to-image)"
echo "访问 http://localhost:8080 来使用应用"
echo "按 Ctrl+C 停止应用"
echo ""

python run.py
