#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试智能导航功能
直接访问审核页面，被踢时自动登录
"""

import sys
import os
sys.path.insert(0, '.')

from src.browser.automation import BrowserAutomation
from src.config import config
import time

def test_smart_navigation():
    """测试智能导航功能"""
    print("🎯 测试智能导航功能...")
    print("   策略：直接访问审核页面，被踢时自动登录")

    # 设置测试用的盘点ID
    os.environ['INVENTORY_ID'] = '58857'

    print(f"\n📋 测试配置:")
    print(f"   目标审核页面: {config.audit_url}")
    print(f"   盘点ID: {config.inventory_id}")

    browser = BrowserAutomation()

    try:
        print("\n🚀 启动浏览器...")
        if not browser.setup_browser():
            print("❌ 浏览器启动失败")
            return False

        print("✅ 浏览器启动成功")

        print("\n🎯 开始智能导航测试...")
        print("   步骤1: 直接尝试访问审核页面")
        print("   步骤2: 如果被踢出，自动登录")
        print("   步骤3: 重新访问审核页面")

        start_time = time.time()

        if browser.smart_navigate_to_audit_page():
            end_time = time.time()
            navigation_time = end_time - start_time

            print("✅ 智能导航成功!")
            print(f"🌐 最终页面: {browser.driver.current_url}")
            print(f"📄 页面标题: {browser.driver.title}")
            print(f"⏱️  导航耗时: {navigation_time:.2f} 秒")

            # 检查是否在正确的审核页面
            current_url = browser.driver.current_url
            if str(config.inventory_id) in current_url:
                print(f"✅ 成功到达盘点ID {config.inventory_id} 的页面")
            else:
                print(f"⚠️  页面URL中未找到盘点ID {config.inventory_id}")
                print(f"   当前URL: {current_url}")

            # 检查页面内容
            try:
                page_source = browser.driver.page_source.lower()
                if any(keyword in page_source for keyword in ['审核', 'audit', '资产', '已盘']):
                    print("✅ 页面内容包含预期的审核/资产相关关键词")
                else:
                    print("⚠️  页面内容未找到预期的关键词")
            except:
                print("⚠️  无法获取页面内容")

            # 等待5秒让您看到结果
            print("\n⏰ 等待5秒后关闭浏览器...")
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

if __name__ == "__main__":
    success = test_smart_navigation()

    print("\n" + "="*60)
    if success:
        print("🎉 智能导航测试通过！")
        print("✅ 优化后的登录流程工作正常")
        print("✅ 无需每次都登录，提高了效率")
    else:
        print("💥 智能导航测试失败！")
        print("❌ 需要进一步调试")

    print("="*60)

    print("\n按回车键退出...")
    input()