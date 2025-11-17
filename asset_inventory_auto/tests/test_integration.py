"""
集成测试模块
测试整个系统的集成功能

使用方法：
python -m pytest tests/test_integration.py -v

或直接运行：
python tests/test_integration.py
"""

import unittest
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import config
from src.core.inventory_processor import InventoryProcessor
from src.vision.code_extractor import AssetCodeExtractor
from src.browser.automation import BrowserAutomation
from src.utils.validator import Validator
from src.utils.file_handler import FileHandler


class TestIntegration(unittest.TestCase):
    """集成测试类"""

    def setUp(self):
        """测试前设置"""
        # 创建测试实例
        self.validator = Validator()
        self.file_handler = FileHandler()

    def test_config_loading(self):
        """测试配置加载"""
        print("\n🧪 测试配置加载...")

        # 测试配置是否正确加载
        self.assertIsNotNone(config.dashscope_api_key)
        self.assertIsNotNone(config.zhipuai_api_key)
        self.assertEqual(config.batch_size, 100)
        self.assertGreater(config.page_load_timeout, 0)

        print("✅ 配置加载测试通过")

    def test_validator_integration(self):
        """测试验证器集成"""
        print("\n🧪 测试验证器集成...")

        # 测试编码验证
        test_codes = [
            ("ABC123456", True),
            ("A1-B2-C3", True),
            ("", False),
            ("INVALID@CODE", False)
        ]

        for code, expected in test_codes:
            result = self.validator.validate_asset_code(code)
            self.assertEqual(result['valid'], expected)

        # 测试编码比较
        comparison = self.validator.compare_codes("ABC123", "abc123")
        self.assertTrue(comparison['match'])

        print("✅ 验证器集成测试通过")

    def test_file_handler_integration(self):
        """测试文件处理器集成"""
        print("\n🧪 测试文件处理器集成...")

        # 创建测试文件
        test_file = "temp/integration_test.txt"
        test_content = "这是一个集成测试文件"

        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_content)

        # 测试文件备份
        backup_result = self.file_handler.backup_file(test_file)
        self.assertTrue(backup_result)

        # 测试JSON操作
        test_data = {"test": "integration", "success": True}
        json_file = "temp/integration_test.json"

        save_result = self.file_handler.save_json(test_data, json_file)
        self.assertTrue(save_result)

        loaded_data = self.file_handler.load_json(json_file)
        self.assertIsNotNone(loaded_data)
        self.assertEqual(loaded_data['test'], "integration")

        # 清理测试文件
        self.file_handler.safe_remove(test_file)
        self.file_handler.safe_remove(json_file)

        print("✅ 文件处理器集成测试通过")

    @patch('selenium.webdriver.Chrome')
    def test_browser_automation_mock(self, mock_chrome):
        """测试浏览器自动化（模拟）"""
        print("\n🧪 测试浏览器自动化（模拟）...")

        # 模拟WebDriver
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver

        # 模拟元素查找
        mock_element = Mock()
        mock_driver.find_element.return_value = mock_element

        # 创建浏览器自动化实例
        browser = BrowserAutomation()
        browser.driver = mock_driver

        # 测试元素查找方法
        selectors = ['button', '.test-class']
        element = browser._find_element_by_selectors(selectors)
        self.assertIsNotNone(element)

        print("✅ 浏览器自动化模拟测试通过")

    @patch('requests.post')
    def test_vision_models_mock(self, mock_post):
        """测试视觉模型（模拟）"""
        print("\n🧪 测试视觉模型（模拟）...")

        # 模拟API响应
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'output': {
                'choices': [
                    {
                        'message': {
                            'content': 'ABC123456'
                        }
                    }
                ]
            }
        }
        mock_post.return_value = mock_response

        # 创建编码提取器
        extractor = AssetCodeExtractor()

        # 创建测试图片
        from PIL import Image
        test_image_path = "temp/test_image.jpg"
        test_image = Image.new('RGB', (100, 100), color='white')
        test_image.save(test_image_path)

        try:
            # 测试通义千问VL
            qwen_result = extractor.models['qwen'].extract_asset_code(test_image_path)
            self.assertTrue(qwen_result['success'])
            self.assertEqual(qwen_result['code'], 'ABC123456')

            print("✅ 视觉模型模拟测试通过")

        finally:
            # 清理测试文件
            if os.path.exists(test_image_path):
                os.remove(test_image_path)

    def test_error_handling(self):
        """测试错误处理"""
        print("\n🧪 测试错误处理...")

        # 测试文件不存在的错误处理
        result = self.validator.validate_image_path("不存在的文件.jpg")
        self.assertFalse(result['valid'])
        self.assertIn("不存在", result['reason'])

        # 测试无效编码的错误处理
        result = self.validator.validate_asset_code("")
        self.assertFalse(result['valid'])
        self.assertEqual(result['reason'], '编码为空')

        print("✅ 错误处理测试通过")

    def test_performance_benchmarks(self):
        """测试性能基准"""
        print("\n🧪 测试性能基准...")

        import time

        # 测试编码验证性能
        test_codes = [f"ABC{i:06d}" for i in range(1000)]

        start_time = time.time()
        for code in test_codes:
            self.validator.validate_asset_code(code)
        validation_time = time.time() - start_time

        print(f"   编码验证性能: {len(test_codes)}个编码耗时{validation_time:.3f}秒")
        self.assertLess(validation_time, 1.0)  # 应该在1秒内完成

        # 测试编码比较性能
        start_time = time.time()
        for i, code in enumerate(test_codes[:100]):
            self.validator.compare_codes(code, test_codes[i+1] if i+1 < len(test_codes) else code)
        comparison_time = time.time() - start_time

        print(f"   编码比较性能: 100次比较耗时{comparison_time:.3f}秒")
        self.assertLess(comparison_time, 0.5)  # 应该在0.5秒内完成

        print("✅ 性能基准测试通过")

    def test_data_integrity(self):
        """测试数据完整性"""
        print("\n🧪 测试数据完整性...")

        # 测试JSON数据完整性
        original_data = {
            'assets': [
                {'id': 'TEST001', 'code': 'ABC123', 'status': 'approved'},
                {'id': 'TEST002', 'code': 'DEF456', 'status': 'skipped'}
            ],
            'statistics': {
                'total': 2,
                'approved': 1,
                'skipped': 1
            },
            'timestamp': '2024-01-01T12:00:00'
        }

        json_file = "temp/integrity_test.json"
        save_result = self.file_handler.save_json(original_data, json_file)
        self.assertTrue(save_result)

        loaded_data = self.file_handler.load_json(json_file)
        self.assertIsNotNone(loaded_data)
        self.assertEqual(loaded_data['assets'][0]['id'], 'TEST001')
        self.assertEqual(loaded_data['statistics']['total'], 2)

        # 测试数据一致性
        self.assertEqual(len(loaded_data['assets']), len(original_data['assets']))
        self.assertEqual(loaded_data['statistics']['approved'], original_data['statistics']['approved'])

        # 清理测试文件
        self.file_handler.safe_remove(json_file)

        print("✅ 数据完整性测试通过")


