"""
资产盘点自动化系统主程序
整合所有模块，提供完整的自动化盘点功能

使用方法：
python src/main.py

或通过启动脚本：
python run.py
"""

import sys
import logging
import time
from typing import Dict, Any

# 添加项目根目录到Python路径
sys.path.insert(0, '.')

from src.config import config
from src.core.inventory_processor import InventoryProcessor
from src.core.state_manager import get_state_manager
from src.utils.logger import get_inventory_logger


def setup_environment():
    """设置运行环境"""
    # 确保必要目录存在
    import os
    directories = ['logs', 'data', 'temp']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def print_banner():
    """打印程序横幅"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                资产盘点自动化系统 v1.0.0                        ║
║                     基于双模型的智能盘点工具                    ║
║                                                               ║
║  功能特性：                                                   ║
║  ✓ 自动登录易盘点网站                                        ║
║  ✓ 双模型识别资产编码（通义千问VL + 智谱GLM-4V）              ║
║  ✓ 智能比对和自动审批                                        ║
║  ✓ 支持断点续传和详细日志                                    ║
║                                                               ║
║  作者：浮浮酱                                                ║
║  版本：1.0.0                                                 ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def get_inventory_id_interactive():
    """交互式获取盘点ID"""
    import os  # 确保在函数内部导入os模块
    current_id = config.inventory_id
    print(f"\n🔢 盘点ID配置：")
    print(f"   当前盘点ID: {current_id}")

    try:
        user_input = input(f"   请输入盘点ID（直接回车使用当前值 {current_id}）: ").strip()

        if user_input:
            # 验证输入是否为数字
            if user_input.isdigit():
                # 临时设置环境变量
                os.environ['INVENTORY_ID'] = user_input
                print(f"   ✅ 已设置盘点ID为: {user_input}")
                return user_input
            else:
                print(f"   ⚠️  输入无效，使用默认值: {current_id}")
                return current_id
        else:
            print(f"   ✅ 使用默认盘点ID: {current_id}")
            return current_id

    except (KeyboardInterrupt, EOFError):
        print(f"\n   用户取消，使用默认盘点ID: {current_id}")
        return current_id

def print_configuration():
    """打印配置信息"""
    # 交互式获取盘点ID
    inventory_id = get_inventory_id_interactive()

    print("\n" + "="*60)
    print("📋 当前配置信息：")
    print("="*60)

    configs = config.get_all_configs()
    for key, value in configs.items():
        print(f"   {key:20}: {value}")

    print(f"\n🌐 目标网站：")
    print(f"   登录页面: {config.login_url}")
    print(f"   审核页面: {config.audit_url}")
    print(f"   盘点ID: {inventory_id}")
    print(f"   批量大小: {config.batch_size}")

    print(f"\n🤖 AI模型配置：")
    print(f"   主模型: 通义千问VL")
    print(f"   备用模型: 智谱GLM-4V")
    print(f"   互备策略: 双模型自动切换")


def check_prerequisites() -> bool:
    """检查运行前提条件"""
    print("\n🔍 检查运行环境...")

    # 检查API密钥配置
    if not config.dashscope_api_key or config.dashscope_api_key.startswith('your_'):
        print("❌ 通义千问VL API密钥未配置")
        print("   请在.env文件中设置DASHSCOPE_API_KEY")
        return False

    if not config.zhipuai_api_key or config.zhipuai_api_key.startswith('your_'):
        print("❌ 智谱AI API密钥未配置")
        print("   请在.env文件中设置ZHIPUAI_API_KEY")
        return False

    print("✅ API密钥配置检查通过")

    # 检查网络连接（简单检查）
    try:
        import requests
        response = requests.get("https://www.baidu.com", timeout=5)
        print("✅ 网络连接正常")
    except Exception:
        print("⚠️  网络连接检查失败，请确保网络正常")

    return True


def load_saved_state() -> Dict[str, Any]:
    """加载保存的状态"""
    state_manager = get_state_manager()
    saved_state = state_manager.load_processing_state()

    if saved_state:
        print(f"\n📂 发现已保存的处理状态：")
        print(f"   会话ID: {saved_state.get('session_id')}")
        print(f"   保存时间: {saved_state.get('timestamp')}")

        state_data = saved_state.get('state_data', {})
        if 'current_asset_index' in state_data:
            print(f"   当前进度: 第{state_data['current_asset_index']}个资产")

        if 'statistics' in state_data:
            stats = state_data['statistics']
            print(f"   处理统计: 总数={stats.get('total', 0)}, "
                  f"通过={stats.get('approved', 0)}, "
                  f"跳过={stats.get('skipped', 0)}")

        return saved_state

    return None


def confirm_continue_with_saved_state(saved_state: Dict[str, Any]) -> bool:
    """确认是否从保存的状态继续"""
    print("\n🤔 是否从上次中断的位置继续处理？")
    print("   [1] 是，继续上次的处理")
    print("   [2] 否，重新开始处理")

    try:
        choice = input("   请选择 [1/2]: ").strip()
        return choice == '1'
    except (KeyboardInterrupt, EOFError):
        print("\n   用户取消操作")
        return False


def run_with_resume() -> Dict[str, Any]:
    """带断点续传的运行模式"""
    print("\n🚀 启动断点续传模式...")

    # 检查是否有保存的状态
    saved_state = load_saved_state()
    if saved_state and confirm_continue_with_saved_state(saved_state):
        print("✅ 从保存的状态继续处理")
        # TODO: 实现从保存状态恢复的逻辑
        # 这里需要根据实际的状态结构来实现恢复逻辑
        print("⚠️  断点续传功能正在开发中，将使用全新开始模式")

    return run_fresh()


def run_fresh() -> Dict[str, Any]:
    """全新开始运行模式"""
    print("\n🚀 启动全新处理模式...")

    # 创建处理器实例
    processor = InventoryProcessor()
    inventory_logger = get_inventory_logger()

    # 记录会话开始
    inventory_logger.log_session_start()

    try:
        # 运行处理流程
        start_time = time.time()
        result = processor.run()
        end_time = time.time()

        if result.get('success'):
            # 处理成功
            statistics = result.get('statistics', {})
            statistics['total_execution_time'] = end_time - start_time

            print("\n" + "="*60)
            print("🎉 资产盘点处理完成！")
            print("="*60)
            print(f"⏱️  总耗时: {statistics.get('total_execution_time', 0):.2f} 秒")
            print(f"📊 处理统计:")
            print(f"   总处理数量: {statistics.get('total_processed', 0)}")
            print(f"   审批通过: {statistics.get('approved_count', 0)}")
            print(f"   跳过数量: {statistics.get('skipped_count', 0)}")
            print(f"   处理失败: {statistics.get('failed_count', 0)}")

            success_rate = 0
            total = statistics.get('total_processed', 0)
            if total > 0:
                success_rate = (statistics.get('approved_count', 0) + statistics.get('skipped_count', 0)) / total * 100

            print(f"   成功率: {success_rate:.1f}%")

            # 显示处理报告
            if 'report' in result:
                print("\n📋 详细处理报告:")
                print(result['report'])

            # 记录会话结束
            inventory_logger.log_session_end(statistics)

            return result

        else:
            # 处理失败
            error_message = result.get('error_message', '未知错误')
            print(f"\n❌ 资产盘点处理失败: {error_message}")
            inventory_logger.log_error("处理流程失败", Exception(error_message))
            return result

    except KeyboardInterrupt:
        print("\n\n⏹️  用户中断处理流程")
        inventory_logger.log_warning("用户中断处理流程")
        return {'success': False, 'error_message': '用户中断'}

    except Exception as e:
        print(f"\n💥 处理过程中发生异常: {e}")
        inventory_logger.log_error("处理流程异常", e)
        return {'success': False, 'error_message': str(e)}


def main():
    """主函数"""
    try:
        # 设置横幅和配置信息
        print_banner()
        print_configuration()

        # 检查运行环境
        if not check_prerequisites():
            print("\n❌ 环境检查失败，请解决上述问题后重试")
            return 1

        # 确认是否开始处理
        print("\n" + "="*60)
        print("🚀 准备开始资产盘点自动化处理")
        print("="*60)

        try:
            confirm = input("是否开始处理？[Y/n]: ").strip().lower()
            if confirm and confirm not in ['y', 'yes', '是', '']:
                print("用户取消操作")
                return 0
        except (KeyboardInterrupt, EOFError):
            print("\n用户取消操作")
            return 0

        # 选择运行模式
        print("\n选择运行模式：")
        print("   [1] 断点续传模式（如果存在保存的状态）")
        print("   [2] 全新开始模式")

        try:
            mode_choice = input("请选择 [1/2]: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n用户取消操作")
            return 0

        # 执行处理
        if mode_choice == '1':
            result = run_with_resume()
        else:
            result = run_fresh()

        # 根据结果返回退出码
        return 0 if result.get('success') else 1

    except KeyboardInterrupt:
        print("\n\n👋 程序被用户中断，再见！")
        return 0

    except Exception as e:
        print(f"\n💥 程序运行异常: {e}")
        logging.error(f"程序运行异常: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    # 设置运行环境
    setup_environment()

    # 运行主程序
    exit_code = main()
    sys.exit(exit_code)