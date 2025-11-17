"""
文件处理工具模块
提供文件操作、备份、清理等功能

使用方法：
from src.utils.file_handler import FileHandler

handler = FileHandler()
handler.backup_file("config.py")
"""

import os
import shutil
import gzip
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class FileHandler:
    """文件处理器"""

    def __init__(self):
        """初始化文件处理器"""
        self.backup_dir = "data/backups"
        self.temp_dir = "temp"
        self._ensure_directories()

    def _ensure_directories(self):
        """确保必要的目录存在"""
        for directory in [self.backup_dir, self.temp_dir]:
            Path(directory).mkdir(parents=True, exist_ok=True)

    def backup_file(self, file_path: str, backup_name: Optional[str] = None) -> bool:
        """
        备份文件

        Args:
            file_path: 要备份的文件路径
            backup_name: 备份文件名（可选）

        Returns:
            bool: 备份是否成功
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"要备份的文件不存在: {file_path}")
                return False

            # 生成备份文件名
            if not backup_name:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                original_name = os.path.basename(file_path)
                backup_name = f"{original_name}_{timestamp}"

            backup_path = os.path.join(self.backup_dir, backup_name)

            # 复制文件
            shutil.copy2(file_path, backup_path)
            logger.info(f"文件备份成功: {file_path} -> {backup_path}")
            return True

        except Exception as e:
            logger.error(f"备份文件时发生异常: {e}")
            return False

    def backup_file_compressed(self, file_path: str, backup_name: Optional[str] = None) -> bool:
        """
        压缩备份文件

        Args:
            file_path: 要备份的文件路径
            backup_name: 备份文件名（可选���

        Returns:
            bool: 备份是否成功
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"要备份的文件不存在: {file_path}")
                return False

            # 生成备份文件名
            if not backup_name:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                original_name = os.path.basename(file_path)
                backup_name = f"{original_name}_{timestamp}.gz"

            backup_path = os.path.join(self.backup_dir, backup_name)

            # 压缩备份
            with open(file_path, 'rb') as f_in:
                with gzip.open(backup_path, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

            logger.info(f"文件压缩备份成功: {file_path} -> {backup_path}")
            return True

        except Exception as e:
            logger.error(f"压缩备份文件时发生异常: {e}")
            return False

    def restore_file(self, backup_path: str, target_path: str) -> bool:
        """
        恢复文件

        Args:
            backup_path: 备份文件路径
            target_path: 目标文件路径

        Returns:
            bool: 恢复是否成功
        """
        try:
            if not os.path.exists(backup_path):
                logger.error(f"备份文件不存在: {backup_path}")
                return False

            # 如果目标文件已存在，先备份
            if os.path.exists(target_path):
                self.backup_file(target_path, f"restore_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")

            # 复制备份文件到目标位置
            shutil.copy2(backup_path, target_path)
            logger.info(f"文件恢复成功: {backup_path} -> {target_path}")
            return True

        except Exception as e:
            logger.error(f"恢复文件时发生异常: {e}")
            return False

    def list_backups(self) -> List[Dict[str, Any]]:
        """
        列出所有备份文件

        Returns:
            备份文件信息列表
        """
        try:
            backups = []

            if not os.path.exists(self.backup_dir):
                return backups

            for file_name in os.listdir(self.backup_dir):
                file_path = os.path.join(self.backup_dir, file_name)
                if os.path.isfile(file_path):
                    stat = os.stat(file_path)
                    backups.append({
                        'name': file_name,
                        'path': file_path,
                        'size': stat.st_size,
                        'modified_time': datetime.fromtimestamp(stat.st_mtime),
                        'is_compressed': file_name.endswith('.gz')
                    })

            # 按修改时间排序
            backups.sort(key=lambda x: x['modified_time'], reverse=True)
            return backups

        except Exception as e:
            logger.error(f"列出备份文件时发生异常: {e}")
            return []

    def cleanup_old_files(self, directory: str, days: int = 7, pattern: str = "*") -> int:
        """
        清理旧文件

        Args:
            directory: 目录路径
            days: 保留天数
            pattern: 文件匹配模式

        Returns:
            删除的文件数量
        """
        try:
            if not os.path.exists(directory):
                logger.warning(f"目录不存在: {directory}")
                return 0

            cutoff_time = datetime.now().timestamp() - (days * 24 * 3600)
            deleted_count = 0

            for file_name in Path(directory).glob(pattern):
                try:
                    if file_name.is_file() and file_name.stat().st_mtime < cutoff_time:
                        file_name.unlink()
                        deleted_count += 1
                        logger.debug(f"删除旧文件: {file_name}")
                except Exception as e:
                    logger.warning(f"删除文件失败 {file_name}: {e}")

            logger.info(f"清理完成，删除了{deleted_count}个旧文件")
            return deleted_count

        except Exception as e:
            logger.error(f"清理旧文件时发生异常: {e}")
            return 0

    def cleanup_temp_files(self, max_age_hours: int = 24) -> int:
        """
        清理临时文件

        Args:
            max_age_hours: 最大保留时间（小时）

        Returns:
            删除的文件数量
        """
        try:
            if not os.path.exists(self.temp_dir):
                return 0

            cutoff_time = datetime.now().timestamp() - (max_age_hours * 3600)
            deleted_count = 0

            for file_name in os.listdir(self.temp_dir):
                file_path = os.path.join(self.temp_dir, file_name)
                try:
                    if os.path.isfile(file_path):
                        if os.path.getmtime(file_path) < cutoff_time:
                            os.remove(file_path)
                            deleted_count += 1
                            logger.debug(f"删除临时文件: {file_name}")
                except Exception as e:
                    logger.warning(f"删除临时文件失败 {file_path}: {e}")

            logger.info(f"临时文件清理完成，删除了{deleted_count}个文件")
            return deleted_count

        except Exception as e:
            logger.error(f"清理临时文件时发生异常: {e}")
            return 0

    def save_json(self, data: Dict[str, Any], file_path: str, indent: int = 2) -> bool:
        """
        保存JSON数据

        Args:
            data: 要保存的数据
            file_path: 文件路径
            indent: 缩进空格数

        Returns:
            bool: 保存是否成功
        """
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(file_path), exist_ok=True)

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=indent, default=str)

            logger.info(f"JSON数据保存成功: {file_path}")
            return True

        except Exception as e:
            logger.error(f"保存JSON数据时发生异常: {e}")
            return False

    def load_json(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        加载JSON数据

        Args:
            file_path: 文件路径

        Returns:
            加载的数据或None
        """
        try:
            if not os.path.exists(file_path):
                logger.warning(f"JSON文件不存在: {file_path}")
                return None

            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            logger.info(f"JSON数据加载成功: {file_path}")
            return data

        except json.JSONDecodeError as e:
            logger.error(f"JSON格式错误: {e}")
            return None
        except Exception as e:
            logger.error(f"加载JSON数据时发生异常: {e}")
            return None

    def get_directory_size(self, directory: str) -> int:
        """
        获取目录大小

        Args:
            directory: 目录路径

        Returns:
            目录大小（字节）
        """
        try:
            if not os.path.exists(directory):
                return 0

            total_size = 0
            for root, dirs, files in os.walk(directory):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        total_size += os.path.getsize(file_path)
                    except OSError:
                        continue

            return total_size

        except Exception as e:
            logger.error(f"计算目录大小时发生异常: {e}")
            return 0

    def get_file_info(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        获取文件信息

        Args:
            file_path: 文件路径

        Returns:
            文件信息字典
        """
        try:
            if not os.path.exists(file_path):
                return None

            stat = os.stat(file_path)
            return {
                'path': file_path,
                'name': os.path.basename(file_path),
                'size': stat.st_size,
                'modified_time': datetime.fromtimestamp(stat.st_mtime),
                'created_time': datetime.fromtimestamp(stat.st_ctime),
                'is_file': os.path.isfile(file_path),
                'is_dir': os.path.isdir(file_path),
                'extension': os.path.splitext(file_path)[1].lower()
            }

        except Exception as e:
            logger.error(f"获取文件信息时发生异常: {e}")
            return None

    def create_directory(self, directory: str) -> bool:
        """
        创建目录

        Args:
            directory: 目录路径

        Returns:
            bool: 创建是否成功
        """
        try:
            Path(directory).mkdir(parents=True, exist_ok=True)
            logger.info(f"目录创建成功: {directory}")
            return True

        except Exception as e:
            logger.error(f"创建目录时发生异常: {e}")
            return False

    def safe_remove(self, path: str) -> bool:
        """
        安全删除文件或目录

        Args:
            path: 文件或目录路径

        Returns:
            bool: 删除是否成功
        """
        try:
            if not os.path.exists(path):
                logger.warning(f"路径不存在: {path}")
                return True

            if os.path.isfile(path):
                os.remove(path)
            elif os.path.isdir(path):
                shutil.rmtree(path)

            logger.info(f"删除成功: {path}")
            return True

        except Exception as e:
            logger.error(f"删除时发生异常: {e}")
            return False


# 全局文件处理器实例
_file_handler = None


def get_file_handler() -> FileHandler:
    """获取全局文件处理器实例"""
    global _file_handler
    if _file_handler is None:
        _file_handler = FileHandler()
    return _file_handler


# 测试函数
if __name__ == "__main__":
    handler = FileHandler()

    # 创建测试文件
    test_file = "temp/test_file.txt"
    with open(test_file, 'w') as f:
        f.write("这是一个测试文件")

    print("✅ 测试文件备份:")
    if handler.backup_file(test_file):
        print("   备份成功")

    print("\n✅ 测试JSON保存和加载:")
    test_data = {"test": "data", "number": 123}
    json_file = "temp/test_data.json"

    if handler.save_json(test_data, json_file):
        print("   JSON保存成功")
        loaded_data = handler.load_json(json_file)
        if loaded_data:
            print(f"   JSON加载成功: {loaded_data}")

    print("\n✅ 测试清理临时文件:")
    deleted_count = handler.cleanup_temp_files(0)  # 立即清理所有临时文件
    print(f"   清理了{deleted_count}个文件")

    # 清理测试文件
    handler.safe_remove(test_file)

    print("\n✅ 文件处理器测试完成")