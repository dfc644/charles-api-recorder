from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.test_execution_service import TestExecutionService
from app.schemas import (
    ExecutionHistoryResponse, ExecutionResultResponse, TestExecutionRequest, Response
)

router = APIRouter(
    prefix="/execution",
    tags=["execution"]
)

@router.post("/execute", response_model=ExecutionHistoryResponse)
def execute_test_cases(
    request: TestExecutionRequest,
    db: Session = Depends(get_db)
):
    """执行测试用例"""
    execution_history = TestExecutionService.execute_test_cases(
        db=db,
        test_case_ids=request.test_case_ids,
        execution_name=request.name,
        description=request.description
    )
    return execution_history

@router.get("/histories", response_model=List[ExecutionHistoryResponse])
def get_execution_histories(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """获取执行历史列表"""
    histories = TestExecutionService.get_execution_histories(db, skip=skip, limit=limit)
    return histories

@router.get("/histories/{execution_history_id}", response_model=ExecutionHistoryResponse)
def get_execution_history(
    execution_history_id: int,
    db: Session = Depends(get_db)
):
    """获取单个执行历史记录"""
    history = TestExecutionService.get_execution_history(db, execution_history_id)
    if not history:
        raise HTTPException(status_code=404, detail="执行历史记录不存在")
    return history

@router.get("/histories/{execution_history_id}/results", response_model=List[ExecutionResultResponse])
def get_execution_results(
    execution_history_id: int,
    db: Session = Depends(get_db)
):
    """获取执行结果列表"""
    results = TestExecutionService.get_execution_results(db, execution_history_id)
    return results