class TestSystemIntegration(unittest.TestCase):
    """系统集成测试"""

    def setUp(self):
        """测试前设置"""
        self.test_data_dir = "test_data"
        os.makedirs(self.test_data_dir, exist_ok=True)

    def tearDown(self):
        """测试后清理"""
        import shutil
        if os.path.exists(self.test_data_dir):
            shutil.rmtree(self.test_data_dir)

    @patch('selenium.webdriver.Chrome')
    @patch('requests.post')
    def test_end_to_end_simulation(self, mock_post, mock_chrome):
        """端到端流程模拟测试"""
        print("\n🧪 测试端到端流程模拟...")

        # 模拟浏览器组件
        mock_driver = Mock()
        mock_chrome.return_value = mock_driver

        # 模拟表格数据
        mock_table_data = [
            {
                '资产编号': 'TEST001',
                '资产名称': '测试资产1',
                'row_element': Mock()
            },
            {
                '资产编号': 'TEST002',
                '资产名称': '测试资产2',
                'row_element': Mock()
            }
        ]

        # 模拟API响应
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'output': {
                'choices': [{'message': {'content': 'TEST001'}}]
            }
        }
        mock_post.return_value = mock_response

        # 创建处理器实例
        processor = InventoryProcessor()
        processor.browser = Mock()
        processor.browser.driver = mock_driver
        processor.browser.get_inventory_table_data.return_value = mock_table_data
        processor.browser.click_view_image.return_value = True

        processor.image_processor = Mock()
        processor.image_processor.wait_for_modal.return_value = True
        processor.image_processor.get_all_images.return_value = [
            {'element': Mock(), 'url': 'test.jpg', 'filepath': 'test.jpg', 'is_downloaded': False}
        ]
        processor.image_processor.process_images.return_value = [
            {'filepath': 'test.jpg', 'processed_filepath': 'test_processed.jpg'}
        ]
        processor.image_processor.close_modal.return_value = True

        processor.code_extractor = AssetCodeExtractor()

        # 模拟图片识别结果
        with patch.object(processor.code_extractor, 'extract_with_fallback') as mock_extract:
            mock_extract.return_value = {
                'success': True,
                'code': 'TEST001',
                'primary_model': '通义千问VL',
                'confidence': '高'
            }

            # 模拟审批操作
            processor._approve_asset = Mock(return_value=True)
            processor._skip_to_next = Mock(return_value=True)

            # 执行处理
            result = processor.process_single_asset(mock_table_data[0])

            # 验证结果
            self.assertTrue(result['success'])
            self.assertEqual(result['action'], '审批通过')
            self.assertTrue(result['final_match'])

        print("✅ 端到端流程模拟测试通过")


def run_integration_tests():
    """运行集成测试"""
    print("="*60)
    print("🚀 开始集成测试")
    print("="*60)

    # 创建测试套件
    test_suite = unittest.TestSuite()

    # 添加测试用例
    test_suite.addTest(unittest.makeSuite(TestIntegration))
    test_suite.addTest(unittest.makeSuite(TestSystemIntegration))

    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    # 输出测试结果
    print("\n" + "="*60)
    print("📊 测试结果统计:")
    print(f"   运行测试: {result.testsRun}")
    print(f"   成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"   失败: {len(result.failures)}")
    print(f"   错误: {len(result.errors)}")

    if result.failures:
        print("\n❌ 失败的测试:")
        for test, traceback in result.failures:
            print(f"   - {test}: {traceback.split('AssertionError:')[-1].strip()}")

    if result.errors:
        print("\n💥 错误的测试:")
        for test, traceback in result.errors:
            print(f"   - {test}: {traceback.split('Exception:')[-1].strip()}")

    success_rate = (result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100
    print(f"\n✅ 测试通过率: {success_rate:.1f}%")

    if success_rate >= 90:
        print("🎉 集成测试大部分通过，系统基本可用！")
    elif success_rate >= 70:
        print("⚠️  集成测试部分通过，系统需要进一步优化。")
    else:
        print("❌ 集成测试失败较多，系统需要重大修复。")

    return result.wasSuccessful()


if __name__ == "__main__":
    # 直接运行测试
    success = run_integration_tests()
    sys.exit(0 if success else 1)