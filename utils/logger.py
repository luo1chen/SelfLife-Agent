"""日志配置模块"""
import logging
import os
from pathlib import Path
from typing import Optional

from config import Settings


class Logger:
    """日志管理器"""
    
    _instance: Optional['Logger'] = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True
        
        # 确保日志目录存在
        Settings.ensure_dirs()
        
        # 创建主日志记录器
        self.logger = logging.getLogger('SelfLife-Agent')
        self.logger.setLevel(getattr(logging, Settings.LOG_LEVEL.upper()))
        
        # 避免重复添加处理器
        if self.logger.handlers:
            return
        
        # 创建格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(module)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # 文件处理器
        file_handler = logging.FileHandler(Settings.LOG_FILE, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
    
    def get_logger(self, name: str = None) -> logging.Logger:
        """获取日志记录器"""
        if name:
            return logging.getLogger(f'SelfLife-Agent.{name}')
        return self.logger


# 创建全局日志实例
logger = Logger().get_logger()


def get_logger(name: str) -> logging.Logger:
    """便捷函数：获取命名日志记录器"""
    return logging.getLogger(f'SelfLife-Agent.{name}')
