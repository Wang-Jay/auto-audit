"""
配置管理模块
加载和管理系统配置信息，包括API密钥、网站信息、浏览器设置等

使用方法：
from src.config import Config
config = Config()
print(config.dashscope_api_key)
"""
import os
from dotenv import load_dotenv
from typing import Optional


class Config:
    """系统配置类，统一管理所有配置信息"""

    def __init__(self):
        """初始化配置，自动加载.env文件"""
        # 加载环境变量
        load_dotenv()

        # 验证必要配置
        self._validate_required_configs()

    @property
    def dashscope_api_key(self) -> str:
        """通义千问VL API密钥"""
        return os.getenv('DASHSCOPE_API_KEY', '')

    @property
    def zhipuai_api_key(self) -> str:
        """智谱AI API密钥"""
        return os.getenv('ZHIPUAI_API_KEY', '')

    @property
    def epandian_username(self) -> str:
        """易盘点用户名"""
        return os.getenv('EPANDIAN_USERNAME', 'yali.chen@17zuoye.com')

    @property
    def epandian_password(self) -> str:
        """易盘点密码"""
        return os.getenv('EPANDIAN_PASSWORD', '1234qwer')

    @property
    def login_url(self) -> str:
        """登录页面URL"""
        return 'https://www.epandian.com/views/login'

    @property
    def inventory_detail_url(self) -> str:
        """盘点详情页面URL"""
        inventory_id = self.inventory_id
        return f'https://www.epandian.com/v3/asset/inventory/{inventory_id}/detail'

    @property
    def audit_url(self) -> str:
        """审核页面URL（实际是detail页面）"""
        inventory_id = self.inventory_id
        return f'https://www.epandian.com/v3/asset/inventory/{inventory_id}/detail'

    @property
    def inventory_id(self) -> str:
        """盘点ID"""
        return os.getenv('INVENTORY_ID', '58857')

    # 浏览器配置
    @property
    def browser_type(self) -> str:
        """浏览器类型"""
        return os.getenv('BROWSER_TYPE', 'chrome').lower()

    @property
    def headless_mode(self) -> bool:
        """无头模式开关"""
        return os.getenv('HEADLESS_MODE', 'false').lower() == 'true'

    @property
    def page_load_timeout(self) -> int:
        """页面加载超时时间（秒）"""
        return int(os.getenv('PAGE_LOAD_TIMEOUT', '30'))

    @property
    def element_wait_timeout(self) -> int:
        """元素等待超时时间（秒）"""
        return int(os.getenv('ELEMENT_WAIT_TIMEOUT', '10'))

    # 日志配置
    @property
    def log_level(self) -> str:
        """日志级别"""
        return os.getenv('LOG_LEVEL', 'INFO').upper()

    @property
    def log_file(self) -> str:
        """日志文件路径"""
        return os.getenv('LOG_FILE', 'logs/inventory.log')

    @property
    def max_log_size_mb(self) -> int:
        """日志文件最大大小（MB）"""
        return int(os.getenv('MAX_LOG_SIZE_MB', '50'))

    @property
    def backup_count(self) -> int:
        """日志备份数量"""
        return int(os.getenv('BACKUP_COUNT', '5'))

    # 处理配置
    @property
    def batch_size(self) -> int:
        """批处理大小"""
        return int(os.getenv('BATCH_SIZE', '100'))

    @property
    def max_retry_times(self) -> int:
        """最大重试次数"""
        return int(os.getenv('MAX_RETRY_TIMES', '3'))

    @property
    def min_delay_seconds(self) -> int:
        """最小延迟时间（秒）"""
        return int(os.getenv('MIN_DELAY_SECONDS', '2'))

    @property
    def max_delay_seconds(self) -> int:
        """最大延迟时间（秒）"""
        return int(os.getenv('MAX_DELAY_SECONDS', '5'))

    def _validate_required_configs(self):
        """验证必要的配置项是否存在"""
        required_configs = [
            ('DASHSCOPE_API_KEY', self.dashscope_api_key),
            ('ZHIPUAI_API_KEY', self.zhipuai_api_key),
        ]

        missing_configs = []
        for config_name, config_value in required_configs:
            if not config_value or config_value == f'your_{config_name.lower()}_here':
                missing_configs.append(config_name)

        if missing_configs:
            raise ValueError(
                f"以下配置项缺失，请检查.env文件：{', '.join(missing_configs)}\n"
                "请参考.env.example文件创建正确的.env配置文件"
            )

    def get_all_configs(self) -> dict:
        """获取所有配置信息（用于调试）"""
        return {
            'dashscope_api_key': '***' if self.dashscope_api_key else '未配置',
            'zhipuai_api_key': '***' if self.zhipuai_api_key else '未配置',
            'epandian_username': self.epandian_username,
            'epandian_password': '***已配置***' if self.epandian_password else '未配置',
            'browser_type': self.browser_type,
            'headless_mode': self.headless_mode,
            'page_load_timeout': self.page_load_timeout,
            'element_wait_timeout': self.element_wait_timeout,
            'log_level': self.log_level,
            'log_file': self.log_file,
            'batch_size': self.batch_size,
            'max_retry_times': self.max_retry_times,
        }


# 全局配置实例
config = Config()