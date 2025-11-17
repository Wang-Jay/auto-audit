"""
图像处理模块
处理图片下载、预处理、多图片切换等功能

使用方法：
from src.vision.image_processor import ImageProcessor

processor = ImageProcessor(driver)
images = processor.get_asset_images()
"""

import os
import time
import logging
from typing import List, Optional, Dict, Any
from PIL import Image, ImageEnhance, ImageFilter
import io
import base64
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logger = logging.getLogger(__name__)


class ImageProcessor:
    """图像处理器"""

    def __init__(self, driver: webdriver.Chrome):
        """
        初始化图像处理器

        Args:
            driver: Selenium WebDriver实例
        """
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)
        self.temp_dir = "temp"
        self._ensure_temp_dir()

    def _ensure_temp_dir(self):
        """确保临时目录存在"""
        if not os.path.exists(self.temp_dir):
            os.makedirs(self.temp_dir, exist_ok=True)

    def wait_for_modal(self) -> bool:
        """
        等待盘点详情弹窗出现

        Returns:
            bool: 弹窗是否出现
        """
        try:
            logger.info("等待盘点详情弹窗出现...")

            # 等待弹窗出现的各种可能标识
            modal_selectors = [
                '.modal-dialog',
                '.modal-content',
                '.popup',
                '.dialog',
                '[role="dialog"]',
                '.asset-detail-modal',
                '.inventory-detail-modal'
            ]

            for selector in modal_selectors:
                try:
                    modal = self.wait.until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    if modal and modal.is_displayed():
                        logger.info("盘点详情弹窗已出现")
                        time.sleep(1)  # 等待弹窗动画完成
                        return True
                except:
                    continue

            # 如果没有找到标准弹窗，检查是��有其他形式的详情展示
            detail_selectors = [
                '.asset-detail',
                '.inventory-detail',
                '.detail-panel',
                '.image-gallery',
                '.asset-images'
            ]

            for selector in detail_selectors:
                try:
                    detail = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if detail and detail.is_displayed():
                        logger.info("找到资产详情展示区域")
                        return True
                except:
                    continue

            logger.warning("未找到盘点详情弹窗")
            return False

        except TimeoutException:
            logger.error("等待弹窗超时")
            return False
        except Exception as e:
            logger.error(f"等待弹窗时发生异常: {e}")
            return False

    def get_all_images(self) -> List[Dict[str, Any]]:
        """
        获取弹窗中的所有图片

        Returns:
            图片信息列表
        """
        try:
            logger.info("正在获取弹窗中的所有图片...")

            images = []

            # 查找图片容器
            image_container_selectors = [
                '.image-container',
                '.image-gallery',
                '.asset-images',
                '.photo-gallery',
                '.images-wrapper',
                '.modal-body img',
                '.detail img'
            ]

            container = None
            for selector in image_container_selectors:
                try:
                    container = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if container and container.is_displayed():
                        break
                except:
                    continue

            if not container:
                logger.warning("未找到图片容器，尝试直接查找img元素")
                # 在整个弹窗中查找图片
                img_elements = self.driver.find_elements(By.CSS_SELECTOR, ".modal img, .dialog img, .popup img")
            else:
                # 在容器中查找图片
                img_elements = container.find_elements(By.TAG_NAME, "img")

            if not img_elements:
                logger.error("未找到任何图片元素")
                return []

            logger.info(f"找到{len(img_elements)}个图片元素")

            for i, img_element in enumerate(img_elements):
                try:
                    # 检查图片是否可见
                    if not img_element.is_displayed():
                        logger.debug(f"图片{i+1}不可见，跳过")
                        continue

                    # 获取图片信息
                    image_info = self._extract_image_info(img_element, i)
                    if image_info:
                        images.append(image_info)

                except Exception as e:
                    logger.warning(f"处理第{i+1}张图片时出错: {e}")
                    continue

            logger.info(f"成功获取{len(images)}张图片信息")
            return images

        except Exception as e:
            logger.error(f"获取图片列表时发生异常: {e}")
            return []

    def _extract_image_info(self, img_element, index: int) -> Optional[Dict[str, Any]]:
        """提取单个图片的信息"""
        try:
            # 获取图片URL
            img_url = img_element.get_attribute('src') or img_element.get_attribute('data-src')

            if not img_url:
                logger.debug(f"图片{index+1}没有有效的src属性")
                return None

            # 获取图片尺寸
            size = img_element.size

            # 获取图片位置
            location = img_element.location

            # 生成临时文件名
            timestamp = int(time.time())
            filename = f"asset_image_{timestamp}_{index+1}.jpg"
            filepath = os.path.join(self.temp_dir, filename)

            return {
                'index': index,
                'element': img_element,
                'url': img_url,
                'filepath': filepath,
                'width': size['width'],
                'height': size['height'],
                'x': location['x'],
                'y': location['y'],
                'is_downloaded': False
            }

        except Exception as e:
            logger.warning(f"提取图片{index+1}信息时出错: {e}")
            return None

    def download_image(self, image_info: Dict[str, Any]) -> bool:
        """
        下载图片到本地

        Args:
            image_info: 图片信息字典

        Returns:
            bool: 下载是否成功
        """
        try:
            if image_info['is_downloaded']:
                logger.debug(f"图片已下载: {image_info['filepath']}")
                return True

            logger.info(f"正在下载图片: {image_info['url']}")

            # 方法1: 通过截图获取图片
            if self._download_by_screenshot(image_info):
                image_info['is_downloaded'] = True
                logger.info(f"图片下载成功: {image_info['filepath']}")
                return True

            # 方法2: 通过直接下载图片URL
            if self._download_by_url(image_info):
                image_info['is_downloaded'] = True
                logger.info(f"图片下载成功: {image_info['filepath']}")
                return True

            logger.error(f"图片下载失败: {image_info['url']}")
            return False

        except Exception as e:
            logger.error(f"下载图片时发生异常: {e}")
            return False

    def _download_by_screenshot(self, image_info: Dict[str, Any]) -> bool:
        """通过截图方式下载图片"""
        try:
            element = image_info['element']
            filepath = image_info['filepath']

            # 滚动到图片位置
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)

            # 截图元素
            screenshot = element.screenshot_as_png

            # 保存截图
            with open(filepath, 'wb') as f:
                f.write(screenshot)

            # 验证图片文件
            try:
                with Image.open(filepath) as img:
                    # 确保图片是RGB格式
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                        img.save(filepath, 'JPEG', quality=90)

                return True
            except Exception as e:
                logger.warning(f"截图文件验证失败: {e}")
                return False

        except Exception as e:
            logger.warning(f"截图下载失败: {e}")
            return False

    def _download_by_url(self, image_info: Dict[str, Any]) -> bool:
        """通过URL直接下载图片"""
        try:
            import requests

            img_url = image_info['url']
            filepath = image_info['filepath']

            # 下载图片
            response = requests.get(img_url, timeout=10)
            response.raise_for_status()

            # 保存图片
            with open(filepath, 'wb') as f:
                f.write(response.content)

            # 验证和优化图片
            try:
                with Image.open(filepath) as img:
                    # 转换为RGB格式
                    if img.mode != 'RGB':
                        img = img.convert('RGB')

                    # 压缩图片
                    img.save(filepath, 'JPEG', quality=85, optimize=True)

                return True
            except Exception as e:
                logger.warning(f"图片文件处理失败: {e}")
                return False

        except Exception as e:
            logger.warning(f"URL下���失败: {e}")
            return False

    def process_images(self, images: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量处理图片：下载、预处理、优化

        Args:
            images: 图片信息列表

        Returns:
            处理后的图片列表
        """
        processed_images = []

        for i, image_info in enumerate(images):
            try:
                logger.info(f"处理第{i+1}/{len(images)}张图片")

                # 下载图片
                if not self.download_image(image_info):
                    logger.warning(f"图片{i+1}下载失败，跳过")
                    continue

                # 预处理图片
                processed_path = self._preprocess_image(image_info['filepath'])
                if processed_path:
                    image_info['processed_filepath'] = processed_path

                # 验证图片质量
                quality_score = self._assess_image_quality(image_info['filepath'])
                image_info['quality_score'] = quality_score

                processed_images.append(image_info)

            except Exception as e:
                logger.error(f"处理图片{i+1}时发生异常: {e}")
                continue

        logger.info(f"成功处理{len(processed_images)}张图片")
        return processed_images

    def _preprocess_image(self, image_path: str) -> Optional[str]:
        """预处理图片以提高OCR识别率"""
        try:
            with Image.open(image_path) as img:
                # 转换为RGB
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                # 图片增强
                # 1. 锐化
                img = img.filter(ImageFilter.SHARPEN)

                # 2. 对比度增强
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(1.2)

                # 3. 亮度调整
                enhancer = ImageEnhance.Brightness(img)
                img = enhancer.enhance(1.1)

                # 4. 调整大小（限制最大尺寸）
                max_size = (2048, 2048)
                if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
                    img.thumbnail(max_size, Image.Resampling.LANCZOS)

                # 保存预处理后的图片
                processed_path = image_path.replace('.jpg', '_processed.jpg')
                img.save(processed_path, 'JPEG', quality=90, optimize=True)

                return processed_path

        except Exception as e:
            logger.warning(f"图片预处理失败: {e}")
            return None

    def _assess_image_quality(self, image_path: str) -> float:
        """评估图片质量"""
        try:
            with Image.open(image_path) as img:
                # 简单的质量评估：基于图片大小和清晰度
                width, height = img.size
                size_score = min((width * height) / (500 * 500), 1.0)  # 基于500x500的标准

                # 计算图片的清晰度（边缘检测）
                try:
                    import cv2
                    import numpy as np

                    # 转换为OpenCV格式
                    img_cv = cv2.imread(image_path)
                    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)

                    # Laplacian边缘检测
                    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
                    clarity_score = min(laplacian_var / 100.0, 1.0)

                except:
                    # 如果OpenCV不可用，使用默认值
                    clarity_score = 0.5

                # 综合评分
                quality_score = (size_score + clarity_score) / 2
                return quality_score

        except Exception as e:
            logger.warning(f"图片质量评估失败: {e}")
            return 0.5

    def switch_to_next_image(self) -> bool:
        """
        切换到下一张图片

        Returns:
            bool: 切换是否成功
        """
        try:
            logger.info("尝试切换到下一张图片")

            # 查找下一张图片按钮
            next_button_selectors = [
                '.next-image',
                '.image-next',
                '.carousel-next',
                '.gallery-next',
                'button:contains("下一张")',
                'button:contains("下一个")',
                '.next-btn',
                '[aria-label*="下一张"]',
                '[aria-label*="next"]'
            ]

            for selector in next_button_selectors:
                try:
                    if ':contains(' in selector:
                        text = selector.split(':contains("')[1].split('")')[0]
                        xpath = f"//*[contains(text(), '{text}')]"
                        button = self.driver.find_element(By.XPATH, xpath)
                    else:
                        button = self.driver.find_element(By.CSS_SELECTOR, selector)

                    if button and button.is_displayed() and button.is_enabled():
                        button.click()
                        time.sleep(1)
                        logger.info("已切换到下一张图片")
                        return True

                except:
                    continue

            logger.info("没有找到下一张图片按钮，可能已是最后一张")
            return False

        except Exception as e:
            logger.error(f"切换图片时发生异常: {e}")
            return False

    def close_modal(self) -> bool:
        """
        关闭盘点详情弹窗

        Returns:
            bool: 关闭是否成功
        """
        try:
            logger.info("正在关闭盘点详情弹窗")

            # 查找关闭按钮
            close_button_selectors = [
                '.modal-close',
                '.close',
                '.modal-header .close',
                'button[aria-label*="关闭"]',
                'button[aria-label*="Close"]',
                'button:contains("关闭")',
                'button:contains("取消")',
                'button:contains("×")',
                '.btn-cancel'
            ]

            for selector in close_button_selectors:
                try:
                    if ':contains(' in selector:
                        text = selector.split(':contains("')[1].split('")')[0]
                        xpath = f"//*[contains(text(), '{text}')]"
                        button = self.driver.find_element(By.XPATH, xpath)
                    else:
                        button = self.driver.find_element(By.CSS_SELECTOR, selector)

                    if button and button.is_displayed():
                        button.click()
                        time.sleep(1)
                        logger.info("弹窗已关闭")
                        return True

                except:
                    continue

            # 尝试按ESC键关闭
            try:
                from selenium.webdriver.common.keys import Keys
                self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                time.sleep(1)
                logger.info("通过ESC键关闭弹窗")
                return True
            except:
                pass

            logger.warning("无法关闭弹窗")
            return False

        except Exception as e:
            logger.error(f"关闭弹窗时发生异常: {e}")
            return False

    def cleanup_temp_files(self):
        """清理临时文件"""
        try:
            import glob

            temp_files = glob.glob(os.path.join(self.temp_dir, "*.jpg"))
            for file_path in temp_files:
                try:
                    os.remove(file_path)
                except:
                    continue

            logger.info(f"已清理{len(temp_files)}个临时文件")

        except Exception as e:
            logger.warning(f"清理临时文件时出错: {e}")


# 测试函数
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # 测试需要真实的driver实例
    print("✅ 图像处理模块导入成功")
    print("注意：需要配合浏览器自动化模块使用")