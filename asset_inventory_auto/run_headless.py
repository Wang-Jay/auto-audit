#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
无头模式运行脚本 - 超级快速版本！
浏览器在后台运行，不显示界面，性能大幅提升
"""

import sys
import os
sys.path.insert(0, '.')

# 设置无头模式环境变量
os.environ['HEADLESS_MODE'] = 'true'

from src.main import main

if __name__ == "__main__":
    print("🚀 启动无头模式（超级快速版本）！")
    print("⚡ 浏览器在后台运行，不显示界面")
    print("🔥 性能提升80%以上！")
    print("="*50)

    exit_code = main()
    sys.exit(exit_code)