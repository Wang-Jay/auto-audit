"""
日志记录工具模块
提供统一的日志记录功能

使用方法：
from src.utils.logger import setup_logger, get_logger

logger = setup_logger(__name__)
logger.info("这是一条日志信息")
"""

import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path
from typing import Optional
from src.config import config


def setup_logger(name: str, log_file: Optional[str] = None, level: Optional[str] = None) -> logging.Logger:
    """
    设置日志记录器

    Args:
        name: 日志记录器名称
        log_file: 日志文件路径（可选）
        level: 日志级别（可选）

    Returns:
        配置好的日志记录器
    """
    logger = logging.getLogger(name)

    # 避免重复添加处理器
    if logger.handlers:
        return logger

    # 设置日志级别
    log_level = getattr(logging, level or config.log_level, logging.INFO)
    logger.setLevel(log_level)

    # 创建日志目录
    log_file_path = log_file or config.log_file
    log_dir = os.path.dirname(log_file_path)
    if log_dir:
        Path(log_dir).mkdir(parents=True, exist_ok=True)

    # 1. 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)

    # 控制台格式
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    # 2. 文件处理器（轮转）
    try:
        # 计算最大字节数
        max_bytes = config.max_log_size_mb * 1024 * 1024
        backup_count = config.backup_count

        file_handler = logging.handlers.RotatingFileHandler(
            log_file_path,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(log_level)

        # 文件格式（更详细）
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    except Exception as e:
        # 如果文件处理器创建失败，至少保证控制台输出正常
        console_handler.handle(
            logging.LogRecord(
                name=name,
                level=logging.WARNING,
                pathname='',
                lineno=0,
                msg=f'无法创建文件日志处理器: {e}',
                args=(),
                exc_info=None
            )
        )

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    获取日志记录器（如果不存在则创建）

    Args:
        name: 日志记录器名称

    Returns:
        日志记录器
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        return setup_logger(name)
    return logger


class InventoryLogger:
    """资产盘点专用日志记录器"""

    def __init__(self):
        self.logger = setup_logger('inventory_processor')
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')

    def log_session_start(self):
        """记录会话开始"""
        self.logger.info("=" * 60)
        self.logger.info(f"资产盘点自动化会话开始 - 会话ID: {self.session_id}")
        self.logger.info("=" * 60)

    def log_session_end(self, stats: dict):
        """记录会话结束"""
        self.logger.info("=" * 60)
        self.logger.info("资产盘点自动化会话结束")
        self.logger.info(f"处理统计: 总数={stats.get('total_processed', 0)}, "
                        f"通过={stats.get('approved_count', 0)}, "
                        f"跳过={stats.get('skipped_count', 0)}, "
                        f"失败={stats.get('failed_count', 0)}")
        self.logger.info("=" * 60)

    def log_asset_processing_start(self, asset_id: str):
        """记录资产处理开始"""
        self.logger.info(f"开始处理资产: {asset_id}")

    def log_asset_processing_end(self, asset_id: str, result: dict):
        """记录资产处理结束"""
        status = "✅ 成功" if result.get('success') else "❌ 失败"
        action = result.get('action', '未知操作')
        time_spent = result.get('processing_time', 0)

        self.logger.info(f"资产处理完成: {asset_id} - {status} - {action} - 耗时{time_spent:.2f}s")

    def log_image_recognition(self, asset_id: str, image_index: int, result: dict):
        """记录图片识别结果"""
        if result.get('success'):
            model = result.get('primary_model', '未知模型')
            code = result.get('code', '未知编码')
            confidence = result.get('confidence', '未知置信度')
            self.logger.info(f"图片识别成功: {asset_id} - 图片{image_index+1} - {model} - {code} - {confidence}")
        else:
            error = result.get('error_message', '未知错误')
            self.logger.warning(f"图片识别失败: {asset_id} - 图片{image_index+1} - {error}")

    def log_code_comparison(self, asset_id: str, web_code: str, recognized_codes: list, match_result: bool):
        """记录编码比对结果"""
        recognized_list = [f"{c['code']}({c['model']})" for c in recognized_codes]
        status = "✅ 匹配" if match_result else "❌ 不匹配"

        self.logger.info(f"编码比对: {asset_id} - 网页编码:{web_code} - 识别编码:{recognized_list} - {status}")

    def log_browser_action(self, action: str, success: bool, details: str = ""):
        """记录浏览器操作"""
        status = "✅" if success else "❌"
        message = f"浏览器操作: {action} - {status}"
        if details:
            message += f" - {details}"

        if success:
            self.logger.info(message)
        else:
            self.logger.error(message)

    def log_api_call(self, model_name: str, success: bool, processing_time: float = 0, error: str = ""):
        """记录API调用"""
        status = "✅ 成功" if success else "❌ 失败"
        message = f"API调用: {model_name} - {status} - 耗时{processing_time:.2f}s"

        if error:
            message += f" - 错误: {error}"

        if success:
            self.logger.debug(message)
        else:
            self.logger.warning(message)

    def log_error(self, operation: str, error: Exception, context: str = ""):
        """记录错误信息"""
        message = f"操作异常: {operation} - {type(error).__name__}: {str(error)}"
        if context:
            message += f" - 上下文: {context}"

        self.logger.error(message, exc_info=True)

    def log_warning(self, message: str):
        """记录警告信息"""
        self.logger.warning(f"⚠️  {message}")

    def log_info(self, message: str):
        """记录一般信息"""
        self.logger.info(f"ℹ️  {message}")

    def log_debug(self, message: str):
        """记录调试信息"""
        self.logger.debug(f"🐛 {message}")


# 全局日志记录器实例
_inventory_logger = None


def get_inventory_logger() -> InventoryLogger:
    """获取资产盘点专用日志记录器"""
    global _inventory_logger
    if _inventory_logger is None:
        _inventory_logger = InventoryLogger()
    return _inventory_logger


# 测试函数
if __name__ == "__main__":
    # 测试日志功能
    logger = setup_logger("test_logger")
    inventory_logger = InventoryLogger()

    logger.info("这是一条测试日志")
    inventory_logger.log_session_start()
    inventory_logger.log_asset_processing_start("TEST001")
    inventory_logger.log_session_end({'total_processed': 1, 'approved_count': 1, 'skipped_count': 0, 'failed_count': 0})

    print("✅ 日志模块测试完成")