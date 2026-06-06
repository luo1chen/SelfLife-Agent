"""API接口模块 - FastAPI RESTful服务"""

from typing import Dict, List, Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

from agent_core.agent_scheduler import AgentScheduler
from utils.logger import get_logger

logger = get_logger(__name__)

# 初始化FastAPI应用
app = FastAPI(
    title="SelfLife-Agent API",
    description="个性化数字生命自治多智能体 RESTful API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 全局调度器实例
scheduler = AgentScheduler()


# Pydantic模型
class UserProfileResponse(BaseModel):
    """用户画像响应模型"""
    success: bool
    data: Dict
    message: str = ""


class TaskResponse(BaseModel):
    """任务响应模型"""
    success: bool
    tasks: List[Dict]
    count: int


class ReportResponse(BaseModel):
    """报告响应模型"""
    success: bool
    content: str
    generated_at: str


class MemoryQueryResponse(BaseModel):
    """记忆查询响应模型"""
    success: bool
    results: List[Dict]
    count: int


class MemoryAddRequest(BaseModel):
    """添加记忆请求模型"""
    text: str
    metadata: Optional[Dict] = None


class StatusResponse(BaseModel):
    """状态响应模型"""
    success: bool
    running: bool
    message: str


# API路由
@app.get("/", tags=["根路由"])
async def root():
    """根路由 - 健康检查"""
    return {"message": "SelfLife-Agent API 运行正常", "version": "1.0.0"}


@app.get("/api/v1/status", tags=["状态管理"], response_model=StatusResponse)
async def get_status():
    """获取调度器状态"""
    status_data = scheduler.get_status()
    return StatusResponse(
        success=True,
        running=status_data["running"],
        message="调度器状态获取成功"
    )


@app.post("/api/v1/scheduler/start", tags=["调度器管理"], response_model=StatusResponse)
async def start_scheduler(background: bool = True):
    """启动调度器"""
    try:
        scheduler.start(background=background)
        return StatusResponse(
            success=True,
            running=True,
            message="调度器启动成功"
        )
    except Exception as e:
        logger.error(f"调度器启动失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"调度器启动失败: {str(e)}"
        )


@app.post("/api/v1/scheduler/stop", tags=["调度器管理"], response_model=StatusResponse)
async def stop_scheduler():
    """停止调度器"""
    try:
        scheduler.stop()
        return StatusResponse(
            success=True,
            running=False,
            message="调度器停止成功"
        )
    except Exception as e:
        logger.error(f"调度器停止失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"调度器停止失败: {str(e)}"
        )


@app.get("/api/v1/user/profile", tags=["用户画像"], response_model=UserProfileResponse)
async def get_user_profile():
    """获取用户画像"""
    try:
        profile = scheduler.get_user_profile()
        return UserProfileResponse(
            success=True,
            data=profile,
            message="用户画像获取成功"
        )
    except Exception as e:
        logger.error(f"获取用户画像失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户画像失败: {str(e)}"
        )


@app.get("/api/v1/tasks", tags=["任务管理"], response_model=TaskResponse)
async def get_tasks():
    """获取待处理任务列表"""
    try:
        status_data = scheduler.get_status()
        tasks = status_data.get("user_profile", {}).get("pending_tasks", [])
        return TaskResponse(
            success=True,
            tasks=tasks,
            count=len(tasks)
        )
    except Exception as e:
        logger.error(f"获取任务列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取任务列表失败: {str(e)}"
        )


@app.get("/api/v1/report/weekly", tags=["报告管理"], response_model=ReportResponse)
async def get_weekly_report():
    """获取周报"""
    from datetime import datetime
    try:
        report = scheduler.get_weekly_report()
        return ReportResponse(
            success=True,
            content=report,
            generated_at=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"生成周报失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成周报失败: {str(e)}"
        )


@app.get("/api/v1/memory", tags=["记忆管理"], response_model=MemoryQueryResponse)
async def query_memory(query: str, limit: int = 5):
    """查询记忆"""
    try:
        results = scheduler.query_memory(query, limit=limit)
        return MemoryQueryResponse(
            success=True,
            results=results,
            count=len(results)
        )
    except Exception as e:
        logger.error(f"查询记忆失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"查询记忆失败: {str(e)}"
        )


@app.post("/api/v1/memory", tags=["记忆管理"], response_model=MemoryQueryResponse)
async def add_memory(request: MemoryAddRequest):
    """添加记忆"""
    try:
        scheduler.add_memory(request.text, request.metadata)
        return MemoryQueryResponse(
            success=True,
            results=[],
            count=0
        )
    except Exception as e:
        logger.error(f"添加记忆失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"添加记忆失败: {str(e)}"
        )


# 启动命令
if __name__ == "__main__":
    import uvicorn
    logger.info("启动SelfLife-Agent API服务...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
