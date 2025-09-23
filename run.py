#!/usr/bin/env python3
"""
AI工具集启动文件
"""
import os
from app import create_app

# 创建应用实例
app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    print("启动AI工具集...")
    print("功能包括：")
    print("  - 背景移除工具 (主页)")
    print("  - 文本生成图片 (/text-to-image)")
    print("访问 http://localhost:8080 来使用应用")
    print("按 Ctrl+C 停止应用")
    print("")
    
    app.run(debug=True, host='0.0.0.0', port=8080)
