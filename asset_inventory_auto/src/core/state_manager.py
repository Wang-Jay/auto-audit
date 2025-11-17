"""
状态管理和持久化模块
处理断点续传、进度保存、状态恢复等功能

使用方法：
from src.core.state_manager import StateManager

state_manager = StateManager()
state_manager.save_progress(current_data)
restored_data = state_manager.load_progress()
"""

import os
import pickle
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

from src.config import config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class StateManager:
    """状态管理器"""

    def __init__(self):
        """初始化状态管理器"""
        self.data_dir = "data"
        self.state_file = os.path.join(self.data_dir, "processing_state.pkl")
        self.progress_file = os.path.join(self.data_dir, "progress.json")
        self.backup_file = os.path.join(self.data_dir, "processing_state_backup.pkl")
        self.current_session = self._generate_session_id()

        # 确保数据目录存在
        Path(self.data_dir).mkdir(parents=True, exist_ok=True)

    def _generate_session_id(self) -> str:
        """生成会话ID"""
        return datetime.now().strftime('%Y%m%d_%H%M%S')

    def save_processing_state(self, state_data: Dict[str, Any]) -> bool:
        """
        保存处理状态

        Args:
            state_data: 状态数据

        Returns:
            bool: 保存是否成功
        """
        try:
            logger.info("正在保存处理状态...")

            # 准备状态数据
            state = {
                'session_id': self.current_session,
                'timestamp': datetime.now().isoformat(),
                'state_data': state_data
            }

            # 保存主状态文件
            with open(self.state_file, 'wb') as f:
                pickle.dump(state, f)

            # 创建备份
            with open(self.backup_file, 'wb') as f:
                pickle.dump(state, f)

            logger.info(f"处理状态保存成功: {self.state_file}")
            return True

        except Exception as e:
            logger.error(f"保存处理状态时发生异常: {e}")
            return False

    def load_processing_state(self) -> Optional[Dict[str, Any]]:
        """
        加载处理状态

        Returns:
            状态数据或None
        """
        try:
            logger.info("正在加载处理状态...")

            # 检查主状态文件是否存在
            if not os.path.exists(self.state_file):
                logger.info("未找到状态文件，这是首次运行")
                return None

            # 加载状态文件
            with open(self.state_file, 'rb') as f:
                state = pickle.load(f)

            # 验证状态数据
            if not self._validate_state_data(state):
                logger.warning("状态数据验证失败，尝试加载备份")
                return self._load_backup_state()

            logger.info(f"处理状态加载成功，会话ID: {state.get('session_id')}")
            return state

        except Exception as e:
            logger.error(f"加载处理状态时发生异常: {e}")
            return self._load_backup_state()

    def _load_backup_state(self) -> Optional[Dict[str, Any]]:
        """加载备份状态"""
        try:
            if os.path.exists(self.backup_file):
                with open(self.backup_file, 'rb') as f:
                    state = pickle.load(f)

                if self._validate_state_data(state):
                    logger.info("备份状态加载成功")
                    return state

        except Exception as e:
            logger.error(f"加载备份状态时发生异常: {e}")

        logger.warning("无法加载任何状态文件")
        return None

    def _validate_state_data(self, state: Dict[str, Any]) -> bool:
        """验证状态数据"""
        try:
            required_keys = ['session_id', 'timestamp', 'state_data']
            for key in required_keys:
                if key not in state:
                    logger.warning(f"状态数据缺少必要字段: {key}")
                    return False

            # 验证时间戳格式
            datetime.fromisoformat(state['timestamp'])

            return True

        except Exception as e:
            logger.warning(f"状态数据验证失败: {e}")
            return False

    def save_progress(self, progress_data: Dict[str, Any]) -> bool:
        """
        保存进度信息

        Args:
            progress_data: 进度数据

        Returns:
            bool: 保存是否成功
        """
        try:
            logger.info("正在保存进度信息...")

            progress = {
                'session_id': self.current_session,
                'timestamp': datetime.now().isoformat(),
                'progress': progress_data
            }

            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(progress, f, ensure_ascii=False, indent=2)

            logger.info(f"进度信息保存成功: {self.progress_file}")
            return True

        except Exception as e:
            logger.error(f"保存进度信息时发生异常: {e}")
            return False

    def load_progress(self) -> Optional[Dict[str, Any]]:
        """
        加载进度信息

        Returns:
            进度数据或None
        """
        try:
            logger.info("正在加载进度信息...")

            if not os.path.exists(self.progress_file):
                logger.info("未找到进度文件")
                return None

            with open(self.progress_file, 'r', encoding='utf-8') as f:
                progress = json.load(f)

            logger.info(f"进度信息加载成功，会话ID: {progress.get('session_id')}")
            return progress

        except Exception as e:
            logger.error(f"加载进度信息时发生异常: {e}")
            return None

    def create_checkpoint(self, checkpoint_name: str, data: Dict[str, Any]) -> bool:
        """
        创建检查点

        Args:
            checkpoint_name: 检查点名称
            data: 检查点数据

        Returns:
            bool: 创建是否成功
        """
        try:
            checkpoint_file = os.path.join(self.data_dir, f"checkpoint_{checkpoint_name}.pkl")

            checkpoint = {
                'name': checkpoint_name,
                'session_id': self.current_session,
                'timestamp': datetime.now().isoformat(),
                'data': data
            }

            with open(checkpoint_file, 'wb') as f:
                pickle.dump(checkpoint, f)

            logger.info(f"检查点创建成功: {checkpoint_file}")
            return True

        except Exception as e:
            logger.error(f"创建检查点时发生异常: {e}")
            return False

    def load_checkpoint(self, checkpoint_name: str) -> Optional[Dict[str, Any]]:
        """
        加载检查点

        Args:
            checkpoint_name: 检查点名称

        Returns:
            检查点数据或None
        """
        try:
            checkpoint_file = os.path.join(self.data_dir, f"checkpoint_{checkpoint_name}.pkl")

            if not os.path.exists(checkpoint_file):
                logger.info(f"未找到检查点: {checkpoint_name}")
                return None

            with open(checkpoint_file, 'rb') as f:
                checkpoint = pickle.load(f)

            logger.info(f"检查点加载成功: {checkpoint_name}")
            return checkpoint

        except Exception as e:
            logger.error(f"加载检查点时发生异常: {e}")
            return None

    def clear_state(self) -> bool:
        """
        清除所有状态文件

        Returns:
            bool: 清除是否成功
        """
        try:
            files_to_remove = [
                self.state_file,
                self.backup_file,
                self.progress_file
            ]

            removed_count = 0
            for file_path in files_to_remove:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    removed_count += 1
                    logger.info(f"已删除状态文件: {file_path}")

            # 清理旧的检查点文件（保留最近5个）
            self._cleanup_old_checkpoints(keep_count=5)

            logger.info(f"状态清理完成，删除了{removed_count}个文件")
            return True

        except Exception as e:
            logger.error(f"清除状态文件时发生异常: {e}")
            return False

    def _cleanup_old_checkpoints(self, keep_count: int = 5):
        """清理旧的检查点文件"""
        try:
            checkpoint_files = []
            for file_name in os.listdir(self.data_dir):
                if file_name.startswith('checkpoint_') and file_name.endswith('.pkl'):
                    file_path = os.path.join(self.data_dir, file_name)
                    mtime = os.path.getmtime(file_path)
                    checkpoint_files.append((mtime, file_path, file_name))

            # 按修改时间排序，保留最新的几个
            checkpoint_files.sort(reverse=True)

            files_to_remove = checkpoint_files[keep_count:]
            for mtime, file_path, file_name in files_to_remove:
                os.remove(file_path)
                logger.info(f"已删除旧检查点: {file_name}")

        except Exception as e:
            logger.warning(f"清理旧检查点时发生异常: {e}")

    def get_session_history(self) -> List[Dict[str, Any]]:
        """
        获取会话历史

        Returns:
            会话历史列表
        """
        try:
            history = []

            # 从主状态文件获取
            if os.path.exists(self.state_file):
                with open(self.state_file, 'rb') as f:
                    state = pickle.load(f)
                    history.append({
                        'type': 'current',
                        'session_id': state.get('session_id'),
                        'timestamp': state.get('timestamp'),
                        'file': 'processing_state.pkl'
                    })

            # 从备份文件获取
            if os.path.exists(self.backup_file):
                with open(self.backup_file, 'rb') as f:
                    backup_state = pickle.load(f)
                    history.append({
                        'type': 'backup',
                        'session_id': backup_state.get('session_id'),
                        'timestamp': backup_state.get('timestamp'),
                        'file': 'processing_state_backup.pkl'
                    })

            # 从检查点文件获取
            for file_name in os.listdir(self.data_dir):
                if file_name.startswith('checkpoint_') and file_name.endswith('.pkl'):
                    file_path = os.path.join(self.data_dir, file_name)
                    try:
                        with open(file_path, 'rb') as f:
                            checkpoint = pickle.load(f)
                            history.append({
                                'type': 'checkpoint',
                                'session_id': checkpoint.get('session_id'),
                                'timestamp': checkpoint.get('timestamp'),
                                'checkpoint_name': checkpoint.get('name'),
                                'file': file_name
                            })
                    except:
                        continue

            # 按时间戳排序
            history.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            return history

        except Exception as e:
            logger.error(f"获取会话历史时发生异常: {e}")
            return []

    def export_session_data(self, session_id: str, export_path: str = None) -> bool:
        """
        导出会话数据

        Args:
            session_id: 会话ID
            export_path: 导出路径（可选）

        Returns:
            bool: 导出是否成功
        """
        try:
            if not export_path:
                export_path = os.path.join(self.data_dir, f"session_{session_id}_export.json")

            # 收集会话相关数据
            session_data = {
                'session_id': session_id,
                'export_timestamp': datetime.now().isoformat(),
                'state': None,
                'progress': None,
                'checkpoints': []
            }

            # 导出主状态
            if os.path.exists(self.state_file):
                with open(self.state_file, 'rb') as f:
                    state = pickle.load(f)
                    if state.get('session_id') == session_id:
                        session_data['state'] = state

            # 导出进度信息
            if os.path.exists(self.progress_file):
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    progress = json.load(f)
                    if progress.get('session_id') == session_id:
                        session_data['progress'] = progress

            # 导出检查点
            for file_name in os.listdir(self.data_dir):
                if file_name.startswith('checkpoint_') and file_name.endswith('.pkl'):
                    file_path = os.path.join(self.data_dir, file_name)
                    try:
                        with open(file_path, 'rb') as f:
                            checkpoint = pickle.load(f)
                            if checkpoint.get('session_id') == session_id:
                                session_data['checkpoints'].append(checkpoint)
                    except:
                        continue

            # 保存导出数据
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(session_data, f, ensure_ascii=False, indent=2, default=str)

            logger.info(f"会话数据导出成功: {export_path}")
            return True

        except Exception as e:
            logger.error(f"导出会话数据时发生异常: {e}")
            return False


# 全局状态管理器实例
_state_manager = None


def get_state_manager() -> StateManager:
    """获取全局状态管理器实例"""
    global _state_manager
    if _state_manager is None:
        _state_manager = StateManager()
    return _state_manager


# 测试函数
if __name__ == "__main__":
    # 测试状态管理功能
    state_manager = StateManager()

    # 测试保存和加载状态
    test_state = {
        'current_asset_index': 10,
        'processed_assets': ['ASSET001', 'ASSET002'],
        'statistics': {'total': 10, 'approved': 8, 'skipped': 2}
    }

    print("✅ 测试状态保存...")
    if state_manager.save_processing_state(test_state):
        print("状态保存成功")

    print("✅ 测试状态加载...")
    loaded_state = state_manager.load_processing_state()
    if loaded_state:
        print(f"状态加载成功: {loaded_state['state_data']}")

    # 测试检查点
    print("✅ 测试检查点...")
    if state_manager.create_checkpoint("test_checkpoint", test_state):
        print("检查点创建成功")

    checkpoint_data = state_manager.load_checkpoint("test_checkpoint")
    if checkpoint_data:
        print(f"检查点加载成功: {checkpoint_data['data']}")

    print("✅ 状态管理器测试完成")