"""
资产盘点处理核心模块
整合浏览器自动化、图像处理、双模型识别等功能

使用方法：
from src.core.inventory_processor import InventoryProcessor

processor = InventoryProcessor()
processor.run()
"""

import time
import logging
from typing import List, Dict, Any, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By

from ..browser.automation import BrowserAutomation
from ..vision.image_processor import ImageProcessor
from ..vision.code_extractor import AssetCodeExtractor
from ..utils.logger import setup_logger
from ..config import config

logger = setup_logger(__name__)


class InventoryProcessor:
    """资产盘点处理器"""

    def __init__(self):
        """初始化处理器"""
        self.browser = None
        self.image_processor = None
        self.code_extractor = None
        self.processing_stats = {
            'total_processed': 0,
            'approved_count': 0,
            'skipped_count': 0,
            'failed_count': 0,
            'start_time': None,
            'end_time': None
        }

    def initialize(self) -> bool:
        """
        初始化所有组件

        Returns:
            bool: 初始化是否成功
        """
        try:
            logger.info("正在初始化资产盘点处理器...")

            # 初始化浏览器自动化
            self.browser = BrowserAutomation()
            if not self.browser.setup_browser():
                logger.error("浏览器初始化失败")
                return False

            # 初始化图像处理器
            self.image_processor = ImageProcessor(self.browser.driver)

            # 初始化资产编码提取器
            self.code_extractor = AssetCodeExtractor()

            logger.info("资产盘点处理器初始化成功")
            return True

        except Exception as e:
            logger.error(f"初始化处理器时发生异常: {e}")
            return False

    def login_and_navigate(self) -> bool:
        """
        智能导航到盘点页面（先尝试直接访问，被踢时再登录）

        Returns:
            bool: 操作是否成功
        """
        try:
            logger.info("🎯 启动智能导航模式...")

            # 使用智能导航：直接访问审核页面，被踢时自动登录
            if not self.browser.smart_navigate_to_audit_page():
                logger.error("智能导航失败")
                return False

            # 设置筛选条件
            if not self.browser.set_filter_conditions():
                logger.warning("设置筛选条件失败，继续执行")

            # 设置分页大小
            if not self.browser.set_page_size(config.batch_size):
                logger.warning("设置分页大小失败，继续执行")

            logger.info("✅ 智能导航完成")
            return True

        except Exception as e:
            logger.error(f"登录和导航过程中发生异常: {e}")
            return False

    def process_single_asset(self, asset_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理单个资产

        Args:
            asset_data: 资产数据

        Returns:
            处理结果
        """
        try:
            asset_id = asset_data.get('资产编号', '未知')
            logger.info(f"开始处理资产: {asset_id}")

            result = {
                'asset_id': asset_id,
                'asset_data': asset_data,
                'processing_time': 0,
                'success': False,
                'action': None,
                'images_processed': 0,
                'recognition_results': [],
                'final_match': False,
                'error_message': None
            }

            start_time = time.time()

            # 点击查看图片
            if not self.browser.click_view_image(asset_data['row_element']):
                result['error_message'] = "无法点击查看图片按钮"
                logger.error(f"资产{asset_id}: 无法点击查看图片按钮")
                return result

            # 等待弹窗出现
            if not self.image_processor.wait_for_modal():
                result['error_message'] = "盘点详情弹窗未出现"
                logger.error(f"资产{asset_id}: 弹窗未出现")
                return result

            # 获取所有图片
            images = self.image_processor.get_all_images()
            if not images:
                result['error_message'] = "未找到任何图片"
                logger.error(f"资产{asset_id}: 未找到图片")
                self.image_processor.close_modal()
                return result

            logger.info(f"资产{asset_id}: 找到{len(images)}张图片")

            # 处理图片并识别编码
            recognized_codes = []
            result['images_processed'] = len(images)

            for i, image_info in enumerate(images):
                try:
                    logger.info(f"处理资产{asset_id}的第{i+1}/{len(images)}张图片")

                    # 下载和处理图片
                    processed_images = self.image_processor.process_images([image_info])
                    if not processed_images:
                        logger.warning(f"资产{asset_id}第{i+1}张图片处理失败")
                        continue

                    # 使用双模型识别资产编码
                    for processed_image in processed_images:
                        image_path = processed_image.get('processed_filepath') or processed_image['filepath']
                        recognition_result = self.code_extractor.extract_with_fallback(image_path)

                        if recognition_result['success']:
                            recognized_codes.append({
                                'code': recognition_result['code'],
                                'confidence': recognition_result['confidence'],
                                'model': recognition_result['primary_model'],
                                'image_index': i,
                                'processing_time': recognition_result['processing_time']
                            })
                            logger.info(f"资产{asset_id}图片{i+1}: 识别到编码 {recognition_result['code']} (模型: {recognition_result['primary_model']})")

                        result['recognition_results'].append(recognition_result)

                except Exception as e:
                    logger.error(f"处理资产{asset_id}第{i+1}张图片时发生异常: {e}")
                    continue

            # 获取网页中的资产编码
            web_asset_code = self._extract_web_asset_code(asset_data)
            logger.info(f"资产{asset_id}: 网页中的编码为 {web_asset_code}")

            # 比对识别结果
            final_match, matched_code = self._compare_codes(recognized_codes, web_asset_code)
            result['final_match'] = final_match
            result['matched_code'] = matched_code

            # 执行相应操作
            if final_match:
                # 编码一致，审批通过
                if self._approve_asset():
                    result['action'] = '审批通过'
                    result['success'] = True
                    logger.info(f"资产{asset_id}: 编码匹配，已审批通过")
                else:
                    result['error_message'] = "审批通过操作失败"
                    logger.error(f"资产{asset_id}: 审批通过操作失败")
            else:
                # 编码不一致，跳过下一条
                if self._skip_to_next():
                    result['action'] = '跳过下一条'
                    result['success'] = True
                    logger.info(f"资产{asset_id}: 编码不匹配，已跳过下一条")
                else:
                    result['error_message'] = "跳过下一条操作失败"
                    logger.error(f"资产{asset_id}: 跳过下一条操作失败")

            # 关闭弹窗
            self.image_processor.close_modal()

            # 清理临时文件
            self.image_processor.cleanup_temp_files()

            # 计算处理时间
            result['processing_time'] = time.time() - start_time

            return result

        except Exception as e:
            result['error_message'] = f"处理异常: {str(e)}"
            logger.error(f"处理资产{asset_id}时发生异常: {e}")
            return result

    def _extract_web_asset_code(self, asset_data: Dict[str, Any]) -> Optional[str]:
        """从网页数据中提取资产编码"""
        try:
            # 尝试从不同的字段中获取资产编码
            code_fields = ['资产编号', '资产编码', '资产代码', '编号', '编码']

            for field in code_fields:
                if field in asset_data and asset_data[field]:
                    code = asset_data[field].strip()
                    if code and code != '':
                        return code

            logger.warning("无法从网页数据中提取资产编码")
            return None

        except Exception as e:
            logger.error(f"提取网页资产编码时发生异常: {e}")
            return None

    def _compare_codes(self, recognized_codes: List[Dict], web_code: str) -> tuple:
        """
        比对识别的编码和网页编码

        Args:
            recognized_codes: 识别到的编码列表
            web_code: 网页中的编码

        Returns:
            (是否匹配, 匹配的编码)
        """
        try:
            if not web_code:
                logger.warning("网页编码为空")
                return False, None

            if not recognized_codes:
                logger.warning("没有识别到任何编码")
                return False, None

            # 标准化网页编码（去除空格、转换大小写）
            web_code_normalized = web_code.replace(' ', '').replace('-', '').replace('_', '').upper()

            for code_info in recognized_codes:
                recognized_code = code_info['code']
                if not recognized_code:
                    continue

                # 标准化识别编码
                recognized_code_normalized = recognized_code.replace(' ', '').replace('-', '').replace('_', '').upper()

                # 检查是否匹配
                if recognized_code_normalized == web_code_normalized:
                    logger.info(f"编码匹配成功: {recognized_code} = {web_code}")
                    return True, recognized_code

                # 检查是否部分匹配（包含关系）
                if (web_code_normalized in recognized_code_normalized or
                    recognized_code_normalized in web_code_normalized):
                    logger.info(f"编码部分匹配: {recognized_code} ≈ {web_code}")
                    return True, recognized_code

            logger.info(f"编码不匹配: 网页编码={web_code}, 识别编码={[c['code'] for c in recognized_codes]}")
            return False, None

        except Exception as e:
            logger.error(f"比对编码时发生异常: {e}")
            return False, None

    def _approve_asset(self) -> bool:
        """点击审批通过按钮"""
        try:
            logger.info("正在点击审批通过按钮...")

            # 查找审批通过按钮
            approve_selectors = [
                'button:contains("审批通过")',
                'button:contains("通过")',
                'button:contains("批准")',
                '.approve-btn',
                '.pass-btn',
                '.btn-approve',
                'button[type="submit"]'
            ]

            for selector in approve_selectors:
                try:
                    if ':contains(' in selector:
                        text = selector.split(':contains("')[1].split('")')[0]
                        xpath = f"//*[contains(text(), '{text}')]"
                        button = self.browser.driver.find_element(By.XPATH, xpath)
                    else:
                        button = self.browser.driver.find_element(By.CSS_SELECTOR, selector)

                    if button and button.is_displayed() and button.is_enabled():
                        button.click()
                        time.sleep(2)  # 等待页面响应
                        logger.info("已点击审批通过按钮")
                        return True

                except:
                    continue

            logger.warning("未找到审批通过按钮")
            return False

        except Exception as e:
            logger.error(f"点击审批通过按钮时发生异常: {e}")
            return False

    def _skip_to_next(self) -> bool:
        """点击下一条资产按钮"""
        try:
            logger.info("正在点击下一条资产按钮...")

            # 查找下一条按钮
            next_selectors = [
                'button:contains("下一条资产")',
                'button:contains("下一条")',
                'button:contains("下一个")',
                'button:contains("下一项")',
                '.next-asset-btn',
                '.next-btn',
                '.btn-next'
            ]

            for selector in next_selectors:
                try:
                    if ':contains(' in selector:
                        text = selector.split(':contains("')[1].split('")')[0]
                        xpath = f"//*[contains(text(), '{text}')]"
                        button = self.browser.driver.find_element(By.XPATH, xpath)
                    else:
                        button = self.browser.driver.find_element(By.CSS_SELECTOR, selector)

                    if button and button.is_displayed() and button.is_enabled():
                        button.click()
                        time.sleep(2)  # 等待页面响应
                        logger.info("已点击下一条资产按钮")
                        return True

                except:
                    continue

            logger.warning("未找到下一条资产按钮")
            return False

        except Exception as e:
            logger.error(f"点击下一条资产按钮时发生异常: {e}")
            return False

    def process_batch(self) -> Dict[str, Any]:
        """
        处理一批资产

        Returns:
            批量处理结果
        """
        try:
            logger.info("开始批量处理资产...")

            self.processing_stats['start_time'] = time.time()

            # 获取表格数据
            asset_list = self.browser.get_inventory_table_data()
            if not asset_list:
                logger.error("未获取到资产数据")
                return {'success': False, 'error_message': '未获取到资产数据'}

            logger.info(f"获取到{len(asset_list)}条资产数据")

            batch_results = []

            for i, asset_data in enumerate(asset_list):
                try:
                    logger.info(f"处理第{i+1}/{len(asset_list)}个资产")

                    # 处理单个资产
                    result = self.process_single_asset(asset_data)
                    batch_results.append(result)

                    # 更新统计信息
                    self.processing_stats['total_processed'] += 1

                    if result['success']:
                        if result['action'] == '审批通过':
                            self.processing_stats['approved_count'] += 1
                        elif result['action'] == '跳过下一条':
                            self.processing_stats['skipped_count'] += 1
                    else:
                        self.processing_stats['failed_count'] += 1

                    # 添加延迟避免操作过快
                    delay_time = config.min_delay_seconds
                    time.sleep(delay_time)

                except Exception as e:
                    logger.error(f"处理第{i+1}个资产时发生异常: {e}")
                    continue

            self.processing_stats['end_time'] = time.time()

            # 生成批量处理报告
            batch_report = self._generate_batch_report(batch_results)

            logger.info("批量处理完成")
            return {
                'success': True,
                'batch_results': batch_results,
                'statistics': self.processing_stats,
                'report': batch_report
            }

        except Exception as e:
            logger.error(f"批量处理时发生异常: {e}")
            return {'success': False, 'error_message': str(e)}

    def _generate_batch_report(self, batch_results: List[Dict]) -> str:
        """生成批量处理报告"""
        try:
            total_time = self.processing_stats['end_time'] - self.processing_stats['start_time']
            avg_time = total_time / len(batch_results) if batch_results else 0

            report = f"""
=== 资产盘点批量处理报告 ===

处理时间: {total_time:.2f} 秒
平均处理时间: {avg_time:.2f} 秒/资产

处理统计:
- 总处理数量: {self.processing_stats['total_processed']}
- 审批通过: {self.processing_stats['approved_count']}
- 跳过数量: {self.processing_stats['skipped_count']}
- 处理失败: {self.processing_stats['failed_count']}

成功率: {(self.processing_stats['approved_count'] + self.processing_stats['skipped_count']) / self.processing_stats['total_processed'] * 100:.1f}%

详细结果:
"""
            for i, result in enumerate(batch_results):
                status = "✅" if result['success'] else "❌"
                action = result.get('action', '失败')
                asset_id = result.get('asset_id', '未知')
                processing_time = result.get('processing_time', 0)

                report += f"{i+1}. {status} {asset_id} - {action} ({processing_time:.2f}s)\n"

            return report

        except Exception as e:
            logger.error(f"生成报告时发生异常: {e}")
            return "报告生成失败"

    def run(self) -> Dict[str, Any]:
        """
        运行完整的资产盘点流程

        Returns:
            运行结果
        """
        try:
            logger.info("=== 开始资产盘点自动化流程 ===")

            # 初始化
            if not self.initialize():
                return {'success': False, 'error_message': '初始化失败'}

            # 登录和导航
            if not self.login_and_navigate():
                return {'success': False, 'error_message': '登录和导航失败'}

            # 批量处理
            result = self.process_batch()

            logger.info("=== 资产盘点自动化流程结束 ===")
            return result

        except Exception as e:
            logger.error(f"运行资产盘点流程时发生异常: {e}")
            return {'success': False, 'error_message': str(e)}

        finally:
            # 清理资源
            if self.browser:
                self.browser.close_browser()

    def get_statistics(self) -> Dict[str, Any]:
        """获取处理统计信息"""
        stats = self.processing_stats.copy()

        if stats['start_time'] and stats['end_time']:
            stats['total_time'] = stats['end_time'] - stats['start_time']
            stats['success_rate'] = (stats['approved_count'] + stats['skipped_count']) / stats['total_processed'] * 100 if stats['total_processed'] > 0 else 0

        return stats


# 测试函数
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    processor = InventoryProcessor()
    print("✅ 资产盘点处理器创建成功")

    # 注意：实际运行需要配置有效的API密钥和登录信息
    print("运行 processor.run() 开始处理")