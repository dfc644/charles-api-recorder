import requests
import json
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models import TestCase, ExecutionHistory, ExecutionResult
from app.schemas import ExecutionHistoryCreate, ExecutionResultCreate
from datetime import datetime

class TestExecutionService:
    """测试执行服务"""

    _session: Optional[requests.Session] = None

    @staticmethod
    def _get_session() -> requests.Session:
        # 复用连接，提升批量执行性能
        if TestExecutionService._session is None:
            TestExecutionService._session = requests.Session()
        return TestExecutionService._session
    
    @staticmethod
    def execute_test_case(test_case: TestCase) -> Dict:
        """执行单个测试用例"""
        # 解析headers和body
        headers = json.loads(test_case.headers) if test_case.headers else {}
        body = json.loads(test_case.body) if test_case.body else None
        
        # 构建请求参数
        request_kwargs = {
            'method': test_case.method,
            'url': test_case.url,
            'headers': headers,
            'timeout': 30
        }
        
        # 根据请求方法添加body
        if test_case.method in ['POST', 'PUT', 'PATCH', 'DELETE'] and body:
            if isinstance(body, dict):
                request_kwargs['json'] = body
            else:
                request_kwargs['data'] = body
        
        result = {
            'status': 'failed',
            'actual_status_code': None,
            'expected_status_code': test_case.expected_status_code,
            'execution_time': 0,
            'error_message': None,
            'response_body': None
        }
        
        try:
            # 发送请求
            session = TestExecutionService._get_session()
            response = session.request(**request_kwargs)
            
            # 记录结果
            result['actual_status_code'] = response.status_code
            result['execution_time'] = int(response.elapsed.total_seconds() * 1000)  # 转换为毫秒
            
            # 检查状态码
            if response.status_code == test_case.expected_status_code:
                result['status'] = 'passed'
            else:
                result['status'] = 'failed'
                result['error_message'] = f'Expected status code {test_case.expected_status_code}, got {response.status_code}'
            
            # 尝试解析响应体
            try:
                result['response_body'] = response.json()
            except:
                # 如果无法解析为JSON，则存储为字符串
                result['response_body'] = response.text
        
        except requests.exceptions.RequestException as e:
            # 处理请求异常
            result['status'] = 'failed'
            result['error_message'] = str(e)
        
        return result
    
    @staticmethod
    def execute_test_cases(db: Session, test_case_ids: List[int], execution_name: Optional[str] = None, description: Optional[str] = None) -> ExecutionHistory:
        """执行多个测试用例"""
        # 创建执行历史记录
        execution_history = ExecutionHistory(
            name=execution_name or f"执行记录_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            description=description,
            status="running",
            total_cases=len(test_case_ids),
            passed_cases=0,
            failed_cases=0,
            skipped_cases=0,
            start_time=datetime.now()
        )
        
        db.add(execution_history)
        db.commit()
        db.refresh(execution_history)
        
        # 执行所有测试用例
        passed = 0
        failed = 0
        skipped = 0
        
        for test_case_id in test_case_ids:
            test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
            if not test_case:
                skipped += 1
                continue
            
            # 执行测试用例
            result = TestExecutionService.execute_test_case(test_case)
            
            # 创建执行结果记录
            execution_result = ExecutionResult(
                execution_history_id=execution_history.id,
                test_case_id=test_case.id,
                status=result['status'],
                actual_status_code=result['actual_status_code'],
                expected_status_code=result['expected_status_code'],
                execution_time=result['execution_time'],
                error_message=result['error_message'],
                response_body=json.dumps(result['response_body']) if result['response_body'] else None
            )
            
            db.add(execution_result)
            
            # 更新统计信息
            if result['status'] == 'passed':
                passed += 1
            elif result['status'] == 'failed':
                failed += 1
            else:
                skipped += 1
        
        # 更新执行历史记录
        end_time = datetime.now()
        execution_time = int((end_time - execution_history.start_time).total_seconds()) if execution_history.start_time else 0
        
        execution_history.status = "completed"
        execution_history.passed_cases = passed
        execution_history.failed_cases = failed
        execution_history.skipped_cases = skipped
        execution_history.end_time = end_time
        execution_history.execution_time = execution_time
        
        db.commit()
        db.refresh(execution_history)
        
        return execution_history
    
    @staticmethod
    def get_execution_history(db: Session, execution_history_id: int) -> Optional[ExecutionHistory]:
        """获取执行历史记录"""
        return db.query(ExecutionHistory).filter(ExecutionHistory.id == execution_history_id).first()
    
    @staticmethod
    def get_execution_histories(db: Session, skip: int = 0, limit: int = 100) -> List[ExecutionHistory]:
        """获取执行历史记录列表"""
        return db.query(ExecutionHistory).order_by(ExecutionHistory.created_at.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_execution_results(db: Session, execution_history_id: int) -> List[ExecutionResult]:
        """获取执行结果列表"""
        return db.query(ExecutionResult).filter(ExecutionResult.execution_history_id == execution_history_id).all()