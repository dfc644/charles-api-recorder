from flask import Flask, request, jsonify
from flask_cors import CORS
import tempfile
import os
import json
import traceback
import sys
from datetime import datetime

# 导入SQLAlchemy相关模块
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func

# 导入其他必要的模块
from urllib.parse import urlparse
import re
import requests

# 数据库配置
DATABASE_URL = "sqlite:///./charles_recorder.db"

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # SQLite特定配置
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()

# 数据库模型
class TestCase(Base):
    """测试用例模型"""
    __tablename__ = "test_cases"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    method = Column(String(10), nullable=False)
    url = Column(Text, nullable=False)
    headers = Column(Text, nullable=True)
    body = Column(Text, nullable=True)
    expected_status_code = Column(Integer, default=200)
    tags = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class ExecutionHistory(Base):
    """执行历史记录模型"""
    __tablename__ = "execution_histories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, default="")
    description = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="pending")
    total_cases = Column(Integer, default=0)
    passed_cases = Column(Integer, default=0)
    failed_cases = Column(Integer, default=0)
    skipped_cases = Column(Integer, default=0)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    execution_time = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

class ExecutionResult(Base):
    """执行结果模型"""
    __tablename__ = "execution_results"
    
    id = Column(Integer, primary_key=True, index=True)
    execution_history_id = Column(Integer, nullable=False)
    test_case_id = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False)
    actual_status_code = Column(Integer, nullable=True)
    expected_status_code = Column(Integer, nullable=True)
    execution_time = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    response_body = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

