#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
审核页面诊断工具
用于分析审核页面结构
"""

import sys
sys.path.insert(0, '.')

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time
import os

def debug_audit_pages():
    """诊断审核页面结构"""
    print("🔍 开始诊断审核页面...")

    # 设置PATH
    os.environ['PATH'] = os.path.expanduser("~/bin") + ":" + os.environ.get('PATH', '')

    # 配置Chrome选项
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')

    try:
        # 创建WebDriver
        service = Service(os.path.expanduser("~/bin/chromedriver"))
        driver = webdriver.Chrome(service=service, options=chrome_options)

        print("✅ 浏览器启动成功")

        # 测试不同的审核页面URL格式
        test_urls = [
            f"https://www.epandian.com/v3/asset/inventory/58857/detail",  # 当前的盘点详情页
            f"https://www.epandian.com/v3/asset/inventory/58857/audit",   # 可能的审核页
            f"https://www.epandian.com/v3/asset/inventory/58857/review", # 可能的审核页
            f"https://www.epandian.com/v3/asset/inventory/58857/check",   # 可能的审核页
            f"https://www.epandian.com/v3/asset/inventory/58857",         # 可能的审核页
        ]

        # 模拟登录（先访问登录页）
        driver.get("https://www.epandian.com/views/login")
        time.sleep(2)

        print("\n🔍 请手动登录系统，然后按回车键继续...")
        input("登录完成后按回车键...")

        for i, url in enumerate(test_urls):
            print(f"\n🔍 测试URL {i+1}: {url}")
            try:
                driver.get(url)
                time.sleep(3)

                print(f"   页面标题: {driver.title}")
                print(f"   当前URL: {driver.current_url}")

                # 查找关键元素
                from selenium.webdriver.common.by import By

                # 查找筛选相关元素
                filter_elements = driver.find_elements(By.CSS_SELECTOR, "select, .filter, .filter-select, [name*='status'], [name*='audit']")
                print(f"   找到筛选元素: {len(filter_elements)}个")

                # 查找表格
                tables = driver.find_elements(By.TAG_NAME, "table")
                print(f"   找到表格: {len(tables)}个")

                # 查找按钮
                buttons = driver.find_elements(By.CSS_SELECTOR, "button, .btn, [type='button']")
                print(f"   找到按钮: {len(buttons)}个")

                # 检查是否包含审核相关文字
                page_source = driver.page_source.lower()
                audit_keywords = ['审核', 'audit', 'review', 'check', '批准', '通过', '驳回', '待审']
                found_keywords = [kw for kw in audit_keywords if kw in page_source]
                if found_keywords:
                    print(f"   包含审核关键词: {found_keywords}")

                # 检查是否包含状态相关文字
                status_keywords = ['已盘', '未审', '待审', '已审', '通过', '驳回']
                found_status = [kw for kw in status_keywords if kw in page_source]
                if found_status:
                    print(f"   包含状态关键词: {found_status}")

                print("   ⏸️  停留5秒查看页面...")
                time.sleep(2)

            except Exception as e:
                print(f"   ❌ 访问失败: {e}")

        print("\n💡 请手动确认哪个URL是正确的审核页面")
        input("按回车键继续...")

        driver.quit()
        print("✅ 诊断完成")

    except Exception as e:
        print(f"❌ 诊断失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_audit_pages()