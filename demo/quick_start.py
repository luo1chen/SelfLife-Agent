"""
快速运行示例
演示SelfLife-Agent的基本用法
"""

from datetime import datetime

from config import Settings
from agent_core.observer_agent import ObserverAgent
from agent_core.personality_agent import PersonalityAgent
from agent_core.executor_agent import ExecutorAgent
from memory_engine.vector_store import VectorStore
from memory_engine.user_database import UserDatabase


def demo_basic_usage():
    """基础使用演示"""
    print("=" * 50)
    print("SelfLife-Agent 基础使用演示")
    print("=" * 50)

    # 初始化数据库
    Settings.ensure_dirs()
    db = UserDatabase(Settings.DATABASE_PATH)

    # 添加测试任务
    task_id = db.add_task("完成Python作业", "coding", "第三章练习题")
    print(f"添加任务成功，ID: {task_id}")

    # 记录学习时长
    db.add_learning_record(
        date=datetime.now().strftime("%Y-%m-%d"),
        subject="数学",
        duration=120,
        content="高等数学第三章"
    )
    print("学习记录已添加")

    # 获取任务列表
    tasks = db.get_tasks()
    print(f"当前任务数: {len(tasks)}")

    # 获取数据库统计
    stats = db.get_database_stats()
    print(f"数据库统计: {stats}")


def demo_observer_agent():
    """Observer Agent演示"""
    print("\n" + "=" * 50)
    print("Observer Agent 演示")
    print("=" * 50)

    observer = ObserverAgent()

    # 记录行为
    observer.log_behavior(
        behavior_type="learning",
        content="完成了高数第三章学习",
        metadata={"subject": "math", "duration": 90}
    )
    print("行为日志已记录")

    # 记录任务
    observer.record_task(
        task_name="刷题练习",
        task_type="coding",
        status="pending",
        duration=60
    )
    print("任务已记录")

    # 记录代码错题
    observer.record_code_mistake(
        language="Python",
        problem_title="二分查找",
        mistake_type="边界条件",
        error_message="IndexError: list index out of range",
        solution="使用 while left <= right"
    )
    print("错题已记录")

    # 获取统计数据
    stats = observer.get_task_statistics()
    print(f"任务统计: {stats}")


def demo_personality_agent():
    """Personality Agent演示"""
    print("\n" + "=" * 50)
    print("Personality Agent 演示")
    print("=" * 50)

    vector_store = VectorStore()
    personality = PersonalityAgent(
        db_path=Settings.DATABASE_PATH,
        vector_store=vector_store
    )

    # 构建用户画像
    profile = personality.build_user_profile()
    print("用户画像已构建:")
    print(f"  - 学习模式: {profile.get('learning_patterns')}")
    print(f"  - 代码风格: {profile.get('code_style')}")
    print(f"  - 偏好: {profile.get('preferences')}")
    print(f"  - 薄弱点: {profile.get('weaknesses')}")

    # 获取画像摘要
    summary = personality.get_profile_summary()
    print("\n画像摘要:")
    print(summary)


def demo_executor_agent():
    """Executor Agent演示"""
    print("\n" + "=" * 50)
    print("Executor Agent 演示")
    print("=" * 50)

    executor = ExecutorAgent()

    # 模拟用户画像
    user_profile = {
        "learning_patterns": {
            "peak_hours": ["9", "14", "19"],
            "completion_rate": 85.0,
            "delay_count": 2
        },
        "code_style": {
            "weakest_language": "Python",
            "languages": {"Python": 15, "Java": 8}
        },
        "weaknesses": ["Python能力待提升"],
        "preferences": ["偏好Python编程"]
    }

    # 生成每日计划
    plan = executor.generate_daily_plan(user_profile)
    print("每日计划已生成:")
    for item in plan:
        print(f"  [{item['time']}] {item['type']}: {item['content']}")

    # 生成复盘任务
    review_tasks = executor.generate_review_tasks()
    print(f"\n复盘任务数: {len(review_tasks)}")

    # 生成周报
    report = executor.generate_weekly_report()
    print("\n周报:")
    print(report)


def demo_vector_store():
    """向量存储演示"""
    print("\n" + "=" * 50)
    print("Vector Store 演示")
    print("=" * 50)

    vector_store = VectorStore()

    # 添加文本
    doc_id = vector_store.add_text(
        text="我喜欢在早上9点和下午2点学习编程",
        metadata={"type": "learning_preference"},
        collection_name="preferences"
    )
    print(f"文档已添加，ID: {doc_id}")

    # 添加更多文本
    vector_store.add_text(
        text="我的编程语言偏好是Python，Java也在学习",
        metadata={"type": "language_preference"},
        collection_name="preferences"
    )

    # 搜索
    results = vector_store.search("学习时间安排", limit=2)
    print(f"\n搜索结果 ({len(results)}条):")
    for r in results:
        print(f"  - {r['text'][:50]}... (距离: {r['distance']:.2f})")

    # 获取统计
    stats = vector_store.get_collection_stats("preferences")
    print(f"\n集合统计: {stats}")


def main():
    """主函数"""
    print("\n")
    print("*" * 60)
    print("*" + " " * 15 + "SelfLife-Agent 演示程序" + " " * 15 + "*")
    print("*" * 60)
    print("\n")

    try:
        demo_basic_usage()
        demo_observer_agent()
        demo_personality_agent()
        demo_executor_agent()
        demo_vector_store()

        print("\n" + "=" * 50)
        print("所有演示完成!")
        print("=" * 50)

    except Exception as e:
        print(f"\n演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
