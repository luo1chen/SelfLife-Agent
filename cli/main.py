"""CLI命令行接口模块"""

import typer
from typing import Optional

from agent_core.agent_scheduler import AgentScheduler
from utils.logger import get_logger

logger = get_logger(__name__)

app = typer.Typer(
    name="selflife",
    help="SelfLife-Agent 命令行接口",
    add_completion=False
)

# 全局调度器实例
scheduler = AgentScheduler()


@app.command("start")
def start_scheduler(
    background: bool = typer.Option(True, "--foreground", "-f", help="前台运行模式")
):
    """启动调度器"""
    typer.echo("正在启动SelfLife-Agent调度器...")
    try:
        scheduler.start(background=not background)
        if background:
            typer.echo("调度器已启动(后台模式)")
            typer.echo("日志文件: logs/selflife_agent.log")
        else:
            typer.echo("调度器已启动(前台模式)")
            typer.echo("按 Ctrl+C 停止")
    except Exception as e:
        typer.echo(f"调度器启动失败: {e}", err=True)


@app.command("stop")
def stop_scheduler():
    """停止调度器"""
    typer.echo("正在停止SelfLife-Agent调度器...")
    try:
        scheduler.stop()
        typer.echo("调度器已停止")
    except Exception as e:
        typer.echo(f"调度器停止失败: {e}", err=True)


@app.command("status")
def get_status():
    """查看调度器状态"""
    status_data = scheduler.get_status()
    typer.echo("SelfLife-Agent 状态:")
    typer.echo(f"   运行状态: {'运行中' if status_data['running'] else '已停止'}")
    typer.echo(f"   Observer间隔: {status_data['observer_interval']}秒")
    typer.echo(f"   Executor间隔: {status_data['executor_interval']}秒")
    typer.echo(f"   Personality间隔: {status_data['personality_interval']}秒")


@app.command("profile")
def show_profile():
    """查看用户画像"""
    typer.echo("用户画像:")
    try:
        profile = scheduler.get_user_profile()
        if profile:
            for key, value in profile.items():
                typer.echo(f"   {key}: {value}")
        else:
            typer.echo("   暂无用户画像数据")
    except Exception as e:
        typer.echo(f"获取用户画像失败: {e}", err=True)


@app.command("report")
def generate_report(output: Optional[str] = typer.Option(None, "--output", "-o", help="输出文件路径")):
    """生成周报"""
    typer.echo("正在生成周报...")
    try:
        report = scheduler.get_weekly_report()
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                f.write(report)
            typer.echo(f"周报已保存到: {output}")
        else:
            typer.echo("\n" + "="*60)
            typer.echo(report)
            typer.echo("="*60)
    except Exception as e:
        typer.echo(f"生成周报失败: {e}", err=True)


@app.command("memory")
def query_memory(query: str, limit: int = typer.Option(5, "--limit", "-l", help="返回数量")):
    """查询记忆"""
    typer.echo(f"查询记忆: {query}")
    try:
        results = scheduler.query_memory(query, limit=limit)
        typer.echo(f"找到 {len(results)} 条结果:")
        for i, result in enumerate(results, 1):
            typer.echo(f"\n   [{i}]")
            if isinstance(result, dict):
                typer.echo(f"      内容: {result.get('text', result.get('content', ''))}")
                if 'metadata' in result:
                    typer.echo(f"      元数据: {result['metadata']}")
            else:
                typer.echo(f"      {result}")
    except Exception as e:
        typer.echo(f"查询记忆失败: {e}", err=True)


@app.command("add-memory")
def add_memory(text: str, metadata: Optional[str] = typer.Option(None, "--metadata", "-m", help="元数据(JSON格式)")):
    """添加记忆"""
    import json
    meta_dict = None
    if metadata:
        try:
            meta_dict = json.loads(metadata)
        except json.JSONDecodeError:
            typer.echo("元数据格式错误，已忽略", err=True)
    
    typer.echo("添加记忆...")
    try:
        scheduler.add_memory(text, meta_dict)
        typer.echo("记忆添加成功")
    except Exception as e:
        typer.echo(f"添加记忆失败: {e}", err=True)


@app.command("version")
def show_version():
    """显示版本信息"""
    from main import __version__
    typer.echo(f"SelfLife-Agent v{__version__}")
    typer.echo("个性化数字生命自治多智能体")


if __name__ == "__main__":
    app()