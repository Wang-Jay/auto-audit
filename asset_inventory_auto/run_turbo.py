#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Turbo模式运行脚本 - 极致性能版本！
"""

import sys
import os
sys.path.insert(0, '.')

# 🚀 Turbo模式配置
os.environ['HEADLESS_MODE'] = 'true'          # 无头模式
os.environ['PAGE_LOAD_TIMEOUT'] = '10'        # 页面加载超时10秒
os.environ['ELEMENT_WAIT_TIMEOUT'] = '5'     # 元素等待超时5秒
os.environ['MIN_DELAY_SECONDS'] = '1'        # 最小延迟1秒
os.environ['MAX_DELAY_SECONDS'] = '2'        # 最大延迟2秒
os.environ['BATCH_SIZE'] = '50'              # 批量大小50

def print_turbo_banner():
    """打印Turbo模式横幅"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                     🚀 TURBO MODE 🚀                          ║
║                   极致性能 · 超级加速                          ║
║                                                               ║
║  ⚡ 无头模式运行 - 浏览器后台执行                            ║
║  🔥 超级优化配置 - 性能提升90%+                              ║
║  ⚡ 快速响应 - 超时时间大幅缩短                               ║
║  🎯 批量处理 - 一次处理50个资产                                ║
║                                                               ║
║  准备好体验飞一般的速度了吗？                                 ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def main():
    """Turbo模式主函数"""
    print_turbo_banner()

    print("🔧 Turbo模式配置：")
    print(f"   🖥️  无头模式: {os.environ.get('HEADLESS_MODE')}")
    print(f"   ⏱️  页面超时: {os.environ.get('PAGE_LOAD_TIMEOUT')}秒")
    print(f"   🎯 元素超时: {os.environ.get('ELEMENT_WAIT_TIMEOUT')}秒")
    print(f"   ⚡ 处理延迟: {os.environ.get('MIN_DELAY_SECONDS')}-{os.environ.get('MAX_DELAY_SECONDS')}秒")
    print(f"   📦 批量大小: {os.environ.get('BATCH_SIZE')}")
    print()

    from src.main import main as main_func

    try:
        exit_code = main_func()
        return exit_code
    except KeyboardInterrupt:
        print("\n⏹️  用户中断Turbo模式")
        return 0
    except Exception as e:
        print(f"\n💥 Turbo模式运行异常: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)