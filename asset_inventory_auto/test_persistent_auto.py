#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动测试持久化登录状态功能
"""

import sys
import os
sys.path.insert(0, '.')

from src.browser.automation import BrowserAutomation
from src.config import config
import time

def test_persistent_login_auto():
    """自动测试持久化登录状态"""
    print("🍪 自动测试持久化登录状态功能...")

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
                login_result = browser.login()
                if login_result:
                    print("✅ 登录成功！用户数据已保存")
                    # 登录后再次访问审核页面
                    browser.smart_navigate_to_audit_page()
                else:
                    print("❌ 登录失败")
            elif str(config.inventory_id) in current_url:
                print("🎉 已成功到达审核页面 - 保持登录状态！")
                print("✅ 持久化登录功能工作正常！")
            else:
                print(f"⚠️  未知页面状态: {current_url}")

            # 等待3秒让您查看结果
            print("\n⏰ 等待3秒...")
            time.sleep(3)

            browser.close_browser()
            return True
        else:
            print("❌ 智能导航失败")
            browser.close_browser()
            return False

    except Exception as e:
        print(f"❌ 测试过程中发生异常: {e}")
        try:
            browser.close_browser()
        except:
            pass
        return False

if __name__ == "__main__":
    print("="*70)
    print("🍪 持久化登录状态自动测试")
    print("="*70)
    print()
    print("📋 测试说明：")
    print("- 如果是第一次运行，会自动登录并保存状态")
    print("- 如果是第二次运行，应该直接访问审核页面")
    print("- 用户数据保存在 ./browser_data 目录中")
    print("="*70)

    success = test_persistent_login_auto()

    print("\n" + "="*70)
    if success:
        print("🎉 持久化登录测试完成！")
        print("💡 再次运行此脚本验证登录状态是否保持")
    else:
        print("💥 测试失败！")
    print("="*70)