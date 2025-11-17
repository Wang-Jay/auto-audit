#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的智能导航功能
"""

import sys
import os
sys.path.insert(0, '.')

from src.core.inventory_processor import InventoryProcessor
from src.config import config
import time

def test_fixed_navigation():
    """测试修复后的智能导航"""
    print("🔧 测试修复后的智能导航功能...")
    print("   应该直接访问detail页面，而不是先登录")

    # 设置测试用的盘点ID
    os.environ['INVENTORY_ID'] = '58857'

    print(f"\n📋 测试配置:")
    print(f"   目标页面: {config.audit_url}")
    print(f"   用户数据目录: {os.path.abspath('browser_data')}")

    processor = InventoryProcessor()

    try:
        print("\n🚀 初始化处理器...")
        if not processor.initialize():
            print("❌ 处理器初始化失败")
            return False

        print("✅ 处理器初始化成功")

        print("\n🎯 测试智能导航...")
        start_time = time.time()

        if processor.login_and_navigate():
            end_time = time.time()
            navigation_time = end_time - start_time

            print("✅ 智能导航成功!")
            print(f"🌐 最终页面: {processor.browser.driver.current_url}")
            print(f"📄 页面标题: {processor.browser.driver.title}")
            print(f"⏱️  导航耗时: {navigation_time:.2f} 秒")

            # 检查是否在正确的页面
            current_url = processor.browser.driver.current_url
            if 'login' in current_url.lower():
                print("🔐 当前在登录页面 - 需要登录")
            elif str(config.inventory_id) in current_url:
                print("🎉 已成功到达审核页面！")
                if navigation_time < 10:
                    print("⚡ 快速访问成功 - 持久化登录生效！")
                else:
                    print("🐌 访问较慢 - 可能需要重新登录")
            else:
                print(f"⚠️  未知页面状态: {current_url}")

            # 等待3秒让您查看结果
            print("\n⏰ 等待3秒...")
            time.sleep(3)

            processor.cleanup()
            return True
        else:
            print("❌ 智能导航失败")
            processor.cleanup()
            return False

    except Exception as e:
        print(f"❌ 测试过程中发生异常: {e}")
        try:
            processor.cleanup()
        except:
            pass
        return False

if __name__ == "__main__":
    print("="*70)
    print("🔧 修复后的智能导航测试")
    print("="*70)
    print()
    print("📋 测试说明：")
    print("- 现在应该直接访问detail页面")
    print("- 如果有保存的登录状态，会快速访问")
    print("- 如果被踢出，会自动登录")
    print("="*70)

    success = test_fixed_navigation()

    print("\n" + "="*70)
    if success:
        print("🎉 智能导航修复成功！")
    else:
        print("💥 测试失败！")
    print("="*70)