from fastapi import APIRouter
from app.api.test_cases import router as test_cases_router
from app.api.execution import router as execution_router
from app.api.har import router as har_router

# 创建主API路由器
api_router = APIRouter()

# 注册各个模块的路由
api_router.include_router(test_cases_router)
api_router.include_router(execution_router)
api_router.include_router(har_router)