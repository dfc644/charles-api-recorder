from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.test_case_service import TestCaseService
from app.schemas import (
    TestCaseCreate, TestCaseUpdate, TestCaseResponse, Response
)

router = APIRouter(
    prefix="/test-cases",
    tags=["test-cases"]
)

@router.get("/", response_model=List[TestCaseResponse])
def get_test_cases(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    tags: Optional[str] = Query(None, description="逗号分隔的标签"),
    db: Session = Depends(get_db)
):
    """获取测试用例列表"""
    test_cases = TestCaseService.get_test_cases(db, skip=skip, limit=limit, tags=tags)
    return test_cases

@router.get("/{test_case_id}", response_model=TestCaseResponse)
def get_test_case(
    test_case_id: int,
    db: Session = Depends(get_db)
):
    """获取单个测试用例"""
    test_case = TestCaseService.get_test_case(db, test_case_id)
    if not test_case:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    return test_case

@router.post("/", response_model=TestCaseResponse)
def create_test_case(
    test_case: TestCaseCreate,
    db: Session = Depends(get_db)
):
    """创建测试用例"""
    return TestCaseService.create_test_case(db, test_case)

@router.put("/{test_case_id}", response_model=TestCaseResponse)
def update_test_case(
    test_case_id: int,
    test_case: TestCaseUpdate,
    db: Session = Depends(get_db)
):
    """更新测试用例"""
    updated_test_case = TestCaseService.update_test_case(db, test_case_id, test_case)
    if not updated_test_case:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    return updated_test_case

@router.delete("/{test_case_id}", response_model=Response)
def delete_test_case(
    test_case_id: int,
    db: Session = Depends(get_db)
):
    """删除测试用例"""
    success = TestCaseService.delete_test_case(db, test_case_id)
    if not success:
        raise HTTPException(status_code=404, detail="测试用例不存在")
    return {
        "success": True,
        "message": "测试用例删除成功",
        "data": None,
        "errors": None
    }