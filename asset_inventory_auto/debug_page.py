#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
页面诊断工具
用于分析登录页面结构
"""

import sys
sys.path.insert(0, '.')

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time

def debug_login_page():
    """诊断登录页面"""
    print("🔍 开始诊断登录页面...")

    # 配置Chrome选项
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')

    # 设置PATH
    import os
    os.environ['PATH'] = os.path.expanduser("~/bin") + ":" + os.environ.get('PATH', '')

    try:
        # 创建WebDriver
        service = Service(os.path.expanduser("~/bin/chromedriver"))
        driver = webdriver.Chrome(service=service, options=chrome_options)

        print("✅ 浏览器启动成功")

        # 访问登录页面
        driver.get("https://www.epandian.com/views/login")
        time.sleep(5)

        print("📄 页面标题:", driver.title)
        print("🌐 页面URL:", driver.current_url)

        # 查找所有输入框
        print("\n🔍 查找输入框:")
        inputs = driver.find_elements("tag name", "input")
        for i, inp in enumerate(inputs):
            try:
                input_type = inp.get_attribute('type')
                input_name = inp.get_attribute('name')
                input_id = inp.get_attribute('id')
                input_placeholder = inp.get_attribute('placeholder')
                input_class = inp.get_attribute('class')

                print(f"   输入框 {i+1}:")
                print(f"     type: {input_type}")
                print(f"     name: {input_name}")
                print(f"     id: {input_id}")
                print(f"     placeholder: {input_placeholder}")
                print(f"     class: {input_class}")
                print(f"     是否可见: {inp.is_displayed()}")
                print()
            except Exception as e:
                print(f"   输入框 {i+1}: 获取属性失败 - {e}")

        # 查找所有按钮
        print("🔍 查找按钮:")
        buttons = driver.find_elements("tag name", "button")
        for i, btn in enumerate(buttons):
            try:
                btn_text = btn.text.strip()
                btn_type = btn.get_attribute('type')
                btn_id = btn.get_attribute('id')
                btn_class = btn.get_attribute('class')

                print(f"   按钮 {i+1}:")
                print(f"     文本: '{btn_text}'")
                print(f"     type: {btn_type}")
                print(f"     id: {btn_id}")
                print(f"     class: {btn_class}")
                print(f"     是否可见: {btn.is_displayed()}")
                print(f"     是否可点击: {btn.is_enabled()}")
                print()
            except Exception as e:
                print(f"   按钮 {i+1}: 获取属性失败 - {e}")

        # 查找所有链接（可能是登录按钮）
        print("🔍 查找可能包含'登录'的元素:")
        from selenium.webdriver.common.by import By

        login_elements = []
        # 查找包含登录文字的元素
        try:
            login_elements.extend(driver.find_elements(By.XPATH, "//*[contains(text(), '登录')]"))
            login_elements.extend(driver.find_elements(By.XPATH, "//*[contains(text(), '登陆')]"))
            login_elements.extend(driver.find_elements(By.XPATH, "//*[contains(text(), 'Login')]"))
        except:
            pass

        for i, elem in enumerate(login_elements):
            try:
                elem_text = elem.text.strip()
                elem_tag = elem.tag_name
                elem_id = elem.get_attribute('id')
                elem_class = elem.get_attribute('class')

                print(f"   登录元素 {i+1}:")
                print(f"     标签: {elem_tag}")
                print(f"     文本: '{elem_text}'")
                print(f"     id: {elem_id}")
                print(f"     class: {elem_class}")
                print(f"     是否可见: {elem.is_displayed()}")
                print()
            except Exception as e:
                print(f"   登录元素 {i+1}: 获取属性失败 - {e}")

        # 等待用户查看
        print("\n⏸️  浏览器将保持打开30秒，请您手动检查页面...")
        print("💡 请检查:")
        print("   1. 页面是否正常加载")
        print("   2. 是否有验证码")
        print("   3. 是否需要额外的登录步骤")
        print("   4. 页面结构是否与我们检测的一致")

        time.sleep(30)

        driver.quit()
        print("✅ 诊断完成")

    except Exception as e:
        print(f"❌ 诊断失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_login_page()