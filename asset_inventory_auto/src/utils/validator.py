"""
数据验证工具模块
提供各种数据验证功能

使用方法：
from src.utils.validator import Validator

validator = Validator()
is_valid = validator.validate_asset_code("ABC123456")
"""

import re
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)


class Validator:
    """数据验证器"""

    def __init__(self):
        """初始化验证器"""
        # 常见的资产编码模式
        self.asset_code_patterns = [
            # 标准格式：字母+数字组合
            r'^[A-Za-z0-9]{6,20}$',
            # 带连接符的格式
            r'^[A-Za-z0-9]+[-_][A-Za-z0-9]+$',
            # 字母开头，数字结尾
            r'^[A-Za-z]+[0-9]+$',
            # 数字开头，字母结尾
            r'^[0-9]+[A-Za-z]+$',
            # 更复杂的格式
            r'^[A-Za-z]{2,4}[-_]?[0-9]{3,8}[-_]?[A-Za-z0-9]*$'
        ]

        # 无效字符
        self.invalid_chars = r'[^\w\-_]'  # 除了字母、数字、下划线、横线外的字符

        # 最小和最大长度
        self.min_length = 4
        self.max_length = 30

    def validate_asset_code(self, code: str) -> Dict[str, Any]:
        """
        验证资产编码

        Args:
            code: 待验证的编码

        Returns:
            验证结果字典
        """
        if not code:
            return {
                'valid': False,
                'reason': '编码为空',
                'suggestions': []
            }

        code = str(code).strip()

        result = {
            'original_code': code,
            'valid': True,
            'reason': '',
            'suggestions': [],
            'normalized_code': None
        }

        # 1. 长度检查
        if len(code) < self.min_length:
            result['valid'] = False
            result['reason'] = f'编码长度过短（最少{self.min_length}位）'
            return result

        if len(code) > self.max_length:
            result['valid'] = False
            result['reason'] = f'编码长度过长（最多{self.max_length}位）'
            return result

        # 2. 字符检查
        if re.search(self.invalid_chars, code):
            result['valid'] = False
            result['reason'] = '编码包含无效字符'
            result['suggestions'].append('移除特殊字符，只保留字母、数字、下划线和横线')
            return result

        # 3. 格式检查
        format_matched = False
        for pattern in self.asset_code_patterns:
            if re.match(pattern, code):
                format_matched = True
                break

        if not format_matched:
            result['valid'] = False
            result['reason'] = '编码格式不符合常见规范'
            result['suggestions'].append('检查编码是否为标准格式')
            return result

        # 4. 规范化编码
        result['normalized_code'] = self.normalize_code(code)

        return result

    def normalize_code(self, code: str) -> str:
        """
        规范化资产编码

        Args:
            code: 原始编码

        Returns:
            规范化后的编码
        """
        if not code:
            return code

        # 去除首尾空格
        normalized = str(code).strip()

        # 统一连接符（全部替换为横线）
        normalized = re.sub(r'[_]+', '-', normalized)

        # 转换为大写
        normalized = normalized.upper()

        # 移除多余的横线
        normalized = re.sub(r'-+', '-', normalized)

        # 移除首尾的横线
        normalized = normalized.strip('-')

        return normalized

    def compare_codes(self, code1: str, code2: str, strict: bool = False) -> Dict[str, Any]:
        """
        比较两个资产编码

        Args:
            code1: 编码1
            code2: 编码2
            strict: 是否严格比较

        Returns:
            比较结果
        """
        if not code1 or not code2:
            return {
                'match': False,
                'reason': '编码为空',
                'similarity': 0
            }

        # 规范化编码
        norm1 = self.normalize_code(code1)
        norm2 = self.normalize_code(code2)

        # 严格比较
        if strict:
            match = norm1 == norm2
            similarity = 1.0 if match else 0.0
            return {
                'match': match,
                'reason': '完全匹配' if match else '不完全匹配',
                'similarity': similarity,
                'normalized1': norm1,
                'normalized2': norm2
            }

        # 模糊比较
        if norm1 == norm2:
            return {
                'match': True,
                'reason': '完全匹配',
                'similarity': 1.0,
                'normalized1': norm1,
                'normalized2': norm2
            }

        # 检查包含关系
        if norm1 in norm2 or norm2 in norm1:
            longer = norm1 if len(norm1) > len(norm2) else norm2
            shorter = norm2 if len(norm1) > len(norm2) else norm1
            similarity = len(shorter) / len(longer)

            return {
                'match': True,
                'reason': f'包含匹配（{shorter} 在 {longer} 中）',
                'similarity': similarity,
                'normalized1': norm1,
                'normalized2': norm2
            }

        # 计算相似度（简单的编辑距离）
        similarity = self._calculate_similarity(norm1, norm2)

        return {
            'match': similarity > 0.8,  # 80%以上认为匹配
            'reason': f'相似度匹配（{similarity:.2f}）',
            'similarity': similarity,
            'normalized1': norm1,
            'normalized2': norm2
        }

    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """计算字符串相似度（基于编辑距离）"""
        if not str1 or not str2:
            return 0.0

        # 使用简单的字符匹配算法
        common_chars = set(str1) & set(str2)
        total_chars = set(str1) | set(str2)

        if not total_chars:
            return 0.0

        return len(common_chars) / len(total_chars)

    def validate_image_path(self, image_path: str) -> Dict[str, Any]:
        """
        验证图片路径

        Args:
            image_path: 图片路径

        Returns:
            验证结果
        """
        import os

        result = {
            'valid': True,
            'reason': '',
            'file_exists': False,
            'file_size': 0,
            'file_extension': ''
        }

        if not image_path:
            result['valid'] = False
            result['reason'] = '图片路径为空'
            return result

        # 检查文件是否存在
        if not os.path.exists(image_path):
            result['valid'] = False
            result['reason'] = '图片文件不存在'
            return result

        result['file_exists'] = True

        # 检查文件大小
        try:
            result['file_size'] = os.path.getsize(image_path)
            if result['file_size'] == 0:
                result['valid'] = False
                result['reason'] = '图片文件为空'
                return result
        except OSError:
            result['valid'] = False
            result['reason'] = '无法读取图片文件'
            return result

        # 检查文件扩展名
        _, ext = os.path.splitext(image_path)
        result['file_extension'] = ext.lower()

        valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff'}
        if result['file_extension'] not in valid_extensions:
            result['valid'] = False
            result['reason'] = f'不支持的图片格式: {ext}'
            return result

        # 尝试打开图片验证完整性
        try:
            from PIL import Image
            with Image.open(image_path) as img:
                img.verify()  # 验证图片完整性
        except Exception as e:
            result['valid'] = False
            result['reason'] = f'图片文件损坏或格式错误: {str(e)}'
            return result

        result['reason'] = '图片文件有效'
        return result

    def validate_batch_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        验证批量处理结果

        Args:
            results: 批量处理结果列表

        Returns:
            验证结果
        """
        if not results:
            return {
                'valid': False,
                'reason': '处理结果为空',
                'statistics': {}
            }

        total_count = len(results)
        success_count = sum(1 for r in results if r.get('success', False))
        failed_count = total_count - success_count

        validation_result = {
            'valid': True,
            'reason': '',
            'statistics': {
                'total_count': total_count,
                'success_count': success_count,
                'failed_count': failed_count,
                'success_rate': success_count / total_count * 100 if total_count > 0 else 0
            }
        }

        # 检查成功率
        if validation_result['statistics']['success_rate'] < 50:
            validation_result['valid'] = False
            validation_result['reason'] = f'成功率过低 ({validation_result["statistics"]["success_rate"]:.1f}%)'

        # 检查必要的字段
        required_fields = ['asset_id', 'success', 'processing_time']
        for i, result in enumerate(results):
            for field in required_fields:
                if field not in result:
                    validation_result['valid'] = False
                    validation_result['reason'] = f'第{i+1}个结果缺少必要字段: {field}'
                    return validation_result

        validation_result['reason'] = '批量处理结果验证通过'
        return validation_result

    def get_validation_suggestions(self, validation_result: Dict[str, Any]) -> List[str]:
        """
        根据验证结果获取建议

        Args:
            validation_result: 验证结果

        Returns:
            建议列表
        """
        suggestions = []

        if not validation_result.get('valid'):
            reason = validation_result.get('reason', '')

            if '为空' in reason:
                suggestions.append('检查输入数据是否完整')
            elif '长度' in reason:
                suggestions.append('检查编码长度是否符合规范')
            elif '字符' in reason:
                suggestions.append('检查编码是否包含特殊字符')
            elif '格式' in reason:
                suggestions.append('检查编码格式是否正确')
            elif '不存在' in reason:
                suggestions.append('检查文件路径是否正确')
            elif '损坏' in reason:
                suggestions.append('检查图片文件是否完整')
            elif '成功率' in reason:
                suggestions.append('检查网络连接和API配置')
                suggestions.append('检查图片质量和识别模型设置')

        # 添加已有建议
        existing_suggestions = validation_result.get('suggestions', [])
        suggestions.extend(existing_suggestions)

        # 去重
        return list(set(suggestions))


# 全局验证器实例
_validator = None


def get_validator() -> Validator:
    """获取全局验证器实例"""
    global _validator
    if _validator is None:
        _validator = Validator()
    return _validator


# 测试函数
if __name__ == "__main__":
    validator = Validator()

    # 测试编码验证
    test_codes = ["ABC123456", "invalid-code!", "", "A1B2C3", "TOO_LONG_CODE_1234567890"]

    print("✅ 测试编码验证:")
    for code in test_codes:
        result = validator.validate_asset_code(code)
        print(f"   {code}: {'✅' if result['valid'] else '❌'} {result['reason']}")

    # 测试编码比较
    print("\n✅ 测试编码比较:")
    comparisons = [
        ("ABC123", "ABC123"),
        ("ABC123", "abc123"),
        ("ABC123", "ABC123456"),
        ("XYZ999", "ABC123")
    ]

    for code1, code2 in comparisons:
        result = validator.compare_codes(code1, code2)
        print(f"   {code1} vs {code2}: {'✅' if result['match'] else '❌'} {result['reason']}")

    print("\n✅ 验证器测试完成")