class HarFile(Base):
    """HAR文件处理记录模型"""
    __tablename__ = "har_files"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    size = Column(Integer, nullable=True)
    total_cases = Column(Integer, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建Flask应用
app = Flask(__name__)
CORS(app, origins=[
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174"
])

# 依赖项：获取数据库会话
def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# HAR文件解析器类
class HarParser:
    """HAR文件解析器"""
    
    def __init__(self, har_file_path):
        self.har_file = har_file_path
        self.requests_data = []
        self.base_urls = set()
        
    def parse(self):
        """解析HAR文件"""
        try:
            with open(self.har_file, 'r', encoding='utf-8') as f:
                har_data = json.load(f)
        except Exception as e:
            raise ValueError(f'HAR文件解析失败: {e}')
        
        entries = har_data.get('log', {}).get('entries', [])
        print(f'📊 找到 {len(entries)} 个请求记录')
        
        for i, entry in enumerate(entries):
            try:
                request_data = self._extract_request_data(entry, i+1)
                if request_data:
                    self.requests_data.append(request_data)
                    parsed_url = urlparse(request_data['url'])
                    self.base_urls.add(f'{parsed_url.scheme}://{parsed_url.netloc}')
            except Exception as e:
                print(f'⚠️ 跳过请求 #{i+1}: {e}')
                continue
        
        print(f'✅ 成功解析 {len(self.requests_data)} 个有效请求')
        return self.requests_data
    
    def _extract_request_data(self, entry, index):
        """提取单个请求数据"""
        request = entry['request']
        response = entry.get('response', {})
        
        # 清洗头部
        clean_headers = self._sanitize_headers(request.get('headers', []))
        
        # 处理请求体
        body_data = self._extract_body(request.get('postData', {}))
        
        url = request.get('url', '')
        if not url.startswith('http'):
            return None
        
        return {
            'index': index,
            'method': request.get('method', 'GET'),
            'url': url,
            'headers': clean_headers,
            'body': body_data,
            'status_code': response.get('status', 200),
            'response_time': entry.get('time', 0)
        }
    
    def _sanitize_headers(self, raw_headers):
        """清洗请求头"""
        clean_headers = {}
        cookies = []
        
        # HTTP/2伪头部黑名单
        PSEUDO_HEADERS = {':method', ':authority', ':scheme', ':path', ':status', ':protocol'}
        
        for header in raw_headers:
            name = header.get('name', '').strip()
            value = header.get('value', '').strip()
            
            # 过滤伪头部
            if name.startswith(':') or name.lower() in PSEUDO_HEADERS:
                print(f'🚫 过滤伪头部: {name}')
                continue
            
            # 过滤Charles特定头
            if 'charles' in name.lower():
                continue
            
            # Cookie特殊处理
            if name.lower() == 'cookie':
                cookies.append(value)
            else:
                # 清理非法字符
                clean_name = re.sub(r'[^w\-]', '_', name)
                clean_headers[clean_name] = value
        
        # 合并Cookie
        if cookies:
            clean_headers['Cookie'] = '; '.join(cookies)
        
        return clean_headers
    
    def _extract_body(self, post_data):
        """提取请求体数据"""
        if not post_data:
            return None
        
        text = post_data.get('text', '')
        mime_type = post_data.get('mimeType', '')
        
        if 'application/json' in mime_type:
            try:
                return json.loads(text)
            except:
                return text
        elif 'application/x-www-form-urlencoded' in mime_type:
            # 简单解析表单数据
            from urllib.parse import parse_qs
            try:
                return dict(parse_qs(text))
            except:
                return text
        else:
            return text

# 健康检查接口
@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    import platform
    return jsonify({
        'status': 'healthy', 
        'message': 'Charles API录制器后端服务运行正常',
        'version': '1.0.0',
        'platform': platform.system(),
        'python_version': platform.python_version()
    })

# 根路径
@app.route('/', methods=['GET'])
def root():
    """根路径"""
    return jsonify({
        'message': '🚀 Charles API录制器后端服务',
        'docs': '/docs',
        'health': '/api/health',
        'platform': sys.platform
    })

# 处理HAR文件接口
@app.route('/api/har/process', methods=['POST'])
def process_har_file():
    """处理HAR文件并生成测试用例"""
    
    try:
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '未找到文件'}), 400
        
        file = request.files['file']
        config = request.form.get('config', '{}')
        
        print(f'📁 收到文件: {file.filename}')
        
        # 验证文件类型
        if not file.filename or not file.filename.lower().endswith('.har'):
            return jsonify({'success': False, 'message': '只支持.har格式文件'}), 400
        
        # 解析配置
        try:
            config_data = json.loads(config) if config and config != '{}' else {}
        except json.JSONDecodeError:
            config_data = {}
        
        # 保存文件到D盘临时目录
        temp_dir = os.path.join('D:', 'temp', 'charles-recorder')
        os.makedirs(temp_dir, exist_ok=True)
        
        # 创建临时文件
        import uuid
        temp_filename = f'charles_{uuid.uuid4().hex[:8]}.har'
        temp_file_path = os.path.join(temp_dir, temp_filename)
        file.save(temp_file_path)
        
        print(f'📄 临时文件已保存: {temp_file_path}')
        
        # 解析HAR文件
        parser = HarParser(temp_file_path)
        requests_data = parser.parse()
        
        if not requests_data:
            return jsonify({'success': False, 'message': 'HAR文件中没有找到有效的HTTP请求'}), 400
        
        # 创建测试用例
        db = next(get_db())
        created_cases = []
        
        for req_data in requests_data:
            # 生成测试用例名称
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
                    body = None
            
            # 创建测试用例
            test_case = TestCase(
                name=case_name,
                method=req_data['method'],
                url=req_data['url'],
                headers=json.dumps(headers) if headers else None,
                body=json.dumps(body) if body else None,
                expected_status_code=req_data['status_code'],
                tags=None
            )
            
            db.add(test_case)
            created_cases.append(test_case)
        
        # 创建HAR文件记录
        har_file = HarFile(
            filename=file.filename,
            size=file.content_length or 0,
            total_cases=len(created_cases)
        )
        db.add(har_file)
        
        # 提交到数据库
        db.commit()
        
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
            }
        }
        
        print(f'✅ 处理完成: {len(created_cases)} 个请求')
        return jsonify(result)
        
    except Exception as e:
        error_msg = f'处理失败: {str(e)}'
        print(f'❌ {error_msg}')
        print('📋 详细错误信息:')
        print(traceback.format_exc())
        return jsonify({'success': False, 'message': error_msg}), 500
    
    finally:
        # 清理临时文件
        if 'temp_file_path' in locals() and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
                print(f'🧹 临时文件已清理: {temp_file_path}')
            except Exception as e:
                print(f'⚠️ 清理临时文件失败: {e}')

