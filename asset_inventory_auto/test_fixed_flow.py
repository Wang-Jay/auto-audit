#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的流程
"""

import sys
sys.path.insert(0, '.')

from src.browser.automation import BrowserAutomation
from src.config import config
import time

def test_fixed_flow():
    """测试修复后的流程"""
    print("🔍 测试修复后的登录和导航流程...")

    # 设置测试用的盘点ID
    import os
    os.environ['INVENTORY_ID'] = '58857'

    browser = BrowserAutomation()

    try:
        print(f"📋 测试配置:")
        print(f"   登录页面: {config.login_url}")
        print(f"   盘点页面: {config.inventory_detail_url}")
        print(f"   盘点ID: {config.inventory_id}")

        if not browser.setup_browser():
            print("❌ 浏览器启动失败")
            return False

        print("✅ 浏览器启动成功")

        print("\n🚀 开始登录测试...")
        if browser.login():
            print("✅ 登录成功!")
            print(f"🌐 当前页面: {browser.driver.current_url}")
            print(f"📄 页面标题: {browser.driver.title}")

            print("\n🚀 开始导航测试...")
            if browser.navigate_to_inventory_detail():
                print("✅ 导航成功!")
                print(f"🌐 最终页面: {browser.driver.current_url}")
                print(f"📄 页面标题: {browser.driver.title}")

                # 检查是否在正确的盘点页面
                if str(config.inventory_id) in browser.driver.current_url:
                    print(f"✅ 成功到达盘点ID {config.inventory_id} 的页面")
                else:
                    print(f"⚠️  页面URL中未找到盘点ID {config.inventory_id}")

                # 等待5秒让您看到结果
                print("\n⏰ 等待5秒后关闭浏览器...")
                time.sleep(5)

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
    success = test_fixed_flow()
    if success:
        print("\n🎉 流程测试通过！")
    else:
        print("\n💥 流程测试失败！")

    input("按回车键退出...")