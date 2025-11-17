#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用Turbo配置运行
"""

import sys
import os
from dotenv import load_dotenv

# 加载Turbo配置
load_dotenv('.env.turbo')

sys.path.insert(0, '.')

from src.main import main

if __name__ == "__main__":
    print("🚀 使用Turbo配置运行...")
    print("⚡ 已加载 .env.turbo 配置文件")
    print("🔥 无头模式 + 超级优化 + 快速响应")
    print("="*50)

    exit_code = main()
    sys.exit(exit_code)