# 获取测试用例列表
@app.route('/api/test-cases', methods=['GET'])
def get_test_cases():
    """获取测试用例列表"""
    db = next(get_db())
    
    # 获取查询参数
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 100))
    tags = request.args.get('tags', None)
    
    # 构建查询
    query = db.query(TestCase)
    if tags:
        # 支持按标签过滤
        tag_list = tags.split(',')
        for tag in tag_list:
            query = query.filter(TestCase.tags.contains(tag.strip()))
    
    # 执行查询
    test_cases = query.offset(skip).limit(limit).all()
    
    # 转换为响应格式
    result = []
    for case in test_cases:
        result.append({
            'id': case.id,
            'name': case.name,
            'method': case.method,
            'url': case.url,
            'headers': json.loads(case.headers) if case.headers else None,
            'body': json.loads(case.body) if case.body else None,
            'expected_status_code': case.expected_status_code,
            'tags': case.tags,
            'created_at': case.created_at.isoformat(),
            'updated_at': case.updated_at.isoformat() if case.updated_at else None
        })
    
    return jsonify(result)

# 获取单个测试用例
@app.route('/api/test-cases/<int:test_case_id>', methods=['GET'])
def get_test_case(test_case_id):
    """获取单个测试用例"""
    db = next(get_db())
    
    test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
    
    if not test_case:
        return jsonify({'success': False, 'message': '测试用例不存在'}), 404
    
    result = {
        'id': test_case.id,
        'name': test_case.name,
        'method': test_case.method,
        'url': test_case.url,
        'headers': json.loads(test_case.headers) if test_case.headers else None,
        'body': json.loads(test_case.body) if test_case.body else None,
        'expected_status_code': test_case.expected_status_code,
        'tags': test_case.tags,
        'created_at': test_case.created_at.isoformat(),
        'updated_at': test_case.updated_at.isoformat() if test_case.updated_at else None
    }
    return jsonify(result)

# 更新测试用例
@app.route('/api/test-cases/<int:test_case_id>', methods=['PUT'])
def update_test_case(test_case_id):
    """更新测试用例"""
    db = next(get_db())
    
    test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
    
    if not test_case:
        return jsonify({'success': False, 'message': '测试用例不存在'}), 404
    
    # 获取请求数据
    data = request.get_json()
    
    # 更新测试用例字段
    if 'name' in data:
        test_case.name = data['name']
    if 'method' in data:
        test_case.method = data['method']
    if 'url' in data:
        test_case.url = data['url']
    if 'headers' in data:
        test_case.headers = json.dumps(data['headers']) if data['headers'] else None
    if 'body' in data:
        test_case.body = json.dumps(data['body']) if data['body'] else None
    if 'expected_status_code' in data:
        test_case.expected_status_code = data['expected_status_code']
    if 'tags' in data:
        test_case.tags = data['tags']
    
    # 提交到数据库
    db.commit()
    db.refresh(test_case)
    
    # 返回更新后的测试用例
    result = {
        'id': test_case.id,
        'name': test_case.name,
        'method': test_case.method,
        'url': test_case.url,
        'headers': json.loads(test_case.headers) if test_case.headers else None,
        'body': json.loads(test_case.body) if test_case.body else None,
        'expected_status_code': test_case.expected_status_code,
        'tags': test_case.tags,
        'created_at': test_case.created_at.isoformat(),
        'updated_at': test_case.updated_at.isoformat() if test_case.updated_at else None
    }
    return jsonify(result)

# 删除测试用例
@app.route('/api/test-cases/<int:test_case_id>', methods=['DELETE'])
def delete_test_case(test_case_id):
    """删除测试用例"""
    db = next(get_db())
    
    test_case = db.query(TestCase).filter(TestCase.id == test_case_id).first()
    
    if not test_case:
        return jsonify({'success': False, 'message': '测试用例不存在'}), 404
    
    db.delete(test_case)
    db.commit()
    return jsonify({'success': True, 'message': '测试用例删除成功'})

