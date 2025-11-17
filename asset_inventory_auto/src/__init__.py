"""
资产盘点自动化系统
基于双模型大图像识别的智能盘点工具

主要功能：
1. 自动登录易盘点网站
2. 批量处理资产盘点明细
3. 双模型识别图片中的资产编码
4. 智能比对和自动审批
5. 支持断点续传和详细日志

技术栈：
- Selenium WebDriver：浏览器自动化
- 通义千问VL：主识别模型
- 智谱GLM-4V：备用识别模型
- PIL：图像处理

作者：浮浮酱
版本：1.0.0
"""

__version__ = '1.0.0'
__author__ = '浮浮酱'
__description__ = '基于双模型的智能资产盘点自动化系统'

# 导入核心组件
from src.config import config

# 确保必要目录存在
import os

def ensure_directories():
    """确保必要的目录存在"""
    directories = [
        'logs',
        'data',
        'temp'
    ]

    for directory in directories:
        os.makedirs(directory, exist_ok=True)

# 自动创建必要目录
ensure_directories()