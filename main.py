"""
FastAPI主应用
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import logging
import uvicorn

from config import settings
from agent import get_agent
from database import init_db

# 配置日志
logging.basicConfig(
    level=logging.INFO if settings.debug else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# 请求模型
class QueryRequest(BaseModel):
    """查询请求模型"""
    question: str
    chat_history: Optional[List[dict]] = None


class QueryResponse(BaseModel):
    """查询响应模型"""
    success: bool
    answer: str
    question: str
    error: Optional[str] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info("正在启动AI Agent数据库查询系统...")
    
    # 初始化数据库
    try:
        init_db()
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败：{str(e)}")
    
    # 预热Agent
    try:
        agent = get_agent()
        logger.info("Agent初始化完成")
    except Exception as e:
        logger.error(f"Agent初始化失败：{str(e)}")
        logger.warning("请确保已配置OpenAI API Key")
    
    logger.info("系统启动完成！")
    
    yield
    
    # 关闭时
    logger.info("正在关闭AI Agent数据库查询系统...")


# 创建FastAPI应用
app = FastAPI(
    title="AI Agent数据库查询系统",
    description="基于AI的智能数据库查询系统，支持自然语言查询销售数据",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该配置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API端点
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "欢迎使用AI Agent数据库查询系统",
        "version": "1.0.0",
        "endpoints": {
            "query": "/api/query",
            "health": "/api/health",
            "docs": "/docs"
        }
    }


@app.get("/api/health")
async def health_check():
    """健康检查"""
    try:
        # 检查Agent是否正常
        agent = get_agent()
        return {
            "status": "healthy",
            "agent": "initialized",
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"健康检查失败：{str(e)}")
        raise HTTPException(status_code=503, detail=f"服务不可用：{str(e)}")


@app.post("/api/query", response_model=QueryResponse)
async def query_database(request: QueryRequest):
    """
    处理数据库查询请求
    
    Args:
        request: 包含用户问题和可选对话历史的请求
    
    Returns:
        查询结果
    """
    try:
        logger.info(f"收到查询请求：{request.question}")
        
        # 获取Agent实例
        agent = get_agent()
        
        # 处理查询
        result = await agent.aquery(
            question=request.question,
            chat_history=request.chat_history
        )
        
        return QueryResponse(**result)
        
    except Exception as e:
        logger.error(f"查询处理失败：{str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"查询处理失败：{str(e)}")


@app.get("/api/examples")
async def get_examples():
    """
    获取示例问题列表
    """
    return {
        "examples": [
            "本季度的销售业绩怎么样？",
            "最畅销的5个产品是什么？",
            "华东地区的销售情况如何？",
            "本月有多少新订单？",
            "哪个客户的购买金额最高？",
            "平板电脑的销量如何？",
            "本年度的总销售额是多少？",
            "订单的平均金额是多少？",
            "哪些产品的利润率最高？",
            "最近30天的销售趋势怎么样？"
        ]
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )
