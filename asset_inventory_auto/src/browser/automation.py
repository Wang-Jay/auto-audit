"""
浏览器自动化核心模块
基于Selenium的网页操作自动化

使用方法：
from src.browser.automation import BrowserAutomation

browser = BrowserAutomation()
browser.login()
browser.navigate_to_inventory_detail()
"""

import time
import os
import logging
from typing import Optional, List, Dict, Any
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from src.config import config

logger = logging.getLogger(__name__)


class BrowserAutomation:
    """浏览器自动化类"""

    def __init__(self):
        """初始化浏览器自动化实例"""
        self.driver = None
        self.wait = None
        self.is_logged_in = False

    def setup_browser(self) -> bool:
        """
        设置和启动浏览器

        Returns:
            bool: 设置是否成功
        """
        try:
            logger.info("正在启动浏览器...")

            # 配置Chrome选项（性能优化版）
            chrome_options = Options()

            if config.headless_mode:
                chrome_options.add_argument('--headless')
                logger.info("启用无头模式")

            # 🚀 超级性能优化配置
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--disable-extensions')
            chrome_options.add_argument('--disable-plugins')
            chrome_options.add_argument('--disable-background-timer-throttling')
            chrome_options.add_argument('--disable-backgrounding-occluded-windows')
            chrome_options.add_argument('--disable-renderer-backgrounding')
            chrome_options.add_argument('--disable-web-security')
            chrome_options.add_argument('--allow-running-insecure-content')

            # 🔥 超级加速配置
            chrome_options.add_argument('--disable-software-rasterizer')
            chrome_options.add_argument('--disable-background-networking')
            chrome_options.add_argument('--disable-default-apps')
            chrome_options.add_argument('--disable-sync')
            chrome_options.add_argument('--disable-translate')
            chrome_options.add_argument('--hide-scrollbars')
            chrome_options.add_argument('--mute-audio')
            chrome_options.add_argument('--no-first-run')
            chrome_options.add_argument('--disable-infobars')
            chrome_options.add_argument('--disable-notifications')
            chrome_options.add_argument('--disable-popup-blocking')

            # 💾 内存优化
            chrome_options.add_argument('--memory-pressure-off')
            chrome_options.add_argument('--max_old_space_size=4096')
            chrome_options.add_argument('--optimize-for-size')
            chrome_options.add_argument('--single-process')  # 单进程模式

            # 🌐 网络优化
            chrome_options.add_argument('--dns-prefetch-disable')
            chrome_options.add_argument('--disable-features=TranslateUI,VizDisplayCompositor')
            chrome_options.add_argument('--disable-ipc-flooding-protection')
            chrome_options.add_argument('--disable-logging')  # 禁用日志
            chrome_options.add_argument('--silent')

            # 较小的窗口尺寸提高性能
            chrome_options.add_argument('--window-size=1366,768')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')

            # 用户数据目录 - 保持登录状态！
            import os
            user_data_dir = os.path.abspath('browser_data')
            chrome_options.add_argument(f'--user-data-dir={user_data_dir}')
            logger.info(f"🍪 使用用户数据目录保存登录状态: {user_data_dir}")

            # 隐藏自动化特征
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_experimental_option('prefs', {
                'profile.default_content_setting_values.notifications': 2,
                'profile.default_content_settings.popups': 2,
                'profile.managed_default_content_settings.images': 1,  # 允许图片，但可以选择禁用
            })

            # 设置用户代理
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

            # 创建WebDriver实例，添加架构检测
            try:
                # 尝试使用ChromeDriverManager自动下载和管理驱动
                from webdriver_manager.chrome import ChromeDriverManager
                from webdriver_manager.core.utils import ChromeType
                service = Service(ChromeDriverManager(chrome_type=ChromeType.CHROMIUM).install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e:
                logger.warning(f"ChromeDriverManager方式失败: {e}")
                # 尝试使用系统PATH中的chromedriver
                try:
                    self.driver = webdriver.Chrome(options=chrome_options)
                    logger.info("使用系统PATH中的ChromeDriver")
                except Exception as e2:
                    logger.error(f"系统ChromeDriver也失败: {e2}")
                    # 最后尝试指定路径
                    import platform
                    if platform.system() == "Darwin":  # macOS
                        possible_paths = [
                            os.path.expanduser("~/bin/chromedriver"),
                            "/usr/local/bin/chromedriver",
                            "/opt/homebrew/bin/chromedriver",
                            "/Applications/Google Chrome.app/Contents/MacOS/chromedriver"
                        ]
                        for path in possible_paths:
                            try:
                                service = Service(path)
                                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                                logger.info(f"使用ChromeDriver路径: {path}")
                                break
                            except:
                                continue
                        else:
                            raise Exception("所有ChromeDriver路径都失败")
                    else:
                        raise e2

            # 设置超时时间
            self.driver.set_page_load_timeout(config.page_load_timeout)
            self.wait = WebDriverWait(self.driver, config.element_wait_timeout)

            # 设置隐式等待
            self.driver.implicitly_wait(config.element_wait_timeout)

            logger.info("浏览器启动成功")
            return True

        except WebDriverException as e:
            logger.error(f"浏览器启动失败: {e}")
            return False
        except Exception as e:
            logger.error(f"设置浏览器时发生异常: {e}")
            return False

    def login(self) -> bool:
        """
        登录易盘点网站

        Returns:
            bool: 登录是否成功
        """
        try:
            if not self.driver:
                if not self.setup_browser():
                    return False

            logger.info(f"正在登录易盘点网站: {config.login_url}")

            # 访问登录页面
            self.driver.get(config.login_url)

            # 等待页面加载
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(2)  # 额外等待确保页面完全加载

            # 查找用户名输入框
            username_selectors = [
                'input[name="account"]',
                'input[placeholder*="登录账号"]',
                'input[placeholder*="手机号码"]',
                'input[placeholder*="用户名"]',
                'input[placeholder*="邮箱"]',
                'input[type="email"]',
                'input[name="username"]',
                'input[name="email"]',
                '#username',
                '#email'
            ]

            username_input = self._find_element_by_selectors(username_selectors)
            if not username_input:
                logger.error("未找到用户名输入框")
                return False

            # 输入用户名
            self._human_type(username_input, config.epandian_username)
            logger.info("用户名输入完成")

            # 查找密码输入框
            password_selectors = [
                'input[placeholder*="密码"]',
                'input[type="password"]',
                'input[name="password"]',
                '#password'
            ]

            password_input = self._find_element_by_selectors(password_selectors)
            if not password_input:
                logger.error("未找到密码输入框")
                return False

            # 输入密码
            self._human_type(password_input, config.epandian_password)
            logger.info("密码输入完成")

            # 查找登录按钮
            login_button = self._find_login_button()
            if not login_button:
                logger.error("未找到登录按钮")
                return False

            # 点���登录按钮
            self._human_click(login_button)
            logger.info("已点击登录按钮")

            # 等待登录完成（检查是否跳转到其他页面或出现登录成功标识）
            logger.info("等待登录完成...")

            # 增加等待时间，确保登录过程完全完成
            max_wait_time = 30  # 最多等待30秒
            wait_interval = 2   # 每2秒检查一次
            waited_time = 0

            while waited_time < max_wait_time:
                time.sleep(wait_interval)
                waited_time += wait_interval

                if self._check_login_success():
                    self.is_logged_in = True
                    logger.info(f"登录成功（耗时{waited_time}秒）")

                    # 登录成功后，立即跳转到审核页面
                    logger.info("登录成功，立即跳转到审核页面...")
                    self.driver.get(config.audit_url)
                    time.sleep(3)  # 等待页面跳转完成

                    return True

                logger.debug(f"等待登录中...已等待{waited_time}秒")

            logger.error("登录超时或失败")
            return False

        except TimeoutException:
            logger.error("登录超时")
            return False
        except Exception as e:
            logger.error(f"登录过程中发生异常: {e}")
            return False

    def smart_navigate_to_audit_page(self) -> bool:
        """
        智能导航到审核页面：先尝试直接访问，如果被踢出再登录

        Returns:
            bool: 导航是否成功
        """
        try:
            logger.info("🎯 智能导航策略：先尝试直接访问审核页面...")

            # 第一步：直接尝试访问审核页面
            logger.info(f"📄 直接访问审核页面: {config.audit_url}")
            self.driver.get(config.audit_url)

            # 等待页面加载
            time.sleep(3)

            # 检查是否需要登录
            if self._check_if_login_needed():
                logger.info("🔐 检测到需要登录，开始自动登录...")
                if self.login():
                    logger.info("✅ 登录成功，重新导航到审核页面")
                    # 登录后再次访问审核页面
                    self.driver.get(config.audit_url)
                    time.sleep(3)
                else:
                    logger.error("❌ 登录失败")
                    return False

            # 检查是否成功到达审核页面
            if self._check_audit_page():
                logger.info("🎉 智能导航成功：已到达资产审核页面")
                self.is_logged_in = True
                return True
            else:
                logger.warning("⚠️ 页面状态异常，尝试刷新...")
                self.driver.refresh()
                time.sleep(3)

                if self._check_audit_page():
                    logger.info("✅ 刷新后成功到达审核页面")
                    self.is_logged_in = True
                    return True
                else:
                    logger.error("❌ 无法到达审核页面")
                    return False

        except Exception as e:
            logger.error(f"智能导航过程中发生异常: {e}")
            return False

    def navigate_to_inventory_detail(self) -> bool:
        """
        导航到资产盘点详情页面（兼容性方法）

        Returns:
            bool: 导航是否成功
        """
        return self.smart_navigate_to_audit_page()

    def set_filter_conditions(self) -> bool:
        """
        设置筛选条件：已盘 + 未审核

        Returns:
            bool: 设置是否成功
        """
        try:
            logger.info("正在设置筛选条件...")

            # 查找筛选条件下拉框或按钮
            filter_selectors = [
                'select[name="status"]',
                'select[name="audit_status"]',
                '.filter-select',
                '.status-filter'
            ]

            # 设置"已盘"状态
            inventory_status_selectors = [
                'select[name="inventory_status"]',
                '#inventory_status',
                '.inventory-status-select'
            ]

            inventory_status = self._find_element_by_selectors(inventory_status_selectors)
            if inventory_status:
                self._select_by_text(inventory_status, "已盘")
                logger.info("已设置盘点状态为：已盘")
            else:
                logger.warning("未找到盘点状态筛选条件，跳过")

            # 设置"未审核"状态
            audit_status_selectors = [
                'select[name="audit_status"]',
                '#audit_status',
                '.audit-status-select'
            ]

            audit_status = self._find_element_by_selectors(audit_status_selectors)
            if audit_status:
                self._select_by_text(audit_status, "未审核")
                logger.info("已设置审核状态为：未审核")
            else:
                logger.warning("未找到审核状态筛选条件，跳过")

            # 点击搜索/筛选按钮
            search_button_selectors = [
                'button:contains("搜索")',
                'button:contains("筛选")',
                'button:contains("查询")',
                '.search-btn',
                '.filter-btn',
                'button[type="submit"]'
            ]

            search_button = self._find_element_by_selectors(search_button_selectors)
            if search_button:
                self._human_click(search_button)
                logger.info("已执行筛选")
                time.sleep(2)

            logger.info("筛选条件设置完成")
            return True

        except Exception as e:
            logger.error(f"设置筛选条件时发生异常: {e}")
            return False

    def set_page_size(self, size: int = 100) -> bool:
        """
        设置每页显示数量

        Args:
            size: 每页显示数量

        Returns:
            bool: 设置是否成功
        """
        try:
            logger.info(f"正在设置每页显示数量为: {size}")

            # 查找分页大小选择器
            page_size_selectors = [
                'select[name="pageSize"]',
                'select[name="page_size"]',
                '.page-size-select',
                '.pagesize-select'
            ]

            page_size_select = self._find_element_by_selectors(page_size_selectors)
            if page_size_select:
                self._select_by_value(page_size_select, str(size))
                logger.info(f"已设置每页显示{size}条记录")
                time.sleep(2)
                return True
            else:
                logger.warning("未找到分页大小选择器，使用默认设置")
                return False

        except Exception as e:
            logger.error(f"设置分页大小时发生异常: {e}")
            return False

    def get_inventory_table_data(self) -> List[Dict[str, Any]]:
        """
        获取盘点表格数据

        Returns:
            表格数据列表
        """
        try:
            logger.info("正在获取盘点表格数据...")

            # 查找表格
            table_selectors = [
                'table.inventory-table',
                'table.data-table',
                '.table table',
                'table'
            ]

            table = self._find_element_by_selectors(table_selectors)
            if not table:
                logger.error("未找到盘点表格")
                return []

            # 获取表头
            headers = []
            header_row = table.find_element(By.TAG_NAME, 'thead').find_element(By.TAG_NAME, 'tr')
            for th in header_row.find_elements(By.TAG_NAME, 'th'):
                headers.append(th.text.strip())

            logger.info(f"表格列数: {len(headers)}")

            # 获取数据行
            data_rows = []
            tbody = table.find_element(By.TAG_NAME, 'tbody')
            rows = tbody.find_elements(By.TAG_NAME, 'tr')

            for i, row in enumerate(rows):
                try:
                    cells = row.find_elements(By.TAG_NAME, 'td')
                    if len(cells) >= len(headers):
                        row_data = {}
                        for j, cell in enumerate(cells):
                            if j < len(headers):
                                row_data[headers[j]] = cell.text.strip()

                        # 添加操作按钮信息
                        row_data['row_index'] = i
                        row_data['row_element'] = row

                        data_rows.append(row_data)

                except Exception as e:
                    logger.warning(f"处理第{i}行数据时出错: {e}")
                    continue

            logger.info(f"获取到{len(data_rows)}条表格数据")
            return data_rows

        except Exception as e:
            logger.error(f"获取表格数据时发生异常: {e}")
            return []

    def click_view_image(self, row_element) -> bool:
        """
        点击查看图片按钮

        Args:
            row_element: 表格行元素

        Returns:
            bool: 点击是否成功
        """
        try:
            # 查找查看图片按钮
            view_image_selectors = [
                'button:contains("查看图片")',
                'a:contains("查看图片")',
                'button:contains("查看")',
                'a:contains("查看")',
                '.view-image-btn',
                '.view-btn',
                'button[title*="图片"]'
            ]

            # 在行内查找按钮
            for selector in view_image_selectors:
                try:
                    if ':contains(' in selector:
                        # 使用XPath查找包含文本的元素
                        text = selector.split(':contains("')[1].split('")')[0]
                        xpath = f".//*[contains(text(), '{text}')]"
                        button = row_element.find_element(By.XPATH, xpath)
                    else:
                        button = row_element.find_element(By.CSS_SELECTOR, selector)

                    if button and button.is_displayed() and button.is_enabled():
                        self._human_click(button)
                        logger.info("已点击查看图片按钮")
                        time.sleep(2)
                        return True

                except:
                    continue

            logger.warning("未找到查看图片按钮")
            return False

        except Exception as e:
            logger.error(f"点击查看图片按钮时发生异常: {e}")
            return False

    def _find_login_button(self) -> Optional[Any]:
        """专门查找登录按钮的函数"""
        try:
            # 方法1：查找ui-button标签
            try:
                # 先尝试查找包含"登录"文本的ui-button
                login_buttons = self.driver.find_elements(By.TAG_NAME, "ui-button")
                for btn in login_buttons:
                    if btn.is_displayed() and "登录" in btn.text:
                        logger.info("通过ui-button标签找到登录按钮")
                        return btn
            except:
                pass

            # 方法2：使用CSS选择器
            login_button_selectors = [
                'ui-button.btn-submit.color-default',
                'ui-button[class*="btn-submit"]',
                'button[type="submit"]',
                'input[type="submit"]',
                '.btn-login',
                '#login-btn',
                '.login-btn'
            ]

            for selector in login_button_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if element and element.is_displayed():
                        logger.info(f"通过CSS选择器找到登录按钮: {selector}")
                        return element
                except:
                    continue

            # 方法3：通过XPath查找包含登录文本的元素
            xpath_selectors = [
                "//*[contains(text(), '登录')]",
                "//*[contains(text(), '登陆')]",
                "//*[contains(text(), 'Login')]",
                "//button[contains(text(), '登录')]",
                "//ui-button[contains(text(), '登录')]"
            ]

            for xpath in xpath_selectors:
                try:
                    element = self.driver.find_element(By.XPATH, xpath)
                    if element and element.is_displayed():
                        logger.info(f"通过XPath找到登录按钮: {xpath}")
                        return element
                except:
                    continue

            # 方法4：查找包含特定class的元素
            class_selectors = [
                "btn-submit",
                "login-btn",
                "submit-btn"
            ]

            for class_name in class_selectors:
                try:
                    elements = self.driver.find_elements(By.CLASS_NAME, class_name)
                    for element in elements:
                        if element.is_displayed() and ("登录" in element.text or element.tag_name in ["button", "input"]):
                            logger.info(f"通过class找到登录按钮: {class_name}")
                            return element
                except:
                    continue

            logger.warning("所有方法都未找到登录按钮")
            return None

        except Exception as e:
            logger.error(f"查找登录按钮时发生异常: {e}")
            return None

    def _find_element_by_selectors(self, selectors: List[str], parent=None) -> Optional[Any]:
        """根据选择器列表查找元素"""
        driver = parent or self.driver

        for selector in selectors:
            try:
                if ':contains(' in selector:
                    # 处理包含文本的选择器
                    text = selector.split(':contains("')[1].split('")')[0]
                    tag = selector.split(':')[0]
                    xpath = f"//{tag}[contains(text(), '{text}')]"
                    element = driver.find_element(By.XPATH, xpath)
                else:
                    element = driver.find_element(By.CSS_SELECTOR, selector)

                if element and element.is_displayed():
                    return element

            except:
                continue

        return None

    def _human_type(self, element, text: str):
        """模拟人类打字输入"""
        element.clear()
        for char in text:
            element.send_keys(char)
            time.sleep(0.1)

    def _human_click(self, element):
        """模拟人类点击"""
        # 滚动到元素可见
        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
        time.sleep(0.5)

        # 点击元素
        element.click()
        time.sleep(0.5)

    def _select_by_text(self, select_element, text: str):
        """根据文本选择下拉框选项"""
        from selenium.webdriver.support.ui import Select
        select = Select(select_element)
        select.select_by_visible_text(text)

    def _select_by_value(self, select_element, value: str):
        """根据值选择下拉框选项"""
        from selenium.webdriver.support.ui import Select
        select = Select(select_element)
        select.select_by_value(value)

    def _check_login_success(self) -> bool:
        """检查是否登录成功"""
        try:
            # 等待一下确保页面完全加载
            time.sleep(3)

            current_url = self.driver.current_url
            logger.info(f"登录后当前URL: {current_url}")

            # 检查URL是否改变（不再在登录页面）
            if config.login_url not in current_url:
                logger.info("URL已改变，登录可能成功")
                # 进一步检查是否有登录成功的标识
                return self._check_login_indicators()

            # 即使URL还在登录页面，也可能因为重定向等原因，检查登录标识
            if self._check_login_indicators():
                logger.info("找到登录成功标识")
                return True

            logger.warning("未检测到登录成功标识")
            return False

        except Exception as e:
            logger.error(f"检查登录状态时发生异常: {e}")
            return False

    def _check_login_indicators(self) -> bool:
        """检查页面是否有登录成功的标识"""
        try:
            # 检查常见的登录成功标识
            success_indicators = [
                '.user-info',
                '.user-name',
                '.user-avatar',
                '.logout-btn',
                '.user-dropdown',
                'button:contains("退出")',
                'a:contains("退出")',
                'button:contains("注销")',
                'a:contains("注销")',
                '.user-menu',
                '[class*="user"]',
                '[class*="logout"]'
            ]

            for indicator in success_indicators:
                if self._find_element_by_selectors([indicator]):
                    logger.info(f"找到登录成功标识: {indicator}")
                    return True

            # 检查页面标题是否包含用户信息
            try:
                page_title = self.driver.title
                if "登录" not in page_title and "signin" not in page_title.lower():
                    logger.info(f"页面标题变化: {page_title}")
                    return True
            except:
                pass

            # 检查是否已经跳转到主页面或仪表板
            try:
                # 常见的页面标识
                dashboard_indicators = [
                    'dashboard',
                    'main',
                    'home',
                    'index',
                    'workbench',
                    'console'
                ]

                for indicator in dashboard_indicators:
                    if indicator in self.driver.current_url.lower():
                        logger.info(f"检测到页面跳转: {indicator}")
                        return True
            except:
                pass

            return False

        except Exception as e:
            logger.error(f"检查登录标识时发生异常: {e}")
            return False

    def _check_inventory_page(self) -> bool:
        """检查是否在审核��面（兼容性方法）"""
        return self._check_audit_page()

    def _check_audit_page(self) -> bool:
        """检查是否在审核页面"""
        try:
            current_url = self.driver.current_url
            logger.debug(f"检查页面URL: {current_url}")

            # 检查URL是否包含审核相关路径
            if 'inventory' in current_url and ('detail' in current_url or 'audit' in current_url or 'review' in current_url or 'check' in current_url):
                logger.info("URL包含审核相关关键词")
                return True

            # 检查页面是否有审核相关的元素
            audit_indicators = [
                '.audit-page',
                '.review-page',
                '.audit-table',
                '.asset-table',
                'table:contains("资产")',
                'h1:contains("审核")',
                'h1:contains("盘点")',
                '.title:contains("审核")',
                '.title:contains("盘点")',
                'button:contains("审核")',
                'button:contains("通过")',
                'button:contains("驳回")',
                'select[name*="status"]',
                'select[name*="audit"]'
            ]

            for indicator in audit_indicators:
                if self._find_element_by_selectors([indicator]):
                    logger.info(f"找到审核页面标识: {indicator}")
                    return True

            # 检查页面内容是否包含审核相关文字
            try:
                page_source = self.driver.page_source.lower()
                audit_keywords = ['审核', 'audit', 'review', '通过', '驳回', '批准', '已盘', '未审', '待审']
                found_audit_keywords = [kw for kw in audit_keywords if kw in page_source]
                if found_audit_keywords:
                    logger.info(f"页面包含审核关键词: {found_audit_keywords}")
                    return True
            except:
                pass

            logger.warning("未检测到审核页面标识")
            return False

        except Exception as e:
            logger.error(f"检查审核页面时发生异常: {e}")
            return False

    def _check_if_login_needed(self) -> bool:
        """检查是否需要登录"""
        try:
            current_url = self.driver.current_url
            logger.debug(f"检查当前URL: {current_url}")

            # 检查URL是否包含登录页面关键词
            login_indicators = ['login', 'auth', 'signin']
            if any(indicator in current_url.lower() for indicator in login_indicators):
                logger.info("URL包含登录页面关键词，需要登录")
                return True

            # 检查页面是否有登录相关的元素
            login_selectors = [
                'input[name="username"]',
                'input[name="password"]',
                'input[type="password"]',
                'input[placeholder*="用户"]',
                'input[placeholder*="密码"]',
                'input[placeholder*="账号"]',
                '.login-form',
                '#login',
                'button:contains("登录")',
                'button:contains("登陆")',
                'a:contains("登录")',
                'a:contains("登陆")'
            ]

            for selector in login_selectors:
                if self._find_element_by_selectors([selector]):
                    logger.info(f"找到登录页面元素: {selector}")
                    return True

            # 检查页面内容是否包含登录相关文字
            try:
                page_source = self.driver.page_source.lower()
                login_keywords = ['登录', 'login', 'signin', '用户名', '密码', '账号', '请登录', '请重新登录']
                found_login_keywords = [kw for kw in login_keywords if kw in page_source]
                if found_login_keywords:
                    logger.info(f"页面包含登录关键词: {found_login_keywords}")
                    return True
            except:
                pass

            # 检查是否被踢出（比如会话过期）
            try:
                page_source = self.driver.page_source.lower()
                kickout_keywords = ['会话过期', '登录超时', '请重新登录', 'session expired', 'timeout', 'unauthorized']
                found_kickout_keywords = [kw for kw in kickout_keywords if kw in page_source]
                if found_kickout_keywords:
                    logger.info(f"检测到被踢出: {found_kickout_keywords}")
                    return True
            except:
                pass

            logger.debug("未检测到需要登录的标识")
            return False

        except Exception as e:
            logger.error(f"检查是否需要登录时发生异常: {e}")
            # 如果检查过程出错，为安全起见返回True（需要登录）
            return True

    def close_browser(self):
        """关闭浏览器"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("浏览器已关闭")
            except:
                pass
            finally:
                self.driver = None
                self.is_logged_in = False

    def __del__(self):
        """析构函数，确保浏览器关闭"""
        self.close_browser()


# 测试函数
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    browser = BrowserAutomation()

    print("✅ 浏览器自动化实例创建成功")

    # 测试浏览器启动
    if browser.setup_browser():
        print("✅ 浏览器启动成功")

        # 测试登录
        if browser.login():
            print("✅ 登录成功")

            # 测试导航
            if browser.navigate_to_inventory_detail():
                print("✅ 导航成功")
            else:
                print("❌ 导航失败")
        else:
            print("❌ 登录失败")
    else:
        print("❌ 浏览器启动失败")

    print("\n注意：需要配置正确的登录信息和网络环境")