# 执行测试用例
@app.route('/api/execution/execute', methods=['POST'])
def execute_test_cases():
    """执行测试用例"""
    try:
        data = request.get_json()
        test_case_ids = data.get('test_case_ids', [])
        execution_name = data.get('name', '')
        description = data.get('description', '')
        
        if not test_case_ids:
            return jsonify({'success': False, 'message': '未指定测试用例ID'}), 400
        
        # 获取测试用例
        db = next(get_db())
        test_cases = db.query(TestCase).filter(TestCase.id.in_(test_case_ids)).all()
        
        if not test_cases:
            return jsonify({'success': False, 'message': '未找到指定的测试用例'}), 404
        
        # 创建执行历史记录
        execution_history = ExecutionHistory(
            name=execution_name or f"执行记录_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            description=description,
            status="running",
            total_cases=len(test_cases),
            passed_cases=0,
            failed_cases=0,
            skipped_cases=0,
            start_time=datetime.now()
        )
        
        db.add(execution_history)
        db.commit()
        db.refresh(execution_history)
        
        # 执行测试用例
        passed = 0
        failed = 0
        
        for test_case in test_cases:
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
            
            # 发送请求
            status = 'failed'
            actual_status_code = None
            execution_time = 0
            error_message = None
            response_body = None
            
            try:
                start_time = datetime.now()
                response = requests.request(**request_kwargs)
                end_time = datetime.now()
                execution_time = int((end_time - start_time).total_seconds() * 1000)  # 转换为毫秒
                
                # 记录结果
                actual_status_code = response.status_code
                
                # 检查状态码
                if response.status_code == test_case.expected_status_code:
                    status = 'passed'
                    passed += 1
                else:
                    status = 'failed'
                    failed += 1
                    error_message = f'Expected status code {test_case.expected_status_code}, got {response.status_code}'
                
                # 尝试解析响应体
                try:
                    response_body = response.json()
                except:
                    # 如果无法解析为JSON，则存储为字符串
                    response_body = response.text
            except Exception as e:
                status = 'failed'
                failed += 1
                error_message = str(e)
            
            # 保存执行结果
            execution_result = ExecutionResult(
                execution_history_id=execution_history.id,
                test_case_id=test_case.id,
                status=status,
                actual_status_code=actual_status_code,
                expected_status_code=test_case.expected_status_code,
                execution_time=execution_time,
                error_message=error_message,
                response_body=json.dumps(response_body) if response_body else None
            )
            
            db.add(execution_result)
        
        # 更新执行历史记录
        end_time = datetime.now()
        execution_time = int((end_time - execution_history.start_time).total_seconds())
        
        execution_history.status = "completed"
        execution_history.passed_cases = passed
        execution_history.failed_cases = failed
        execution_history.end_time = end_time
        execution_history.execution_time = execution_time
        
        db.commit()
        
        # 返回执行结果
        result = {
            'id': execution_history.id,
            'name': execution_history.name,
            'description': execution_history.description,
            'status': execution_history.status,
            'total_cases': execution_history.total_cases,
            'passed_cases': execution_history.passed_cases,
            'failed_cases': execution_history.failed_cases,
            'skipped_cases': execution_history.skipped_cases,
            'start_time': execution_history.start_time.isoformat(),
            'end_time': execution_history.end_time.isoformat(),
            'execution_time': execution_history.execution_time,
            'created_at': execution_history.created_at.isoformat()
        }
        
        return jsonify(result)
        
    except Exception as e:
        error_msg = f'执行测试失败: {str(e)}'
        print(f'❌ {error_msg}')
        print('📋 详细错误信息:')
        print(traceback.format_exc())
        return jsonify({'success': False, 'message': error_msg}), 500

# 获取执行历史列表
@app.route('/api/execution/histories', methods=['GET'])
def get_execution_histories():
    """获取执行历史列表"""
    db = next(get_db())
    
    # 获取查询参数
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 100))
    
    # 执行查询
    histories = db.query(ExecutionHistory).order_by(ExecutionHistory.created_at.desc()).offset(skip).limit(limit).all()
    
    # 转换为响应格式
    result = []
    for history in histories:
        result.append({
            'id': history.id,
            'name': history.name,
            'description': history.description,
            'status': history.status,
            'total_cases': history.total_cases,
            'passed_cases': history.passed_cases,
            'failed_cases': history.failed_cases,
            'skipped_cases': history.skipped_cases,
            'start_time': history.start_time.isoformat() if history.start_time else None,
            'end_time': history.end_time.isoformat() if history.end_time else None,
            'execution_time': history.execution_time,
            'created_at': history.created_at.isoformat()
        })
    
    return jsonify(result)

