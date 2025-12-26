<template>
  <div class="har-upload-container">
    <!-- 一体化导入框 -->
    <div class="integrated-upload-box">
      <!-- 上传区域 -->
      <div v-if="!resultVisible" class="upload-section">
        <el-upload
          class="har-upload-demo"
          action="/api/har/process"
          :auto-upload="false"
          :on-change="handleFileChange"
          :file-list="fileList"
          :before-upload="beforeUpload"
          accept=".har"
          drag
        >
          <div class="upload-content">
            <el-icon class="upload-icon"><Upload /></el-icon>
            <div class="upload-text">
              <div class="main-text">拖拽 HAR 文件到此处，或</div>
              <div class="sub-text">支持上传 .har 格式文件，大小不超过 50MB</div>
            </div>
            <el-button type="primary" class="upload-btn">
              <el-icon><Plus /></el-icon>
              选择文件
            </el-button>
          </div>
        </el-upload>
        
        <!-- 文件列表和进度 -->
        <div v-if="fileList.length > 0" class="upload-detail-section">
          <!-- 已选择文件 -->
          <div class="selected-file">
            <el-icon class="file-icon"><Document /></el-icon>
            <div class="file-info">
              <div class="file-name">{{ fileList[0].name }}</div>
              <div class="file-size">{{ formatFileSize(fileList[0].size) }}</div>
            </div>
            <el-button 
              type="danger" 
              size="small" 
              @click="handleRemoveFile(fileList[0])"
              circle
              class="remove-btn"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
          
          <!-- 上传进度条 -->
          <div v-if="uploading" class="upload-progress">
            <el-progress 
              :percentage="uploadProgress" 
              :status="progressStatus"
              stroke-width="6"
              show-text
            />
            <div class="progress-text">正在处理文件... {{ Math.round(uploadProgress) }}%</div>
          </div>
          
          <!-- 操作按钮 -->
          <div class="upload-actions">
            <el-button type="success" @click="handleUpload" :loading="uploading" class="process-btn">
              <el-icon><CircleCheck /></el-icon>
              开始处理
            </el-button>
            <el-button @click="handleReset" class="reset-btn">
              <el-icon><RefreshRight /></el-icon>
              重置
            </el-button>
          </div>
        </div>
      </div>
      
      <!-- 处理结果区域 -->
      <div v-else class="result-section">
        <el-icon class="success-icon"><CircleCheck /></el-icon>
        <h3 class="result-title">处理成功</h3>
        <div class="result-message">{{ result.message }}</div>
        
        <div class="result-stats">
          <div class="stat-item">
            <div class="stat-value">{{ result.data.total_cases }}</div>
            <div class="stat-label">导入测试用例数</div>
          </div>
        </div>
        
        <div class="result-actions">
          <el-button type="primary" @click="goToTestCases" class="view-btn">
            <el-icon><ArrowRight /></el-icon>
            查看测试用例
          </el-button>
          <el-button @click="handleReset" class="reset-btn">
            <el-icon><RefreshRight /></el-icon>
            重新上传
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Upload, CircleCheck, RefreshRight, List, ArrowRight, Plus, Document, Delete } from '@element-plus/icons-vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const fileList = ref([])
const uploading = ref(false)
const resultVisible = ref(false)
const result = ref({})
const uploadProgress = ref(0)
const progressStatus = ref('success')

const beforeUpload = (file) => {
  // 验证文件类型
  const isHar = file.name.toLowerCase().endsWith('.har')
  if (!isHar) {
    ElMessage.error('请上传 .har 格式文件，其他格式不支持')
    return false
  }
  
  // 验证文件大小 (50MB)
  const maxSize = 50 * 1024 * 1024 // 50MB
  const isLtMaxSize = file.size <= maxSize
  if (!isLtMaxSize) {
    ElMessage.error(`文件大小不能超过 50MB，当前文件大小为 ${formatFileSize(file.size)}`)
    return false
  }
  
  return true
}

