#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试持久化登录状态功能
第一次运行会登录，第二次运行应该直接保持登录状态
"""

import sys
import os
sys.path.insert(0, '.')

from src.browser.automation import BrowserAutomation
from src.config import config
import time

def test_persistent_login():
    """测试持久化登录状态"""
    print("🍪 测试持久化登录状态功能...")
    print("   第一次运行：需要登录")
    print("   第二次运行：应该保持登录状态")
    print("   第三次运行：验证状态持久化")

    # 设置测试用的盘点ID
    os.environ['INVENTORY_ID'] = '58857'

    print(f"\n📋 测试配置:")
    print(f"   目标页面: {config.audit_url}")
    print(f"   用户数据目录: {os.path.abspath('browser_data')}")

    browser = BrowserAutomation()

    try:
        print("\n🚀 启动浏览器（使用持久化用户数据）...")
        if not browser.setup_browser():
            print("❌ 浏览器启动失败")
            return False

        print("✅ 浏览器启动成功")

        print("\n🎯 测试智能导航（应该检测登录状态）...")
        start_time = time.time()

        if browser.smart_navigate_to_audit_page():
            end_time = time.time()
            navigation_time = end_time - start_time

            print("✅ 智能导航成功!")
            print(f"🌐 最终页面: {browser.driver.current_url}")
            print(f"📄 页面标题: {browser.driver.title}")
            print(f"⏱️  导航耗时: {navigation_time:.2f} 秒")

            # 检查登录状态
            current_url = browser.driver.current_url
            if 'login' in current_url.lower():
                print("🔐 当前在登录页面 - 需要登录")
            elif str(config.inventory_id) in current_url:
                print("🎉 已成功到达审核页面 - 保持登录状态！")
                print("✅ 持久化登录功能工作正常！")
            else:
                print(f"⚠️  未知页面状态: {current_url}")

            # 等待5秒让您查看结果
            print("\n⏰ 等待5秒...")
            time.sleep(5)

            browser.close_browser()
            return True
        else:
            print("❌ 智能导航失败")
            browser.close_browser()
            return False

    except Exception as e:
        print(f"❌ 测试过程中发生异常: {e}")
        browser.close_browser()
        return False

def show_instructions():
    """显示测试说明"""
    print("="*70)
    print("🍪 持久化登录状态测试说明")
    print("="*70)
    print()
    print("📋 测试步骤：")
    print("1. 第一次运行此脚本 -> 需要登录")
    print("2. 等待登录完成后关闭脚本")
    print("3. 第二次运行此脚本 -> 应该直接访问审核页面")
    print("4. 第三次运行验证状态持久化")
    print()
    print("🎯 预期效果：")
    print("- 第一次：登录耗时较长（10-20秒）")
    print("- 第二次：直接访问（2-5秒）")
    print("- 第三次：保持快速访问")
    print()
    print("📁 用户数据将保存在 ./browser_data 目录中")
    print()
    print("="*70)

if __name__ == "__main__":
    show_instructions()

    input("\n按回车键开始测试...")

    success = test_persistent_login()

    print("\n" + "="*70)
    if success:
        print("🎉 持久化登录测试完成！")
        print("💡 请再次运行此脚本验证登录状态是否保持")
    else:
        print("💥 测试失败！")
    print("="*70)

    print("\n按回车键退出...")
    input()