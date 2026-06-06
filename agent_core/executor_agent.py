"""
ExecutorAgent - 自治执行任务Agent
依托画像自主生成每日计划、错题复盘、刷题清单、代码练习任务
"""

import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import Settings


class ExecutorAgent:
    """自治执行任务Agent"""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Settings.DATABASE_PATH
        self._daily_plan = None
        self._llm_client = None

    def set_llm_client(self, client: Any) -> None:
        """设置LLM客户端"""
        self._llm_client = client

    def generate_daily_plan(self, user_profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成每日计划"""
        learning = user_profile.get("learning_patterns", {})
        peak_hours = learning.get("peak_hours", ["9", "14", "19"])

        plan = [
            {
                "time": f"{hour}:00",
                "type": "learning",
                "content": "根据你的高效学习时段安排的学习任务",
                "status": "pending"
            }
            for hour in peak_hours[:3]
        ]

        # 根据薄弱点添加针对性任务
        weaknesses = user_profile.get("weaknesses", [])
        if "存在拖延习惯" in weaknesses:
            plan.insert(0, {
                "time": "08:00",
                "type": "review",
                "content": "回顾昨日未完成任务",
                "status": "pending"
            })

        # 根据代码风格添加练习任务
        code_style = user_profile.get("code_style", {})
        if code_style.get("weakest_language"):
            plan.append({
                "time": "20:00",
                "type": "coding",
                "content": f"{code_style['weakest_language']}专项练习",
                "status": "pending"
            })

        self._daily_plan = plan
        return plan

    def generate_review_tasks(self) -> List[Dict[str, Any]]:
        """生成错题复盘任务"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # 获取最近30天的错题
        thirty_days_ago = (datetime.now() - timedelta(days=30)).isoformat()
        cursor.execute("""
            SELECT * FROM code_mistakes
            WHERE timestamp >= ?
            ORDER BY timestamp DESC
        """, (thirty_days_ago,))

        mistakes = [dict(row) for row in cursor.fetchall()]
        conn.close()

        tasks = []
        for mistake in mistakes[:10]:
            tasks.append({
                "type": "review",
                "priority": "high" if mistake.get("understanding") is None else "medium",
                "content": f"复盘: {mistake.get('problem_title', '未知题目')}",
                "details": {
                    "language": mistake.get("language"),
                    "error": mistake.get("error_message"),
                    "solution": mistake.get("solution")
                }
            })

        return tasks

    def generate_weekly_report(self) -> str:
        """生成周报"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        week_ago = (datetime.now() - timedelta(days=7)).isoformat()

        # 统计本周任务
        cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM task_records
            WHERE created_at >= ?
            GROUP BY status
        """, (week_ago,))
        task_stats = {row[0]: row[1] for row in cursor.fetchall()}

        # 统计本周错题
        cursor.execute("""
            SELECT COUNT(*) FROM code_mistakes
            WHERE timestamp >= ?
        """, (week_ago,))
        mistake_count = cursor.fetchone()[0]

        conn.close()

        completed = task_stats.get("completed", 0)
        total = sum(task_stats.values())
        completion_rate = (completed / total * 100) if total > 0 else 0

        report = f"""【本周学习报告】
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}

任务完成情况
- 总任务数: {total}
- 已完成: {completed}
- 完成率: {completion_rate:.1f}%

错题情况
- 本周错题: {mistake_count}道

改进建议
"""

        if completion_rate < 70:
            report += "- 建议提高每日任务完成率\n"
        if mistake_count > 10:
            report += "- 建议加强代码练习，减少错题\n"

        return report

    def update_task_status(self, task_id: int, status: str) -> bool:
        """更新任务状态"""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        now = datetime.now().isoformat()
        if status == "completed":
            cursor.execute(
                "UPDATE task_records SET status = ?, completion_time = ? WHERE id = ?",
                (status, now, task_id)
            )
        else:
            cursor.execute(
                "UPDATE task_records SET status = ? WHERE id = ?",
                (status, task_id)
            )

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success

    def get_pending_tasks(self, limit: int = 20) -> List[Dict[str, Any]]:
        """获取待处理任务"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM task_records
            WHERE status IN ('pending', 'delayed')
            ORDER BY created_at ASC
            LIMIT ?
        """, (limit,))

        tasks = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return tasks

    def run_cycle(self, user_profile: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """执行一轮任务执行"""
        if not self._daily_plan and user_profile:
            self.generate_daily_plan(user_profile)

        pending_tasks = self.get_pending_tasks()

        return {
            "daily_plan": self._daily_plan or [],
            "pending_tasks": pending_tasks,
            "review_tasks": self.generate_review_tasks(),
            "weekly_report": self.generate_weekly_report()
        }