# 获取单个执行历史
@app.route('/api/execution/histories/<int:execution_history_id>', methods=['GET'])
def get_execution_history(execution_history_id):
    """获取单个执行历史"""
    db = next(get_db())
    
    history = db.query(ExecutionHistory).filter(ExecutionHistory.id == execution_history_id).first()
    
    if not history:
        return jsonify({'success': False, 'message': '执行历史记录不存在'}), 404
    
    # 转换为响应格式
    result = {
        'id': history.id,
        'name': history.name,
        'description': history.description,
        'status': history.status,
        'total_cases': history.total_cases,
        'passed_cases': history.passed_cases,
        'failed_cases': history.failed_cases,
        'skipped_cases': history.skipped_cases,
        'start_time': history.start_time.isoformat() if history.start_time else None,
        'end_time': history.end_time.isoformat() if history.end_time else None,
        'execution_time': history.execution_time,
        'created_at': history.created_at.isoformat()
    }
    
    return jsonify(result)

# 获取执行结果列表
@app.route('/api/execution/histories/<int:execution_history_id>/results', methods=['GET'])
def get_execution_results(execution_history_id):
    """获取执行结果列表"""
    db = next(get_db())
    
    # 获取执行结果
    results = db.query(ExecutionResult).filter(ExecutionResult.execution_history_id == execution_history_id).all()
    
    # 转换为响应格式
    result_list = []
    for result in results:
        # 获取对应的测试用例
        test_case = db.query(TestCase).filter(TestCase.id == result.test_case_id).first()
        
        result_list.append({
            'id': result.id,
            'execution_history_id': result.execution_history_id,
            'test_case_id': result.test_case_id,
            'test_case': {
                'id': test_case.id,
                'name': test_case.name,
                'method': test_case.method,
                'url': test_case.url,
                'expected_status_code': test_case.expected_status_code
            } if test_case else None,
            'status': result.status,
            'actual_status_code': result.actual_status_code,
            'expected_status_code': result.expected_status_code,
            'execution_time': result.execution_time,
            'error_message': result.error_message,
            'response_body': json.loads(result.response_body) if result.response_body else None,
            'created_at': result.created_at.isoformat()
        })
    
    return jsonify(result_list)

# 获取HAR文件统计数据
@app.route('/api/har/stats', methods=['GET'])
def get_har_stats():
    """获取HAR文件统计数据"""
    print("🔍 收到/api/har/stats请求")
    
    try:
        db = next(get_db())
        print("✅ 成功获取数据库会话")
        
        # 统计已处理的HAR文件数量
        processed_count = db.query(HarFile).count()
        print(f"📊 已处理HAR文件数量: {processed_count}")
        
        # 构建响应
        result = {
            'success': True,
            'message': '获取HAR文件统计数据成功',
            'data': {
                'processed_count': processed_count
            },
            'errors': None
        }
        
        print(f"✅ 返回响应: {json.dumps(result)}")
        return jsonify(result)
    except Exception as e:
        error_msg = f'获取HAR文件统计数据失败: {str(e)}'
        print(f'❌ {error_msg}')
        print('📋 详细错误信息:')
        print(traceback.format_exc())
        error_result = {'success': False, 'message': error_msg}
        print(f"❌ 返回错误响应: {json.dumps(error_result)}")
        return jsonify(error_result), 500

# 启动应用
if __name__ == '__main__':
    print('🚀 启动Charles API录制器后端服务...')
    print(f'📋 运行平台: {sys.platform}')
    print(f'📋 监听地址: 0.0.0.0:8000')
    print('=' * 50)
    
    # 创建数据库表
    Base.metadata.create_all(bind=engine)
    
    # 启动Flask应用
    app.run(host='0.0.0.0', port=8000, debug=False, threaded=True)