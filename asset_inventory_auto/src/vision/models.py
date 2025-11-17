"""
大模型API封装模块
封装通义千问VL和智谱GLM-4V的API调用

使用方法：
from src.vision.models import QwenVL, GLM4V

qwen = QwenVL(api_key)
result = qwen.extract_asset_code(image_path)

glm = GLM4V(api_key)
result = glm.extract_asset_code(image_path)
"""

import base64
import requests
import json
from typing import Optional, Dict, Any
from PIL import Image
import io
import logging
from src.config import config

logger = logging.getLogger(__name__)


class BaseVisionModel:
    """视觉模型基类，定义通用接口"""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def extract_asset_code(self, image_path: str) -> Dict[str, Any]:
        """
        提取图片中的资产编码

        Args:
            image_path: 图片文件路径

        Returns:
            Dict: {
                'success': bool,
                'code': str,  # 识别到的编码
                'confidence': str,  # 置信度描述
                'model_name': str,  # 模型名称
                'error_message': str  # 错误信息
            }
        """
        raise NotImplementedError

    def _image_to_base64(self, image_path: str) -> str:
        """将图片转换为base64格式"""
        try:
            with Image.open(image_path) as img:
                # 转换为RGB格式
                if img.mode != 'RGB':
                    img = img.convert('RGB')

                # 压缩图片以提高传输效率
                max_size = (1024, 1024)
                img.thumbnail(max_size, Image.Resampling.LANCZOS)

                # 转换为base64
                buffer = io.BytesIO()
                img.save(buffer, format='JPEG', quality=85)
                img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

                return img_base64
        except Exception as e:
            logger.error(f"图片转换失败: {e}")
            raise


class QwenVL(BaseVisionModel):
    """通义千问VL模型"""

    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.model_name = "通义千问VL"
        self.base_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"

    def extract_asset_code(self, image_path: str) -> Dict[str, Any]:
        """使用通义千问VL提取资产编码"""
        try:
            # 转换图片
            img_base64 = self._image_to_base64(image_path)

            # 构建请求
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }

            payload = {
                "model": "qwen-vl-plus",
                "input": {
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "image": f"data:image/jpeg;base64,{img_base64}"
                                },
                                {
                                    "text": self._get_qwen_prompt()
                                }
                            ]
                        }
                    ]
                },
                "parameters": {
                    "temperature": 0.1
                }
            }

            # 发送请求
            response = requests.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return self._parse_qwen_response(result)
            else:
                error_msg = f"API请求失败: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return {
                    'success': False,
                    'code': None,
                    'confidence': None,
                    'model_name': self.model_name,
                    'error_message': error_msg
                }

        except Exception as e:
            error_msg = f"通义千问VL处理失败: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'code': None,
                'confidence': None,
                'model_name': self.model_name,
                'error_message': error_msg
            }

    def _get_qwen_prompt(self) -> str:
        """获取通义千问专用的提示词"""
        return """
请仔细观察这张资产图片，找出其中的资产编码。

要求：
1. 资产编码通常是8-15位的数字和字母组合
2. 可能出现在标签、贴纸、设备铭牌、条形码旁等位置
3. 请仔细检查图片的各个角度和位置
4. 如果找到多个可能的编码，请返回最清晰、最明确的一个
5. 编码可能包含字母和数字，如：ABC123456、A001-B002等格式

请只返回识别到的资产编码，不要添加其他文字说明。
如果无法确定或找不到编码，请回答：未找到编码
"""

    def _parse_qwen_response(self, response_data: Dict) -> Dict[str, Any]:
        """解析通义千问的响应"""
        try:
            if 'output' in response_data and 'choices' in response_data['output']:
                choices = response_data['output']['choices']
                if choices and 'message' in choices[0]:
                    content = choices[0]['message']['content']
                    code = self._extract_code_from_response(content)

                    if code:
                        return {
                            'success': True,
                            'code': code,
                            'confidence': '高',
                            'model_name': self.model_name,
                            'error_message': None
                        }
                    else:
                        return {
                            'success': False,
                            'code': None,
                            'confidence': None,
                            'model_name': self.model_name,
                            'error_message': '响应中未找到有效的资产编码'
                        }

            return {
                'success': False,
                'code': None,
                'confidence': None,
                'model_name': self.model_name,
                'error_message': 'API响应格式异常'
            }

        except Exception as e:
            return {
                'success': False,
                'code': None,
                'confidence': None,
                'model_name': self.model_name,
                'error_message': f'响应解析失败: {str(e)}'
            }

    def _extract_code_from_response(self, content: str) -> Optional[str]:
        """从响应内容中提取资产编码"""
        import re

        # 常见的资产编码模式
        patterns = [
            r'[A-Za-z0-9]{8,15}',  # 8-15位字母数字组合
            r'[A-Za-z]+[-_]?\d+',   # 字母开头，可能包含连接符
            r'\d+[A-Za-z]+[-_]?\d+', # 数字开头，包含字母
        ]

        content = content.strip()

        # 检查是否表示未找到编码
        if any(keyword in content.lower() for keyword in ['未找到', '无法识别', 'not found', 'unable']):
            return None

        # 尝试匹配编码模式
        for pattern in patterns:
            matches = re.findall(pattern, content)
            if matches:
                # 返回最长的匹配（通常更完整）
                return max(matches, key=len)

        # 如果没有匹配到标准模式，尝试提取单行结果
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line and len(line) >= 6 and len(line) <= 20:
                # 简单验证：至少包含一个字母或数字
                if any(c.isalnum() for c in line):
                    return line

        return None


