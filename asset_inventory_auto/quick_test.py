#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试修复后的登录和导航流程
"""

import sys
import os
sys.path.insert(0, '.')

from src.browser.automation import BrowserAutomation
from src.config import config
import time

def quick_test():
    """快速测试登录和导航"""
    print("🔍 快速测试登录和导航流程...")

    # 设置测试用的盘点ID
    os.environ['INVENTORY_ID'] = '58857'

    print(f"📋 测试配置:")
    print(f"   登录页面: {config.login_url}")
    print(f"   审核页面: {config.audit_url}")
    print(f"   盘点ID: {config.inventory_id}")

    browser = BrowserAutomation()

    try:
        print("\n🚀 启动浏览器...")
        if not browser.setup_browser():
            print("❌ 浏览器启动失败")
            return False

        print("✅ 浏览器启动成功")

        print("\n🚀 开始登录测试...")
        if browser.login():
            print("✅ 登录成功!")
            print(f"🌐 当前页面: {browser.driver.current_url}")
            print(f"📄 页面标题: {browser.driver.title}")

            print("\n🚀 开始智能导航测试...")
            if browser.smart_navigate_to_audit_page():
                print("✅ 智能导航成功!")
                print(f"🌐 最终页面: {browser.driver.current_url}")
                print(f"📄 页面标题: {browser.driver.title}")

                # 检查是否在正确的审核页面
                if str(config.inventory_id) in browser.driver.current_url:
                    print(f"✅ 成功到达盘点ID {config.inventory_id} 的审核页面")
                else:
                    print(f"⚠️  页面URL中未找到盘点ID {config.inventory_id}")

                # 等待3秒让您看到结果
                print("\n⏰ 等待3秒后关闭浏览器...")
                time.sleep(3)

                browser.close_browser()
                return True
            else:
                print("❌ 导航失败")
                browser.close_browser()
                return False
        else:
            print("❌ 登录失败")
            browser.close_browser()
            return False

    except Exception as e:
        print(f"❌ 测试过程中发生异常: {e}")
        browser.close_browser()
        return False

if __name__ == "__main__":
    success = quick_test()
    if success:
        print("\n🎉 快速测试通过！")
    else:
        print("\n💥 快速测试失败！")

    print("\n按回车键退出...")
    input()