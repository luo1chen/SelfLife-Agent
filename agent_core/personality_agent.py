"""
PersonalityAgent - 人格画像建模Agent
基于采集数据持续微调用户画像：薄弱学科、拖延时段、代码编写风格、学习偏好
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import Settings
from memory_engine.vector_store import VectorStore


class PersonalityAgent:
    """人格画像建模Agent"""

    def __init__(
        self,
        db_path: Optional[Path] = None,
        vector_store: Optional[VectorStore] = None
    ):
        self.db_path = db_path or Settings.DATABASE_PATH
        self.vector_store = vector_store or VectorStore()
        self._profile_cache = None

    def analyze_learning_patterns(self) -> Dict[str, Any]:
        """分析学习模式"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # 分析学习时间段
        cursor.execute("""
            SELECT strftime('%H', timestamp) as hour,
                   COUNT(*) as count
            FROM behavior_logs
            WHERE behavior_type = 'learning'
            GROUP BY hour
            ORDER BY count DESC
        """)
        peak_hours = [row[0] for row in cursor.fetchall()[:3]]

        # 分析任务完成率
        cursor.execute("""
            SELECT
                COUNT(CASE WHEN status = 'completed' THEN 1 END) * 100.0 / COUNT(*) as completion_rate
            FROM task_records
        """)
        result = cursor.fetchone()
        completion_rate = result[0] if result and result[0] else 0

        # 分析拖延行为
        cursor.execute("""
            SELECT COUNT(*) as delay_count
            FROM task_records
            WHERE status IN ('delayed', 'failed')
        """)
        delay_count = cursor.fetchone()[0]

        conn.close()

        return {
            "peak_hours": peak_hours,
            "completion_rate": round(completion_rate, 2),
            "delay_count": delay_count,
            "has_learning_data": len(peak_hours) > 0
        }

    def analyze_code_style(self) -> Dict[str, Any]:
        """分析代码编写风格"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # 统计各语言错题数量
        cursor.execute("""
            SELECT language, COUNT(*) as count
            FROM code_mistakes
            GROUP BY language
            ORDER BY count DESC
        """)
        language_stats = {row[0]: row[1] for row in cursor.fetchall()}

        # 分析常见错误类型
        cursor.execute("""
            SELECT mistake_type, COUNT(*) as count
            FROM code_mistakes
            GROUP BY mistake_type
            ORDER BY count DESC
            LIMIT 5
        """)
        common_mistakes = [row[0] for row in cursor.fetchall()]

        conn.close()

        return {
            "languages": language_stats,
            "common_mistakes": common_mistakes,
            "weakest_language": max(language_stats, key=language_stats.get) if language_stats else None
        }

    def build_user_profile(self) -> Dict[str, Any]:
        """构建用户画像"""
        learning = self.analyze_learning_patterns()
        code_style = self.analyze_code_style()

        profile = {
            "updated_at": datetime.now().isoformat(),
            "learning_patterns": learning,
            "code_style": code_style,
            "preferences": self._infer_preferences(learning, code_style),
            "weaknesses": self._identify_weaknesses(learning, code_style),
            "strengths": self._identify_strengths(learning, code_style)
        }

        self._profile_cache = profile
        return profile

    def _infer_preferences(self, learning: Dict, code_style: Dict) -> List[str]:
        """推断用户偏好"""
        preferences = []

        if learning.get("completion_rate", 0) > 80:
            preferences.append("高效执行型")

        if code_style.get("languages"):
            top_lang = max(code_style["languages"], key=code_style["languages"].get)
            preferences.append(f"偏好{top_lang}编程")

        return preferences

    def _identify_weaknesses(self, learning: Dict, code_style: Dict) -> List[str]:
        """识别薄弱点"""
        weaknesses = []

        if learning.get("delay_count", 0) > 5:
            weaknesses.append("存在拖延习惯")

        if code_style.get("weakest_language"):
            weaknesses.append(f"{code_style['weakest_language']}能力待提升")

        return weaknesses

    def _identify_strengths(self, learning: Dict, code_style: Dict) -> List[str]:
        """识别强项"""
        strengths = []

        if learning.get("completion_rate", 0) > 85:
            strengths.append("任务完成率高")

        return strengths

    def save_profile_to_vector(self, profile: Dict[str, Any]) -> None:
        """保存画像到向量库"""
        profile_text = json.dumps(profile, ensure_ascii=False)

        self.vector_store.add_text(
            text=profile_text,
            metadata={
                "type": "user_profile",
                "timestamp": profile.get("updated_at")
            },
            collection_name="user_personality"
        )

    def get_profile_summary(self) -> str:
        """获取画像摘要"""
        if not self._profile_cache:
            self._profile_cache = self.build_user_profile()

        profile = self._profile_cache
        summary_parts = ["【用户画像摘要】"]

        if profile.get("preferences"):
            summary_parts.append(f"偏好: {', '.join(profile['preferences'])}")

        if profile.get("weaknesses"):
            summary_parts.append(f"薄弱点: {', '.join(profile['weaknesses'])}")

        if profile.get("strengths"):
            summary_parts.append(f"强项: {', '.join(profile['strengths'])}")

        learning = profile.get("learning_patterns", {})
        if learning.get("peak_hours"):
            summary_parts.append(f"高效学习时段: {', '.join(learning['peak_hours'])}点")

        return "\n".join(summary_parts)

    def run_cycle(self) -> Dict[str, Any]:
        """执行一轮画像更新"""
        profile = self.build_user_profile()
        self.save_profile_to_vector(profile)
        return profile
