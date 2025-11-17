#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试登录功能
"""

import sys
sys.path.insert(0, '.')

from src.browser.automation import BrowserAutomation
import time

def test_login():
    """测试登录功能"""
    print("🔍 开始测试登录功能...")

    browser = BrowserAutomation()

    try:
        if not browser.setup_browser():
            print("❌ 浏览器启动失败")
            return False

        print("✅ 浏览器启动成功")

        if browser.login():
            print("✅ 登录成功!")
            print("🌐 当前页面:", browser.driver.current_url)
            print("📄 页面标题:", browser.driver.title)

            # 等待5秒让您看到登录结果
            print("⏰ 等待5秒后关闭浏览器...")
            time.sleep(5)

            browser.close_browser()
            return True
        else:
            print("❌ 登录失败")
            browser.close_browser()
            return False

    except Exception as e:
        print(f"❌ 测试过程中发生异常: {e}")
        browser.close_browser()
        return False

if __name__ == "__main__":
    success = test_login()
    if success:
        print("🎉 登录测试通过！")
    else:
        print("💥 登录测试失败！")

    input("按回车键退出...")