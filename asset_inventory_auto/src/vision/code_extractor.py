"""
资产编码提取核心模块
整合双模型识别结果，提供统一的编码提取接口

使用方法：
from src.vision.code_extractor import AssetCodeExtractor

extractor = AssetCodeExtractor()
result = extractor.extract_with_fallback(image_path)
"""

import logging
from typing import Dict, Any, Optional, List
from .models import create_vision_models, QwenVL, GLM4V

logger = logging.getLogger(__name__)


class AssetCodeExtractor:
    """资产编码提取器，使用双模型互备策略"""

    def __init__(self):
        """初始化提取器，创建模型实例"""
        self.models = create_vision_models()
        self.extraction_stats = {
            'total_attempts': 0,
            'qwen_success': 0,
            'glm_success': 0,
            'both_failed': 0
        }

    def extract_with_fallback(self, image_path: str) -> Dict[str, Any]:
        """
        使用双模型互备策略提取资产编码

        Args:
            image_path: 图片文件路径

        Returns:
            Dict: {
                'success': bool,
                'code': str,
                'primary_model': str,  # 首选模型名称
                'fallback_model': str,  # 备用模型名称
                'confidence': str,
                'processing_time': float,
                'details': List[Dict],  # 两个模型的详细结果
                'error_message': str
            }
        """
        import time
        start_time = time.time()

        self.extraction_stats['total_attempts'] += 1

        logger.info(f"开始提取资产编码: {image_path}")

        # 第一步：使用通义千问VL（首选模型）
        qwen_result = self.models['qwen'].extract_asset_code(image_path)
        logger.info(f"通义千问VL结果: {qwen_result}")

        if qwen_result['success']:
            self.extraction_stats['qwen_success'] += 1
            processing_time = time.time() - start_time

            logger.info(f"通义千问VL成功识别编码: {qwen_result['code']}")

            return {
                'success': True,
                'code': qwen_result['code'],
                'primary_model': '通义千问VL',
                'fallback_model': '智谱GLM-4V',
                'confidence': qwen_result['confidence'],
                'processing_time': processing_time,
                'details': [qwen_result],
                'error_message': None
            }

        # 第二步：使用智谱GLM-4V（备用模型）
        logger.info("通义千问VL识别失败，尝试智谱GLM-4V...")
        glm_result = self.models['glm'].extract_asset_code(image_path)
        logger.info(f"智谱GLM-4V结果: {glm_result}")

        if glm_result['success']:
            self.extraction_stats['glm_success'] += 1
            processing_time = time.time() - start_time

            logger.info(f"智谱GLM-4V成功识别编码: {glm_result['code']}")

            return {
                'success': True,
                'code': glm_result['code'],
                'primary_model': '智谱GLM-4V',
                'fallback_model': '通义千问VL',
                'confidence': glm_result['confidence'],
                'processing_time': processing_time,
                'details': [glm_result],
                'error_message': None
            }

        # 两个模型都失败了
        self.extraction_stats['both_failed'] += 1
        processing_time = time.time() - start_time

        logger.warning("两个模型都未能识别出资产编码")

        return {
            'success': False,
            'code': None,
            'primary_model': None,
            'fallback_model': None,
            'confidence': None,
            'processing_time': processing_time,
            'details': [qwen_result, glm_result],
            'error_message': f"双模型识别失败: 通义千问VL({qwen_result['error_message']}), 智谱GLM-4V({glm_result['error_message']})"
        }

    def extract_with_validation(self, image_path: str, expected_patterns: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        带验证的资产编码提取

        Args:
            image_path: 图片文件路径
            expected_patterns: 预期的编码格式模式列表

        Returns:
            提取结果，包含验证信息
        """
        result = self.extract_with_fallback(image_path)

        if result['success'] and expected_patterns:
            # 验证编码格式是否符合预期
            import re
            code = result['code']
            pattern_matched = False

            for pattern in expected_patterns:
                if re.match(pattern, code):
                    pattern_matched = True
                    break

            result['validation'] = {
                'expected_patterns': expected_patterns,
                'pattern_matched': pattern_matched,
                'code_length': len(code) if code else 0
            }

        return result

    def batch_extract(self, image_paths: List[str]) -> List[Dict[str, Any]]:
        """
        批量提取资产编码

        Args:
            image_paths: 图片文件路径列表

        Returns:
            批量提取结果列表
        """
        results = []

        for image_path in image_paths:
            try:
                result = self.extract_with_fallback(image_path)
                result['image_path'] = image_path
                results.append(result)
            except Exception as e:
                logger.error(f"处理图片失败 {image_path}: {e}")
                results.append({
                    'success': False,
                    'code': None,
                    'image_path': image_path,
                    'error_message': f"处理异常: {str(e)}"
                })

        return results

    def get_statistics(self) -> Dict[str, Any]:
        """获取提取统计信息"""
        total = self.extraction_stats['total_attempts']
        if total == 0:
            return self.extraction_stats

        return {
            **self.extraction_stats,
            'qwen_success_rate': self.extraction_stats['qwen_success'] / total * 100,
            'glm_success_rate': self.extraction_stats['glm_success'] / total * 100,
            'overall_success_rate': (self.extraction_stats['qwen_success'] + self.extraction_stats['glm_success']) / total * 100,
            'failure_rate': self.extraction_stats['both_failed'] / total * 100
        }

    def reset_statistics(self):
        """重置统计信息"""
        self.extraction_stats = {
            'total_attempts': 0,
            'qwen_success': 0,
            'glm_success': 0,
            'both_failed': 0
        }

    def test_models(self) -> Dict[str, Any]:
        """
        测试两个模型的连接状态

        Returns:
            测试结果字典
        """
        test_results = {}

        for model_name, model in self.models.items():
            try:
                # 创建一个简单的测试图片（1x1像素的JPEG）
                import io
                from PIL import Image
                import base64

                # 创建测试图片
                test_img = Image.new('RGB', (100, 100), color='white')
                test_path = 'temp/test_image.jpg'
                test_img.save(test_path)

                # 测试模型
                result = model.extract_asset_code(test_path)

                test_results[model_name] = {
                    'connected': True,
                    'api_key_valid': result['success'] or 'API密钥' not in result.get('error_message', ''),
                    'test_result': result
                }

                # 清理测试图片
                import os
                if os.path.exists(test_path):
                    os.remove(test_path)

            except Exception as e:
                test_results[model_name] = {
                    'connected': False,
                    'error': str(e)
                }

        return test_results


# 全局实例
_extractor_instance = None


def get_extractor() -> AssetCodeExtractor:
    """获取全局提取器实例"""
    global _extractor_instance
    if _extractor_instance is None:
        _extractor_instance = AssetCodeExtractor()
    return _extractor_instance


# 便捷函数
def extract_asset_code(image_path: str) -> Dict[str, Any]:
    """
    便捷函数：提取资产编码

    Args:
        image_path: 图片文件路径

    Returns:
        提取结果
    """
    extractor = get_extractor()
    return extractor.extract_with_fallback(image_path)


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)

    extractor = AssetCodeExtractor()

    print("✅ 资产编码提取器创建成功")
    print(f"   可用模型: {list(extractor.models.keys())}")

    # 测试模型连接
    print("\n🔍 测试模型连接...")
    test_results = extractor.test_models()
    for model_name, result in test_results.items():
        status = "✅ 连接成功" if result['connected'] else "❌ 连接失败"
        print(f"   {model_name}: {status}")

    print("\n注意：需要配置有效的API密钥才能正常使用")