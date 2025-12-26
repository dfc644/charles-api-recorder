from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class TestCase(Base):
    """测试用例模型"""
    __tablename__ = "test_cases"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    method = Column(String(10), nullable=False)  # GET, POST, PUT, DELETE等
    url = Column(Text, nullable=False)
    headers = Column(Text, nullable=True)  # JSON格式存储
    body = Column(Text, nullable=True)  # JSON或文本格式存储
    expected_status_code = Column(Integer, default=200)
    tags = Column(String(255), nullable=True)  # 逗号分隔的标签
    group = Column(String(255), nullable=True)  # 分组（前端 UI 对齐）
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    execution_results = relationship("ExecutionResult", back_populates="test_case")

class HarFile(Base):
    """HAR文件处理记录模型"""
    __tablename__ = "har_files"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    size = Column(Integer, nullable=True)
    total_cases = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ExecutionHistory(Base):
    """执行历史记录模型"""
    __tablename__ = "execution_histories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, default="")
    description = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="pending")  # pending, running, completed, failed
    total_cases = Column(Integer, default=0)
    passed_cases = Column(Integer, default=0)
    failed_cases = Column(Integer, default=0)
    skipped_cases = Column(Integer, default=0)
    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    execution_time = Column(Integer, nullable=True)  # 执行时间（秒）
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关系
    execution_results = relationship("ExecutionResult", back_populates="execution_history")

class ExecutionResult(Base):
    """执行结果模型"""
    __tablename__ = "execution_results"
    
    id = Column(Integer, primary_key=True, index=True)
    execution_history_id = Column(Integer, ForeignKey("execution_histories.id"), nullable=False)
    test_case_id = Column(Integer, ForeignKey("test_cases.id"), nullable=False)
    status = Column(String(20), nullable=False)  # passed, failed, skipped
    actual_status_code = Column(Integer, nullable=True)
    expected_status_code = Column(Integer, nullable=True)
    execution_time = Column(Integer, nullable=True)  # 执行时间（毫秒）
    error_message = Column(Text, nullable=True)
    response_body = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关系
    execution_history = relationship("ExecutionHistory", back_populates="execution_results")
    test_case = relationship("TestCase", back_populates="execution_results")