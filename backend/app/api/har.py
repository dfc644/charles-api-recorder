from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.test_case_service import TestCaseService
from app.schemas import TestCaseResponse, Response
from app.models import HarFile
import json

router = APIRouter(
    prefix="/har",
    tags=["har"]
)

@router.post("/process", response_model=Response)
async def process_har_file(
    file: UploadFile = File(...),
    config: str = Form(default='{}'),
    db: Session = Depends(get_db)
):
    """处理HAR文件并生成测试用例"""
    
    print(f'📁 收到文件: {file.filename}, 大小: {file.size} bytes')
    
    # 验证文件类型
    if not file.filename or not file.filename.lower().endswith('.har'):
        raise HTTPException(status_code=400, detail='只支持.har格式文件')
    
    # 验证文件大小 (50MB限制)
    if file.size and file.size > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail='文件大小不能超过50MB')
    
    # 解析配置
    try:
        config_data = json.loads(config) if config and config != '{}' else {}
    except json.JSONDecodeError:
        config_data = {}
    
    try:
        # 读取文件内容
        content = await file.read()
        
        # 导入测试用例
        created_cases = TestCaseService.import_from_har(db, content, file.filename, file.size)
        
        # 构建响应
        result = {
            'success': True,
            'message': f'成功导入 {len(created_cases)} 个测试用例',
            'data': {
                'total_cases': len(created_cases),
                'cases': [
                    {
                        'id': case.id,
                        'name': case.name,
                        'method': case.method,
                        'url': case.url,
                        'expected_status_code': case.expected_status_code
                    } for case in created_cases
                ]
            },
            'errors': None
        }
        
        print(f'✅ 处理完成: {len(created_cases)} 个请求')
        return result
        
    except Exception as e:
        error_msg = f'处理失败: {str(e)}'
        print(f'❌ {error_msg}')
        raise HTTPException(status_code=500, detail=error_msg)

@router.get("/stats", response_model=Response)
async def get_har_stats(db: Session = Depends(get_db)):
    """获取HAR文件统计数据"""
    try:
        # 统计已处理的HAR文件数量
        processed_count = db.query(HarFile).count()
        
        # 构建响应
        result = {
            'success': True,
            'message': '获取HAR文件统计数据成功',
            'data': {
                'processed_count': processed_count
            },
            'errors': None
        }
        
        return result
    except Exception as e:
        error_msg = f'获取HAR文件统计数据失败: {str(e)}'
        print(f'❌ {error_msg}')
        raise HTTPException(status_code=500, detail=error_msg)