#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
资产盘点自动化系统启动脚本
一键启动智能盘点程序

使用方法：
python run.py

功能：
1. 检查环境和配置
2. 启动主程序
3. 异常处理和友好提示

作者：浮浮酱
版本：1.0.0
"""

import sys
import os
import logging
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def setup_logging():
    """设置基础日志"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('logs/system.log', encoding='utf-8')
        ]
    )

def check_environment():
    """检查运行环境"""
    print("🔍 正在检查运行环境...")

    # 检查Python版本
    python_version = sys.version_info
    if python_version < (3, 8):
        print(f"❌ Python版本过低：当前{python_version.major}.{python_version.minor}，需要3.8+")
        return False

    print(f"✅ Python版本：{python_version.major}.{python_version.minor}.{python_version.micro}")

    # 检查必要文件
    env_file = project_root / '.env'
    if not env_file.exists():
        print("❌ 未找到.env配置文件")
        print("📝 请复制.env.example为.env并配置相关API密钥")
        return False

    print("✅ 配置文件检查通过")

    # 检查目录结构
    required_dirs = ['logs', 'data', 'temp']
    for dir_name in required_dirs:
        dir_path = project_root / dir_name
        if not dir_path.exists():
            print(f"📁 创建目录：{dir_name}")
            dir_path.mkdir(exist_ok=True)

    print("✅ 目录结构检查通过")

    return True

def check_dependencies():
    """检查依赖包"""
    print("📦 正在检查依赖包...")

    try:
        import selenium
        print(f"✅ selenium: {selenium.__version__}")
    except ImportError:
        print("❌ selenium未安装，请运行：pip install -r requirements.txt")
        return False

    try:
        import requests
        print(f"✅ requests: {requests.__version__}")
    except ImportError:
        print("❌ requests未安装，请运行：pip install -r requirements.txt")
        return False

    try:
        from PIL import Image
        print("✅ Pillow已安装")
    except ImportError:
        print("❌ Pillow未安装，请运行：pip install -r requirements.txt")
        return False

    try:
        import dotenv
        print("✅ python-dotenv已安装")
    except ImportError:
        print("❌ python-dotenv未安装，请运行：pip install -r requirements.txt")
        return False

    print("✅ 依赖检查通过")
    return True

def main():
    """主函数"""
    print("=" * 50)
    print("🚀 资产盘点自动化系统启动中...")
    print("=" * 50)

    # 设置日志
    setup_logging()
    logger = logging.getLogger(__name__)

    try:
        # 环境检查
        if not check_environment():
            print("\n❌ 环境检查失败，请解决上述问题后重试")
            return

        # 依赖检查
        if not check_dependencies():
            print("\n❌ 依赖检查失败，请运行：pip install -r requirements.txt")
            return

        # 配置检查
        try:
            from src.config import config
            print("✅ 配置加载成功")

            # 显示配置信息（隐藏敏感信息）
            configs = config.get_all_configs()
            print("\n📋 当前配置信息：")
            for key, value in configs.items():
                print(f"   {key}: {value}")

        except Exception as e:
            print(f"❌ 配置加载失败：{e}")
            return

        print("\n✅ 环境检查完成，正在启动主程序...")
        print("=" * 50)

        # 启动主程序
        from src.main import main as app_main
        app_main()

    except KeyboardInterrupt:
        print("\n\n⏹️  用户中断程序执行")
    except Exception as e:
        logger.error(f"程序运行异常：{e}", exc_info=True)
        print(f"\n❌ 程序运行异常：{e}")
        print("📝 详细错误信息请查看日志文件：logs/system.log")

if __name__ == "__main__":
    main()