class GLM4V(BaseVisionModel):
    """智谱GLM-4V模型"""

    def __init__(self, api_key: str):
        super().__init__(api_key)
        self.model_name = "智谱GLM-4V"
        self.base_url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

    def extract_asset_code(self, image_path: str) -> Dict[str, Any]:
        """使用智谱GLM-4V提取资产编码"""
        try:
            # 转换图片
            img_base64 = self._image_to_base64(image_path)

            # 构建请求
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }

            payload = {
                "model": "glm-4v",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": self._get_glm_prompt()
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{img_base64}"
                                }
                            }
                        ]
                    }
                ],
                "temperature": 0.1,
                "max_tokens": 100
            }

            # 发送请求
            response = requests.post(
                self.base_url,
                headers=headers,
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                return self._parse_glm_response(result)
            else:
                error_msg = f"API请求失败: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return {
                    'success': False,
                    'code': None,
                    'confidence': None,
                    'model_name': self.model_name,
                    'error_message': error_msg
                }

        except Exception as e:
            error_msg = f"智谱GLM-4V处理失败: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'code': None,
                'confidence': None,
                'model_name': self.model_name,
                'error_message': error_msg
            }

    def _get_glm_prompt(self) -> str:
        """获取智谱GLM专用的提示词"""
        return """
这是一张资产盘点图片，请提取其中的资产编码。

注意要点：
1. 资产编码是设备的唯一标识符
2. 通常以字母数字组合形式出现
3. 可能在标签、贴纸、铭牌或其他位置
4. 请仔细识别确保编码的准确性
5. 资产编码长度通常在6-20位之间

请直接返回识别到的资产编码，如果无法确定，请回答"无法识别"。
"""

    def _parse_glm_response(self, response_data: Dict) -> Dict[str, Any]:
        """解析智谱GLM的响应"""
        try:
            if 'choices' in response_data and response_data['choices']:
                choice = response_data['choices'][0]
                if 'message' in choice and 'content' in choice['message']:
                    content = choice['message']['content']
                    code = self._extract_code_from_response(content)

                    if code:
                        return {
                            'success': True,
                            'code': code,
                            'confidence': '高',
                            'model_name': self.model_name,
                            'error_message': None
                        }
                    else:
                        return {
                            'success': False,
                            'code': None,
                            'confidence': None,
                            'model_name': self.model_name,
                            'error_message': '响应中未找到有效的资产编码'
                        }

            return {
                'success': False,
                'code': None,
                'confidence': None,
                'model_name': self.model_name,
                'error_message': 'API响应格式异常'
            }

        except Exception as e:
            return {
                'success': False,
                'code': None,
                'confidence': None,
                'model_name': self.model_name,
                'error_message': f'响应解析失败: {str(e)}'
            }

    def _extract_code_from_response(self, content: str) -> Optional[str]:
        """从响应内容中提取资产编码（复用通义千问的逻辑）"""
        # 复用通义千问的编码提取逻辑
        qwen_instance = QwenVL("")  # 创建临时实例用于调用方法
        return qwen_instance._extract_code_from_response(content)


# 工厂函数
def create_vision_models():
    """创建视觉模型实例"""
    return {
        'qwen': QwenVL(config.dashscope_api_key),
        'glm': GLM4V(config.zhipuai_api_key)
    }


# 测试函数
if __name__ == "__main__":
    # 简单测试代码
    logging.basicConfig(level=logging.INFO)

    # 创建模型实例
    models = create_vision_models()

    print("✅ 模型创建成功:")
    for name, model in models.items():
        print(f"   {name}: {model.model_name}")

    print("\n注意：需要配置有效的API密钥才能实际调用模型")