// 格式化文件大小
const formatFileSize = (size) => {
  if (!size) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(size) / Math.log(k))
  return parseFloat((size / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// 处理文件选择变化
const handleFileChange = (file, files) => {
  // 只保留最新选择的文件
  fileList.value = [file]
  resultVisible.value = false
  uploadProgress.value = 0
}

// 移除单个文件
const handleRemoveFile = (file) => {
  const index = fileList.value.findIndex(item => item.uid === file.uid)
  if (index > -1) {
    fileList.value.splice(index, 1)
  }
}

// 模拟上传进度
const simulateProgress = () => {
  return new Promise((resolve) => {
    const interval = setInterval(() => {
      uploadProgress.value += 5
      if (uploadProgress.value >= 90) {
        clearInterval(interval)
        resolve()
      }
    }, 300)
  })
}

const handleUpload = async () => {
  if (fileList.value.length === 0) {
    ElMessage.warning('请先选择一个HAR文件')
    return
  }
  
  uploading.value = true
  uploadProgress.value = 0
  progressStatus.value = 'success'
  
  try {
    // 模拟上传进度
    await simulateProgress()
    
    const formData = new FormData()
    formData.append('file', fileList.value[0].raw)
    formData.append('config', '{}')
    
    const response = await axios.post('/api/har/process', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    // 完成进度
    uploadProgress.value = 100
    
    if (response.data.success) {
      result.value = response.data
      resultVisible.value = true
      ElMessage.success(response.data.message)
      // 触发HAR文件处理成功事件，以便首页更新统计数据
      try {
        const event = new CustomEvent('har-uploaded')
        window.dispatchEvent(event)
        console.log('har-uploaded event dispatched successfully')
      } catch (error) {
        console.error('Failed to dispatch har-uploaded event:', error)
      }
    } else {
      progressStatus.value = 'exception'
      ElMessage.error(`处理失败: ${response.data.message}`)
    }
  } catch (error) {
    progressStatus.value = 'exception'
    console.error('上传失败:', error)
    // 更友好的错误提示
    const errorMsg = error.response?.data?.message || error.message || '上传失败，请检查网络连接后重试'
    ElMessage.error(`上传失败: ${errorMsg}`)
  } finally {
    uploading.value = false
  }
}

const handleReset = () => {
  fileList.value = []
  resultVisible.value = false
  uploadProgress.value = 0
}

const goToTestCases = () => {
  // 触发父组件的菜单切换
  try {
    const event = new CustomEvent('menu-select', { detail: '3' })
    window.dispatchEvent(event)
    console.log('menu-select event dispatched successfully with detail: 3')
  } catch (error) {
    console.error('Failed to dispatch menu-select event:', error)
  }
}

// 监听菜单切换事件
window.addEventListener('menu-select', (event) => {
  // 可以在这里添加处理逻辑
})
</script>

<style scoped>
.har-upload-container {
  padding: 20px 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  max-width: 800px;
  margin: 0 auto;
  min-height: calc(100vh - 100px);
  justify-content: center;
}

/* 一体化导入框 */
.integrated-upload-box {
  width: 100%;
  background: white;
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12);
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* 上传区域 */
.upload-section {
  padding: 0;
}

/* 文件上传区域 */
.har-upload-demo {
  width: 100%;
  background: transparent;
  border: none;
  border-radius: 0;
  padding: 0;
  text-align: center;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  margin: 0;
}

.har-upload-demo :deep(.el-upload-dragger) {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border: 2px dashed rgba(102, 126, 234, 0.3);
  border-radius: 16px 16px 0 0;
  padding: 50px 20px;
  text-align: center;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  margin: 0;
}

.har-upload-demo:hover :deep(.el-upload-dragger), 
.har-upload-demo :deep(.el-upload-dragger.is-dragover) {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
  transform: translateY(0);
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.15);
}

/* 上传内容 */
.upload-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

/* 上传图标 */
.upload-icon {
  font-size: 48px;
  color: #667eea;
  transition: all 0.3s ease;
}

.har-upload-demo:hover .upload-icon {
  transform: scale(1.1) rotate(5deg);
}

/* 上传文字 */
.upload-text {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.upload-text .main-text {
  color: #334155;
  font-size: 18px;
  font-weight: 600;
}

.upload-text .sub-text {
  color: #64748b;
  font-size: 14px;
  font-weight: 400;
}

/* 上传按钮 */
.upload-btn {
  font-size: 1rem;
  padding: 12px 32px;
  border-radius: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  box-shadow: 0 4px 16px rgba(102, 126, 234, 0.3);
  font-weight: 600;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.upload-btn:hover {
  background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

/* 上传详情区域 */
.upload-detail-section {
  padding: 25px 30px;
  background: white;
  border-top: 1px solid #e2e8f0;
  border-radius: 0 0 16px 16px;
}

/* 已选择文件 */
.selected-file {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 10px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.selected-file .file-icon {
  font-size: 24px;
  color: #667eea;
}

.selected-file .file-info {
  flex: 1;
  min-width: 0;
  text-align: left;
}

.selected-file .file-name {
  font-weight: 600;
  color: #334155;
  font-size: 1rem;
  margin-bottom: 5px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.selected-file .file-size {
  font-size: 0.85rem;
  color: #64748b;
  font-weight: 500;
}

.remove-btn {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  border: none;
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
  transition: all 0.3s ease;
}

.remove-btn:hover {
  background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.4);
}

/* 上传进度样式 */
.upload-progress {
  margin-bottom: 20px;
  padding: 20px;
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border-radius: 10px;
  border: 1px solid rgba(74, 222, 128, 0.3);
  box-shadow: 0 2px 12px rgba(74, 222, 128, 0.15);
}

.upload-progress :deep(.el-progress) {
  margin-bottom: 12px;
}

.upload-progress :deep(.el-progress-bar__inner) {
  background: linear-gradient(135deg, #4ade80 0%, #22c55e 100%);
}

.progress-text {
  text-align: center;
  font-weight: 600;
  color: #16a34a;
  font-size: 0.95rem;
}

/* 上传操作按钮 */
.upload-actions {
  display: flex;
  gap: 16px;
  justify-content: center;
}

.process-btn {
  padding: 10px 32px;
  font-size: 1rem;
  border-radius: 10px;
  font-weight: 600;
  background: linear-gradient(135deg, #4ade80 0%, #22c55e 100%);
  border: none;
  box-shadow: 0 4px 16px rgba(74, 222, 128, 0.3);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.process-btn:hover {
  background: linear-gradient(135deg, #34d399 0%, #16a34a 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(74, 222, 128, 0.4);
}

.process-btn:disabled {
  opacity: 0.6;
  pointer-events: none;
  transform: none;
}

.reset-btn {
  padding: 10px 28px;
  font-size: 1rem;
  border-radius: 10px;
  font-weight: 600;
  background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
  border: none;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.reset-btn:hover {
  background: linear-gradient(135deg, #e2e8f0 0%, #cbd5e1 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.18);
}

/* 处理结果区域 */
.result-section {
  padding: 60px 40px;
  text-align: center;
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  animation: slideUp 0.5s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.success-icon {
  font-size: 64px;
  color: #16a34a;
  margin-bottom: 20px;
  animation: bounce 0.6s ease-out;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-15px);
  }
}

.result-title {
  font-size: 24px;
  font-weight: 700;
  color: #166534;
  margin-bottom: 12px;
}

.result-message {
  font-size: 16px;
  color: #15803d;
  margin-bottom: 30px;
}

/* 结果统计 */
.result-stats {
  margin: 0 auto 30px;
  display: flex;
  justify-content: center;
}

.stat-item {
  background: white;
  padding: 25px 40px;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
  transition: all 0.3s ease;
}

.stat-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 32px rgba(102, 126, 234, 0.2);
}

.stat-value {
  font-size: 3rem;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 1rem;
  color: #64748b;
  font-weight: 500;
}

/* 结果操作按钮 */
.result-actions {
  display: flex;
  gap: 16px;
  justify-content: center;
}

.view-btn {
  padding: 12px 40px;
  font-size: 1.05rem;
  border-radius: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
  font-weight: 600;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.view-btn:hover {
  background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 28px rgba(102, 126, 234, 0.4);
}

/* 上传列表样式 */
.har-upload-demo :deep(.el-upload-list) {
  display: none; /* 隐藏默认的上传列表，使用自定义列表 */
}

/* 响应式设计 */
@media (max-width: 768px) {
  .har-upload-container {
    padding: 15px;
  }
  
  .integrated-upload-box {
    margin: 0 10px;
  }
  
  .har-upload-demo :deep(.el-upload-dragger) {
    padding: 30px 15px;
  }
  
  .upload-content {
    gap: 15px;
  }
  
  .upload-icon {
    font-size: 36px;
  }
  
  .upload-text .main-text {
    font-size: 16px;
  }
  
  .upload-text .sub-text {
    font-size: 12px;
  }
  
  .upload-btn {
    font-size: 0.9rem;
    padding: 10px 25px;
  }
  
  .upload-detail-section {
    padding: 20px 15px;
  }
  
  .selected-file {
    padding: 12px;
    gap: 10px;
  }
  
  .selected-file .file-icon {
    font-size: 20px;
  }
  
  .selected-file .file-name {
    font-size: 0.9rem;
  }
  
  .selected-file .file-size {
    font-size: 0.75rem;
  }
  
  .upload-actions {
    flex-direction: column;
    align-items: center;
  }
  
  .process-btn, .reset-btn {
    width: 100%;
    max-width: 300px;
  }
  
  .result-section {
    padding: 40px 20px;
  }
  
  .success-icon {
    font-size: 48px;
  }
  
  .result-title {
    font-size: 20px;
  }
  
  .result-message {
    font-size: 14px;
  }
  
  .stat-item {
    padding: 20px 30px;
  }
  
  .stat-value {
    font-size: 2.5rem;
  }
  
  .result-actions {
    flex-direction: column;
    align-items: center;
  }
  
  .view-btn {
    width: 100%;
    max-width: 300px;
  }
}
</style>