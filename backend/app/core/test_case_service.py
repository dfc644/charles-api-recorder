from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models import TestCase, HarFile
from app.schemas import TestCaseCreate, TestCaseUpdate
import json
import tempfile
import os
from app.core.har_parser import HarParser

class TestCaseService:
    """测试用例服务"""

    @staticmethod
    def _normalize_tags_to_db(tags: Optional[object]) -> Optional[str]:
        """将 tags 统一转换为数据库存储格式（逗号分隔字符串）"""
        if tags is None:
            return None
        if isinstance(tags, str):
            return tags
        if isinstance(tags, list):
            parts = [str(x).strip() for x in tags if str(x).strip()]
            return ",".join(parts) if parts else None
        return str(tags)
    
    @staticmethod
    def get_test_cases(db: Session, skip: int = 0, limit: int = 100, tags: Optional[str] = None) -> List[TestCase]:
        """获取测试用例列表"""
        query = db.query(TestCase)
        if tags:
            # 支持按标签过滤
            tag_list = tags.split(',')
            for tag in tag_list:
                query = query.filter(TestCase.tags.contains(tag.strip()))
        return query.offset(skip).limit(limit).all()
    
    @staticmethod
    def get_test_case(db: Session, test_case_id: int) -> Optional[TestCase]:
        """获取单个测试用例"""
        return db.query(TestCase).filter(TestCase.id == test_case_id).first()
    
    @staticmethod
    def create_test_case(db: Session, test_case: TestCaseCreate) -> TestCase:
        """创建测试用例"""
        # 将headers和body转换为JSON字符串
        headers_str = json.dumps(test_case.headers) if test_case.headers else None
        body_str = json.dumps(test_case.body) if test_case.body else None
        tags_str = TestCaseService._normalize_tags_to_db(getattr(test_case, "tags", None))
        
        db_test_case = TestCase(
            name=test_case.name,
            method=test_case.method,
            url=test_case.url,
            headers=headers_str,
            body=body_str,
            expected_status_code=test_case.expected_status_code,
            tags=tags_str,
            group=getattr(test_case, "group", None)
        )
        
        db.add(db_test_case)
        db.commit()
        db.refresh(db_test_case)
        return db_test_case
    
    @staticmethod
    def update_test_case(db: Session, test_case_id: int, test_case: TestCaseUpdate) -> Optional[TestCase]:
        """更新测试用例"""
        db_test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
        if not db_test_case:
            return None
        
        update_data = test_case.dict(exclude_unset=True)
        
        # 处理headers和body
        if 'headers' in update_data:
            update_data['headers'] = json.dumps(update_data['headers']) if update_data['headers'] else None
        if 'body' in update_data:
            update_data['body'] = json.dumps(update_data['body']) if update_data['body'] else None
        if 'tags' in update_data:
            update_data['tags'] = TestCaseService._normalize_tags_to_db(update_data['tags'])
        
        for field, value in update_data.items():
            setattr(db_test_case, field, value)
        
        db.commit()
        db.refresh(db_test_case)
        return db_test_case
    
    @staticmethod
    def delete_test_case(db: Session, test_case_id: int) -> bool:
        """删除测试用例"""
        db_test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
        if not db_test_case:
            return False
        
        db.delete(db_test_case)
        db.commit()
        return True
    
    @staticmethod
    def import_from_har(db: Session, har_content: bytes, filename: str, size: int) -> List[TestCase]:
        """从HAR文件导入测试用例"""
        # 创建临时文件
        temp_file_path = None
        created_cases = []
        
        try:
            # 写入临时文件到系统临时目录（Windows/Docker 兼容）
            temp_dir = os.path.join(tempfile.gettempdir(), 'charles-recorder')
            os.makedirs(temp_dir, exist_ok=True)
            with tempfile.NamedTemporaryFile(delete=False, suffix='.har', dir=temp_dir) as temp_file:
                temp_file.write(har_content)
                temp_file_path = temp_file.name
            
            # 解析HAR文件
            parser = HarParser(temp_file_path)
            requests_data = parser.parse()
            
            # 创建测试用例
            for req_data in requests_data:
                # 生成测试用例名称
                from urllib.parse import urlparse
                url_path = urlparse(req_data['url']).path
                case_name = f"{req_data['method']} {url_path}"
                
                # 处理headers和body
                headers = req_data['headers']
                body = req_data['body']
                
                # 转换非JSON格式的body
                if isinstance(body, str):
                    try:
                        body = json.loads(body)
                    except:
                        # 如果无法转换为JSON，则存储为字符串
                        body = None
                
                test_case = TestCaseCreate(
                    name=case_name,
                    method=req_data['method'],
                    url=req_data['url'],
                    headers=headers,
                    body=body,
                    expected_status_code=req_data['status_code'],
                    tags=None,
                    group=None
                )
                
                created_case = TestCaseService.create_test_case(db, test_case)
                created_cases.append(created_case)
            
            # 创建HAR文件记录
            har_file = HarFile(
                filename=filename,
                size=size,
                total_cases=len(created_cases)
            )
            db.add(har_file)
            db.commit()
            
            return created_cases
        finally:
            # 清理临时文件
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                    print(f'🧹 临时文件已清理: {temp_file_path}')
                except Exception as e:
                    print(f'⚠️ 清理临时文件失败: {e}')