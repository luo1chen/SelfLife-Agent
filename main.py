"""
SelfLife-Agent - 个性化数字生命自治多智能体
基于多Agent协同架构实现用户个人数字分身智能体
"""

import sys
from pathlib import Path

# 添加项目路径到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from agent_core.agent_scheduler import AgentScheduler
from memory_engine.vector_store import VectorStore
from memory_engine.user_database import UserDatabase
from config import Settings

__version__ = "1.0.0"
__all__ = ["AgentScheduler", "VectorStore", "UserDatabase", "Settings"]


def main():
    """主入口函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="SelfLife-Agent - 个性化数字生命自治多智能体",
        allow_abbrev=False
    )
    parser.add_argument(
        "--mode", 
        choices=["api", "cli", "direct"], 
        default="direct",
        help="运行模式: api(启动API服务), cli(命令行模式), direct(直接运行)"
    )
    parser.add_argument(
        "--port", 
        type=int, 
        default=8000,
        help="API服务端口(仅mode=api时有效)"
    )
    
    # 只解析已知参数，保留剩余参数给CLI
    args, remaining_args = parser.parse_known_args()
    
    if args.mode == "api":
        # 启动API服务
        from api.main import app
        import uvicorn
        print(f"🚀 启动SelfLife-Agent API服务...")
        print(f"📡 服务地址: http://localhost:{args.port}")
        print(f"📖 API文档: http://localhost:{args.port}/docs")
        uvicorn.run(app, host="0.0.0.0", port=args.port)
    
    elif args.mode == "cli":
        # 启动CLI，传递剩余参数
        from cli.main import app
        import sys
        # 将剩余参数设置为sys.argv[1:]
        sys.argv = ["selflife"] + remaining_args
        app()
    
    else:
        # 直接运行调度器
        scheduler = AgentScheduler()
        print("🚀 启动SelfLife-Agent...")
        try:
            scheduler.start(background=False)
        except KeyboardInterrupt:
            scheduler.stop()
            print("\n👋 感谢使用SelfLife-Agent!")


if __name__ == "__main__":
    main()
