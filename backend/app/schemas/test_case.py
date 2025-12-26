import json
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime

# 测试用例模式
class TestCaseBase(BaseModel):
    """测试用例基础模式"""
    name: str
    method: str
    url: str
    headers: Optional[Dict[str, str]] = None
    body: Optional[Any] = None
    expected_status_code: int = 200
    tags: Optional[List[str]] = None
    group: Optional[str] = None

    @validator("headers", pre=True)
    def _parse_headers(cls, v):
        if v is None or isinstance(v, dict):
            return v
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                return parsed if isinstance(parsed, dict) else None
            except Exception:
                return None
        return v

    @validator("body", pre=True)
    def _parse_body(cls, v):
        if v is None:
            return None
        if isinstance(v, (dict, list)):
            return v
        if isinstance(v, str):
            try:
                return json.loads(v)
            except Exception:
                return v
        return v

    @validator("tags", pre=True)
    def _parse_tags(cls, v):
        if v is None:
            return None
        if isinstance(v, list):
            return [str(x).strip() for x in v if str(x).strip()]
        if isinstance(v, str):
            parts = [p.strip() for p in v.split(",")]
            parts = [p for p in parts if p]
            return parts or None
        return [str(v).strip()] if str(v).strip() else None

class TestCaseCreate(TestCaseBase):
    """创建测试用例模式"""
    pass

class TestCaseUpdate(BaseModel):
    """更新测试用例模式"""
    name: Optional[str] = None
    method: Optional[str] = None
    url: Optional[str] = None
    headers: Optional[Dict[str, str]] = None
    body: Optional[Any] = None
    expected_status_code: Optional[int] = None
    tags: Optional[List[str]] = None
    group: Optional[str] = None

class TestCaseInDB(TestCaseBase):
    """数据库中测试用例模式"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

class TestCaseResponse(TestCaseInDB):
    """测试用例响应模式"""
    pass

# 执行历史模式
class ExecutionHistoryBase(BaseModel):
    """执行历史基础模式"""
    name: Optional[str] = None
    description: Optional[str] = None

class ExecutionHistoryCreate(ExecutionHistoryBase):
    """创建执行历史模式"""
    pass

class ExecutionHistoryUpdate(BaseModel):
    """更新执行历史模式"""
    status: Optional[str] = None
    total_cases: Optional[int] = None
    passed_cases: Optional[int] = None
    failed_cases: Optional[int] = None
    skipped_cases: Optional[int] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    execution_time: Optional[int] = None

class ExecutionHistoryInDB(ExecutionHistoryBase):
    """数据库中执行历史模式"""
    id: int
    status: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    skipped_cases: int
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    execution_time: Optional[int] = None
    created_at: datetime
    
    class Config:
        orm_mode = True

class ExecutionHistoryResponse(ExecutionHistoryInDB):
    """执行历史响应模式"""
    pass

# 执行结果模式
class ExecutionResultBase(BaseModel):
    """执行结果基础模式"""
    status: str
    actual_status_code: Optional[int] = None
    expected_status_code: Optional[int] = None
    execution_time: Optional[int] = None
    error_message: Optional[str] = None
    response_body: Optional[Any] = None

    @validator("response_body", pre=True)
    def _parse_response_body(cls, v):
        if v is None:
            return None
        if isinstance(v, (dict, list)):
            return v
        if isinstance(v, str):
            try:
                return json.loads(v)
            except Exception:
                return v
        return v

class ExecutionResultCreate(ExecutionResultBase):
    """创建执行结果模式"""
    test_case_id: int

class ExecutionResultInDB(ExecutionResultBase):
    """数据库中执行结果模式"""
    id: int
    execution_history_id: int
    test_case_id: int
    created_at: datetime
    
    class Config:
        orm_mode = True

class ExecutionResultResponse(ExecutionResultInDB):
    """执行结果响应模式"""
    test_case: Optional[TestCaseResponse] = None

# HAR文件处理请求
class HarProcessRequest(BaseModel):
    """HAR文件处理请求模式"""
    config: Optional[Dict] = None

# 测试执行请求
class TestExecutionRequest(BaseModel):
    """测试执行请求模式"""
    test_case_ids: List[int] = Field(..., description="要执行的测试用例ID列表")
    name: Optional[str] = None
    description: Optional[str] = None

# 响应包装器
class Response(BaseModel):
    """通用响应模式"""
    success: bool
    message: str
    data: Optional[Dict] = None
    errors: Optional[List[str]] = None