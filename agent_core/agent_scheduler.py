"""
AgentScheduler - 多Agent协同调度器
协调ObserverAgent、PersonalityAgent、ExecutorAgent三大Agent工作
"""

import threading
import time
from datetime import datetime
from typing import Any, Dict, Optional

from config import Settings
from memory_engine.vector_store import VectorStore
from memory_engine.user_database import UserDatabase
from utils.logger import get_logger

from .observer_agent import ObserverAgent
from .personality_agent import PersonalityAgent
from .executor_agent import ExecutorAgent


logger = get_logger(__name__)


class AgentScheduler:
    """多Agent协同调度器"""

    def __init__(self):
        Settings.ensure_dirs()

        self.vector_store = VectorStore()
        self.user_db = UserDatabase(db_path=Settings.DATABASE_PATH)

        self.observer = ObserverAgent(db_path=Settings.DATABASE_PATH)
        self.personality = PersonalityAgent(
            db_path=Settings.DATABASE_PATH,
            vector_store=self.vector_store
        )
        self.executor = ExecutorAgent(db_path=Settings.DATABASE_PATH)

        self._running = False
        self._threads = []
        self._user_profile = None

    def initialize(self) -> bool:
        """初始化调度器"""
        logger.info("初始化SelfLife-Agent调度器...")

        if not Settings.validate():
            logger.warning("配置验证未通过，部分功能可能受限")

        # 加载用户画像
        self._user_profile = self.personality.build_user_profile()
        logger.info("用户画像已构建")

        # 生成初始每日计划
        self.executor.generate_daily_plan(self._user_profile)
        logger.info("每日计划已生成")

        return True

    def run_observer_cycle(self) -> None:
        """运行Observer采集周期"""
        while self._running:
            try:
                results = self.observer.run_cycle()
                if results["behaviors"] > 0:
                    logger.info(f"采集到 {results['behaviors']} 条行为数据")
            except Exception as e:
                logger.error(f"Observer采集周期错误: {e}", exc_info=True)
            time.sleep(Settings.OBSERVER_INTERVAL)

    def run_personality_cycle(self) -> None:
        """运行Personality画像更新周期"""
        while self._running:
            try:
                self._user_profile = self.personality.build_user_profile()
                logger.info("用户画像已更新")
            except Exception as e:
                logger.error(f"Personality更新周期错误: {e}", exc_info=True)
            time.sleep(Settings.PERSONALITY_UPDATE_INTERVAL)

    def run_executor_cycle(self) -> None:
        """运行Executor执行周期"""
        while self._running:
            try:
                results = self.executor.run_cycle(self._user_profile)
                if results.get("pending_tasks"):
                    logger.info(f"当前待处理任务: {len(results['pending_tasks'])}个")
            except Exception as e:
                logger.error(f"Executor执行周期错误: {e}", exc_info=True)
            time.sleep(Settings.EXECUTOR_CHECK_INTERVAL)

    def start(self, background: bool = True) -> None:
        """启动调度器"""
        if self._running:
            logger.info("调度器已在运行中")
            return

        self._running = True
        self.initialize()

        if background:
            self._threads = [
                threading.Thread(target=self.run_observer_cycle, daemon=True, name="Observer"),
                threading.Thread(target=self.run_personality_cycle, daemon=True, name="Personality"),
                threading.Thread(target=self.run_executor_cycle, daemon=True, name="Executor")
            ]
            for t in self._threads:
                t.start()
            logger.info("调度器已启动(后台模式)")
        else:
            logger.info("调度器已启动(前台模式)")
            try:
                while self._running:
                    self.run_observer_cycle()
                    self.run_personality_cycle()
                    self.run_executor_cycle()
                    time.sleep(1)
            except KeyboardInterrupt:
                self.stop()

    def stop(self) -> None:
        """停止调度器"""
        logger.info("正在停止调度器...")
        self._running = False
        for t in self._threads:
            if t.is_alive():
                t.join(timeout=2)
        logger.info("调度器已停止")

    def get_status(self) -> Dict[str, Any]:
        """获取调度器状态"""
        return {
            "running": self._running,
            "user_profile": self._user_profile,
            "observer_interval": Settings.OBSERVER_INTERVAL,
            "executor_interval": Settings.EXECUTOR_CHECK_INTERVAL,
            "personality_interval": Settings.PERSONALITY_UPDATE_INTERVAL
        }

    def get_user_profile(self) -> Dict[str, Any]:
        """获取用户画像"""
        if not self._user_profile:
            self._user_profile = self.personality.build_user_profile()
        return self._user_profile

    def get_weekly_report(self) -> str:
        """获取周报"""
        return self.executor.generate_weekly_report()

    def query_memory(self, query: str, limit: int = 5) -> list:
        """查询记忆"""
        return self.vector_store.search(query, limit=limit)

    def add_memory(self, text: str, metadata: Optional[Dict] = None) -> None:
        """添加记忆"""
        self.vector_store.add_text(
            text=text,
            metadata=metadata or {},
            collection_name="user_memories"
        )