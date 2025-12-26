<template>
  <div class="test-execution-container">
    <div class="execution-header">
      <h3>执行测试</h3>
      <p>选择要执行的测试用例，然后点击执行按钮</p>
    </div>
    
    <div class="execution-content">
      <div class="execution-left">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <h4>测试用例列表</h4>
            </div>
          </template>
          
          <el-table
            v-loading="loading"
            :data="testCases"
            @selection-change="handleSelectionChange"
            stripe
            border
            max-height="calc(100vh - 350px)"
            class="test-cases-table"
          >
            <el-table-column
              type="selection"
              width="55"
            />
            <el-table-column
              label="ID"
              width="80"
              align="center"
            >
              <template #default="scope">
                {{ scope.$index + 1 }}
              </template>
            </el-table-column>
            <el-table-column
              prop="name"
              label="名称"
              min-width="200"
              show-overflow-tooltip
            />
            <el-table-column
              prop="method"
              label="方法"
              width="100"
            >
              <template #default="scope">
                <el-tag
                  :type="getMethodTagType(scope.row.method)"
                  size="small"
                >
                  {{ scope.row.method }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column
              prop="expected_status_code"
              label="预期状态码"
              width="120"
            />
          </el-table>
        </el-card>
      </div>
      
      <div class="execution-right">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <h4>执行配置</h4>
            </div>
          </template>
          
          <el-form :model="executionForm" label-position="top" size="large">
            <el-form-item label="执行名称">
              <el-input
                v-model="executionForm.name"
                placeholder="请输入执行名称，默认为当前时间"
              />
            </el-form-item>
            
            <el-form-item label="执行描述">
              <el-input
                v-model="executionForm.description"
                type="textarea"
                placeholder="请输入执行描述"
                :rows="2"
              />
            </el-form-item>
            

            
            <div class="execution-stats">
              <el-statistic
                title="选中测试用例数"
                :value="selectedCases.length"
                :precision="0"
              >
                <template #suffix>
                  <el-icon><List /></el-icon>
                </template>
              </el-statistic>
            </div>
          </el-form>
          
          <div class="execution-actions">
            <el-button
              type="success"
              size="large"
              @click="handleExecute"
              :loading="executing"
              :disabled="selectedCases.length === 0"
            >
              <el-icon><Right /></el-icon>
              开始执行
            </el-button>
          </div>
        </el-card>
      </div>
    </div>
    
    <!-- 执行结果对话框 -->
    <el-dialog
      v-model="resultVisible"
      title="执行结果"
      width="80%"
      :before-close="handleResultClose"
      destroy-on-close
      center
      custom-class="execution-result-dialog"
      :close-on-click-modal="false"
      :fullscreen="false"
    >
      <div v-if="executionResult" class="result-content" style="max-height: calc(100vh - 200px); overflow-y: auto;">
        <!-- 执行摘要卡片 -->
        <el-card shadow="hover" class="summary-card">
          <!-- 执行步骤 -->
          <div class="steps-container">
            <el-steps 
              :active="2" 
              finish-status="success" 
              align-center
              class="execution-steps"
            >
              <el-step
                v-for="(step, index) in resultSteps"
                :key="step.title"
                :title="step.title"
                :description="step.description"
              />
              <!-- 移除自定义图标，使用默认图标 -->
            </el-steps>
          </div>
          
          <!-- 统计数据 -->
          <div class="stats-grid-enhanced">
            <div class="stat-item success">
              <div class="stat-content">
                <div class="stat-icon">
                  <el-icon><CircleCheck /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-label">通过</div>
                  <div class="stat-value">{{ executionResult.passed_cases }}</div>
                </div>
              </div>
            </div>
            <div class="stat-item danger">
              <div class="stat-content">
                <div class="stat-icon">
                  <el-icon><CircleClose /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-label">失败</div>
                  <div class="stat-value">{{ executionResult.failed_cases }}</div>
                </div>
              </div>
            </div>
            <div class="stat-item warning">
              <div class="stat-content">
                <div class="stat-icon">
                  <el-icon><CirclePlus /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-label">跳过</div>
                  <div class="stat-value">{{ executionResult.skipped_cases }}</div>
                </div>
              </div>
            </div>
            <div class="stat-item info">
              <div class="stat-content">
                <div class="stat-icon">
                  <el-icon><List /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-label">总用例数</div>
                  <div class="stat-value">{{ executionResult.total_cases }}</div>
                </div>
              </div>
            </div>
            <div class="stat-item">
              <div class="stat-content">
                <div class="stat-icon">
                  <el-icon><Timer /></el-icon>
                </div>
                <div class="stat-details">
                  <div class="stat-label">执行时间</div>
                  <div class="stat-value">{{ executionResult.execution_time }}秒</div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 通过率环形图 -->
          <div class="pass-rate-container-enhanced">
            <div class="pass-rate-card">
              <div class="pass-rate-header">
                <h4>测试通过率</h4>
              </div>
              <el-progress
                type="circle"
                :percentage="getPassRate()"
                :width="160"
                :stroke-width="16"
                :status="getPassRate() === 100 ? 'success' : getPassRate() >= 60 ? 'warning' : 'danger'"
                :format="progressFormat"
                class="pass-rate-chart"
              >
                <template #default="scope">
                  <div class="progress-content">
                    <div class="progress-percentage">{{ scope.percentage }}%</div>
                    <div class="progress-text">通过率</div>
                    <div class="progress-subtext">
                      {{ executionResult.passed_cases }}/{{ executionResult.total_cases }}
                    </div>
                  </div>
                </template>
              </el-progress>
              <div class="pass-rate-footer">
                <div class="pass-rate-desc" :class="{
                  'pass-rate-excellent': getPassRate() === 100,
                  'pass-rate-good': getPassRate() >= 60 && getPassRate() < 100,
                  'pass-rate-poor': getPassRate() < 60
                }">
                  {{ getPassRate() === 100 ? '🎉 所有测试用例都通过了！' : getPassRate() >= 60 ? '⚠️ 部分测试用例失败，需要检查' : '❌ 测试用例通过率较低' }}
                </div>
              </div>
            </div>
          </div>
        </el-card>
        
        <!-- 执行详情 -->
        <div class="details-section">
          <div class="section-header">
            <h3>执行详情</h3>
            <div class="section-actions">
              <el-tag type="info" size="small">共 {{ executionResults.length }} 条记录</el-tag>
            </div>
          </div>
          
          <el-card shadow="hover" class="details-card">
            <el-table
              :data="executionResults"
              stripe
              border
              class="results-table"
              fit
              :row-class-name="tableRowClassName"
            >
              <el-table-column
                type="index"
                label="序号"
                width="80"
                align="center"
              >
                <template #default="scope">
                  <span class="case-id">{{ scope.$index + 1 }}</span>
                </template>
              </el-table-column>
              <el-table-column
                prop="test_case.name"
                label="用例名称"
                min-width="250"
                show-overflow-tooltip
              >
                <template #default="scope">
                  <div class="case-name">{{ scope.row.test_case.name }}</div>
                </template>
              </el-table-column>
              <el-table-column
                prop="status"
                label="执行状态"
                width="140"
                align="center"
              >
                <template #default="scope">
                  <el-tag
                    :type="getStatusTagType(scope.row.status)"
                    size="large"
                    effect="light"
                    class="status-tag"
                  >
                    <el-icon class="tag-icon" :size="16">
                      <Check v-if="scope.row.status === 'passed'" />
                      <Close v-else-if="scope.row.status === 'failed'" />
                      <CirclePlus v-else />
                    </el-icon>
                    {{ scope.row.status === 'passed' ? '通过' : scope.row.status === 'failed' ? '失败' : '跳过' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column
                prop="actual_status_code"
                label="实际状态码"
                width="120"
                align="center"
              >
                <template #default="scope">
                  <span :class="['status-code', scope.row.status === 'passed' ? 'success' : 'danger']">
                    {{ scope.row.actual_status_code || '-' }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column
                prop="expected_status_code"
                label="预期状态码"
                width="120"
                align="center"
              >
                <template #default="scope">
                  <span class="expected-status">{{ scope.row.expected_status_code }}</span>
                </template>
              </el-table-column>
              <el-table-column
                prop="execution_time"
                label="执行时间(ms)"
                width="150"
                align="center"
              >
                <template #default="scope">
                  <div class="execution-time-container">
                    <el-progress
                      type="line"
                      :percentage="Math.min((scope.row.execution_time / 1000) * 100, 100)"
                      :width="100"
                      :stroke-width="8"
                      :color="scope.row.execution_time > 500 ? '#f56c6c' : scope.row.execution_time > 200 ? '#e6a23c' : '#67c23a'"
                      class="execution-time-progress"
                    >
                    </el-progress>
                    <span class="execution-time-text">{{ scope.row.execution_time }}ms</span>
                  </div>
                </template>
              </el-table-column>
              <el-table-column
                prop="error_message"
                label="错误信息"
                min-width="350"
              >
                <template #default="scope">
                  <div class="error-message-container">
                    <template v-if="scope.row.error_message">
                      <el-popover
                        placement="top"
                        title="完整错误信息"
                        width="500"
                        trigger="hover"
                        effect="light"
                      >
                        <pre class="error-popover-content">{{ scope.row.error_message }}</pre>
                        <template #reference>
                          <div class="error-text-wrapper">
                            <el-icon class="error-icon"><WarningFilled /></el-icon>
                            <span class="error-text">{{ scope.row.error_message.substring(0, 60) }}{{ scope.row.error_message.length > 60 ? '...' : '' }}</span>
                          </div>
                        </template>
                      </el-popover>
                    </template>
                    <span v-else class="no-error">
                      <el-icon class="success-icon"><Check /></el-icon>
                      无错误
                    </span>
                  </div>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>
        
        <!-- 底部操作按钮 -->
        <div class="result-footer-enhanced">
          <el-button type="default" @click="handleResultClose" class="footer-btn">
            <el-icon><Close /></el-icon>
            关闭
          </el-button>
          <el-button type="primary" @click="handleViewHistory" class="footer-btn">
            <el-icon><Document /></el-icon>
            查看执行历史
          </el-button>
          <el-button type="success" @click="handleResultClose" class="footer-btn">
            <el-icon><Check /></el-icon>
            完成
          </el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { Check, Close, Right, List, Document, WarningFilled, CircleCheck, CircleClose, CirclePlus, Timer } from '@element-plus/icons-vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

// 状态
const testCases = ref([])
const selectedCases = ref([])
const loading = ref(false)
const executing = ref(false)
const resultVisible = ref(false)
const executionResult = ref(null)
const executionResults = ref([])

// 执行表单
const executionForm = ref({
  name: '',
  description: ''
})

// 执行步骤
const resultSteps = ref([
  { title: '准备执行', description: '正在准备执行环境' },
  { title: '执行中', description: '正在执行测试用例' },
  { title: '执行完成', description: '测试用例执行完成' }
])

// 根据HTTP方法返回标签类型
const getMethodTagType = (method) => {
  const methodTypes = {
    'GET': 'success',
    'POST': 'primary',
    'PUT': 'warning',
    'DELETE': 'danger',
    'PATCH': 'info',
    'HEAD': 'success',
    'OPTIONS': 'info'
  }
  return methodTypes[method] || 'default'
}

// 根据状态返回标签类型
const getStatusTagType = (status) => {
  const statusTypes = {
    'passed': 'success',
    'failed': 'danger',
    'skipped': 'warning'
  }
  return statusTypes[status] || 'default'
}

// 获取测试用例列表
const fetchTestCases = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/test-cases')
    // 按创建时间倒序排序，新创建的用例显示在前面
    const sortedCases = response.data.sort((a, b) => {
      const dateA = new Date(a.created_at)
      const dateB = new Date(b.created_at)
      return dateB - dateA
    })
    testCases.value = sortedCases
  } catch (error) {
    console.error('获取测试用例失败:', error)
    ElMessage.error('获取测试用例失败')
  } finally {
    loading.value = false
  }
}

// 选中项处理
const handleSelectionChange = (selection) => {
  selectedCases.value = selection
}

// 全选
const selectAllCases = () => {
  selectedCases.value = [...testCases.value]
}

// 取消全选
const deselectAllCases = () => {
  selectedCases.value = []
}



// 执行测试
const handleExecute = async () => {
  if (selectedCases.value.length === 0) {
    ElMessage.warning('请选择要执行的测试用例')
    return
  }
  
  executing.value = true
  
  try {
    // 提取测试用例ID
    const testCaseIds = selectedCases.value.map(caseItem => caseItem.id)
    
    // 发送执行请求
    const response = await axios.post('/api/execution/execute', {
      test_case_ids: testCaseIds,
      name: executionForm.value.name,
      description: executionForm.value.description
    })
    
    // 获取执行结果
    executionResult.value = response.data
    
    // 获取执行详情
    const resultsResponse = await axios.get(`/api/execution/histories/${executionResult.value.id}/results`)
    executionResults.value = resultsResponse.data
    
    // 显示结果
    resultVisible.value = true
    ElMessage.success('测试执行完成')
  } catch (error) {
    console.error('执行测试失败:', error)
    // 更友好的错误提示
    const errorMsg = error.response?.data?.message || error.message || '测试执行失败，请检查网络连接和测试用例配置后重试'
    ElMessage.error(`执行测试失败: ${errorMsg}`)
  } finally {
    executing.value = false
  }
}

// 计算通过率
const getPassRate = () => {
  if (!executionResult.value || executionResult.value.total_cases === 0) {
    return 0
  }
  return Math.round((executionResult.value.passed_cases / executionResult.value.total_cases) * 100)
}

// 进度条格式化
const progressFormat = (percentage) => {
  return `${percentage}%`
}

// 表格行样式
const tableRowClassName = ({ row, rowIndex }) => {
  if (row.status === 'failed') {
    return 'row-failed'
  }
  if (row.status === 'passed') {
    return 'row-passed'
  }
  return ''
}

// 关闭结果对话框
const handleResultClose = () => {
  resultVisible.value = false
  executionResult.value = null
  executionResults.value = null
  executionForm.value = {
    name: '',
    description: ''
  }
}

// 查看执行历史
const handleViewHistory = () => {
  // 触发菜单切换
  window.dispatchEvent(new CustomEvent('menu-select', { detail: '5' }))
  resultVisible.value = false
}

// 初始化
onMounted(() => {
  fetchTestCases()
})
</script>

<style scoped>
.test-execution-container {
  padding: 15px;
  height: 100vh;
  overflow: hidden;
  box-sizing: border-box;
}

.execution-header {
  margin-bottom: 15px;
  text-align: center;
  padding: 15px;
  background: linear-gradient(135deg, #f0f4f8 0%, #e2e8f0 100%);
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
}

.execution-header h3 {
  margin: 0 0 8px 0;
  font-size: 1.75rem;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.execution-header p {
  margin: 0;
  color: #666;
  font-size: 1rem;
  font-weight: 500;
}

.execution-content {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 15px;
  height: calc(100vh - 130px);
  overflow: hidden;
}

.execution-left, .execution-right {
  display: flex;
  flex-direction: column;
}

.execution-left :deep(.el-card),
.execution-right :deep(.el-card) {
  flex: 1;
  border-radius: 12px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  border: 1px solid #e2e8f0;
  background: #ffffff;
}

.execution-left :deep(.el-card:hover),
.execution-right :deep(.el-card:hover) {
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.15);
  transform: translateY(-2px);
}

.execution-left :deep(.el-card__header),
.execution-right :deep(.el-card__header) {
  background: #f8fafc;
  border-bottom: 1px solid #e2e8f0;
  padding: 16px 20px;
  border-radius: 12px 12px 0 0;
}

.execution-left :deep(.el-card__body),
.execution-right :deep(.el-card__body) {
  padding: 20px;
  border-radius: 0 0 12px 12px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h4 {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 700;
  color: #333;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.header-actions :deep(.el-button) {
  padding: 8px 16px;
  font-size: 0.875rem;
  border-radius: 10px;
}

.test-cases-table {
  width: 100%;
  border-radius: 12px;
  overflow: hidden;
}

.execution-left :deep(.el-table) {
  max-height: calc(100vh - 220px);
  overflow: auto;
  border-radius: 12px;
}

.execution-left :deep(.el-table__header-wrapper th) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 700;
  padding: 15px;
  border-bottom: none;
}

.execution-left :deep(.el-table__body-wrapper tr:hover) {
  background: rgba(102, 126, 234, 0.08);
  transform: translateY(-1px);
}

.execution-right :deep(.el-form) {
  margin-bottom: 15px;
}

.execution-right :deep(.el-form-item) {
  margin-bottom: 15px;
}

.execution-right :deep(.el-form-item__label) {
  font-weight: 600;
  color: #333;
  font-size: 0.9rem;
  padding-bottom: 6px;
}

.selected-case-tag {
  margin: 8px 8px 0 0;
  border-radius: 20px;
  padding: 8px 16px;
  font-weight: 600;
  font-size: 0.875rem;
  background: linear-gradient(135deg, #f0f4f8 0%, #e2e8f0 100%);
  color: #667eea;
  border: 2px solid rgba(102, 126, 234, 0.2);
  transition: all 0.3s ease;
}

.selected-case-tag:hover {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.execution-stats {
  margin: 20px 0;
  display: flex;
  gap: 20px;
  justify-content: center;
}

.execution-stats :deep(.el-statistic) {
  text-align: center;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  padding: 15px 20px;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  min-width: 150px;
}

.execution-stats :deep(.el-statistic__title) {
  color: #666;
  font-weight: 600;
  font-size: 0.875rem;
  margin-bottom: 8px;
}

.execution-stats :deep(.el-statistic__value) {
  font-size: 2rem;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.execution-stats :deep(.el-statistic__suffix) {
  font-size: 1.2rem;
  color: #667eea;
}

.execution-actions {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.execution-actions :deep(.el-button) {
  padding: 12px 35px;
  font-size: 1.125rem;
  font-weight: 700;
  border-radius: 14px;
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

/* 执行结果对话框样式 */
.result-content {
  padding: 15px 0;
  max-height: 70vh;
  overflow-y: auto;
}

.summary-card {
  margin-bottom: 20px;
  border-radius: 12px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.08);
  background: #ffffff;
  border: 1px solid #e2e8f0;
}

.summary-card :deep(.el-card__header) {
  background: #f8fafc;
  border-bottom: 1px solid #e2e8f0;
  padding: 16px 20px;
  border-radius: 12px 12px 0 0;
}

.summary-card :deep(.el-card__body) {
  padding: 20px;
  border-radius: 0 0 12px 12px;
}

.steps-container {
  margin-bottom: 30px;
}

.steps-container :deep(.el-steps) {
  margin-bottom: 30px;
}

.steps-container :deep(.el-step__title) {
  font-weight: 600;
  font-size: 0.95rem;
}

.steps-container :deep(.el-step__description) {
  font-size: 0.875rem;
  color: #666;
}

.steps-container :deep(.el-step__icon-inner) {
  font-size: 1.5rem;
}

.steps-container :deep(.el-step__icon.is-success) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: #667eea;
}

.steps-container :deep(.el-step__icon.is-success) .el-icon {
  color: white;
}

/* 确保执行完成步骤显示为成功状态 */
.steps-container :deep(.el-step.is-finish .el-step__head-inner) {
  color: white;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: #667eea;
}

.steps-container :deep(.el-step.is-finish .el-step__icon) {
  color: white;
}

.steps-container :deep(.el-step.is-finish .el-step__title) {
  color: #667eea;
  font-weight: 600;
}

.steps-container :deep(.el-step.is-finish .el-step__description) {
  color: #667eea;
}

/* 统计数据网格 */
.stats-grid-enhanced {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
  margin-bottom: 25px;
}

.stat-item {
  text-align: center;
  padding: 20px;
  background: #f8fafc;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
  border: 1px solid #e2e8f0;
}

.stat-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(102, 126, 234, 0.12);
}

.stat-item.success {
  background: #f0fff4;
  border-color: #c6f6d5;
}

.stat-item.danger {
  background: #fff5f5;
  border-color: #fed7d7;
}

.stat-item.warning {
  background: #fffaf0;
  border-color: #feebc8;
}

.stat-item.info {
  background: #ebf8ff;
  border-color: #bee3f8;
}

.stat-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.stat-icon {
  font-size: 2rem;
  color: #667eea;
  background: white;
  padding: 12px;
  border-radius: 50%;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.stat-item.success .stat-icon {
  color: #38a169;
}

.stat-item.danger .stat-icon {
  color: #e53e3e;
}

.stat-item.warning .stat-icon {
  color: #d69e2e;
}

.stat-item.info .stat-icon {
  color: #3182ce;
}

.stat-details {
  text-align: left;
}

.stat-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #666;
  margin-bottom: 5px;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: #667eea;
  line-height: 1;
}

/* 通过率容器 */
.pass-rate-container-enhanced {
  display: flex;
  justify-content: center;
  margin: 25px 0;
}

.pass-rate-card {
  text-align: center;
  padding: 30px;
  background: #f8fafc;
  border-radius: 16px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.08);
  max-width: 400px;
  width: 100%;
  border: 1px solid #e2e8f0;
}

.pass-rate-header {
  margin-bottom: 20px;
}

.pass-rate-header h4 {
  margin: 0;
  font-size: 1.125rem;
  font-weight: 700;
  color: #333;
}

.pass-rate-chart {
  margin: 0 auto 20px;
}

.progress-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 15px;
}

.progress-percentage {
  font-size: 3rem;
  font-weight: 700;
  color: #667eea;
  line-height: 1;
}

.progress-text {
  font-size: 1rem;
  color: #666;
  margin-top: 8px;
  font-weight: 600;
}

.progress-subtext {
  font-size: 0.875rem;
  color: #888;
  margin-top: 4px;
  font-weight: 500;
}

.pass-rate-footer {
  margin-top: 15px;
}

.pass-rate-desc {
  font-size: 0.95rem;
  font-weight: 600;
  color: #333;
  padding: 15px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  border: 1px solid #e2e8f0;
}

.pass-rate-excellent {
  color: #38a169;
  background: #f0fff4;
  border-color: #c6f6d5;
}

.pass-rate-good {
  color: #d69e2e;
  background: #fffaf0;
  border-color: #feebc8;
}

.pass-rate-poor {
  color: #e53e3e;
  background: #fff5f5;
  border-color: #fed7d7;
}

/* 详情部分样式 */
.details-section {
  margin-bottom: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e2e8f0;
}

.section-header h3 {
  margin: 0;
  font-size: 1.125rem;
  font-weight: 700;
  color: #667eea;
}

.section-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.details-card {
  border-radius: 12px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.08);
  background: #ffffff;
  border: 1px solid #e2e8f0;
}

.details-card :deep(.el-card__body) {
  padding: 15px;
  border-radius: 0 0 12px 12px;
}

.results-table {
  width: 100%;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.details-card :deep(.el-table) {
  border-radius: 10px;
  overflow: hidden;
}

.details-card :deep(.el-table__header-wrapper th) {
  background: #667eea;
  color: white;
  font-weight: 700;
  padding: 12px;
  border-bottom: none;
}

.details-card :deep(.el-table__body-wrapper tr:hover) {
  background: rgba(102, 126, 234, 0.05);
  transform: translateY(-1px);
  box-shadow: 0 1px 8px rgba(102, 126, 234, 0.1);
}

/* 表格行样式 */
.row-passed {
  background: rgba(102, 187, 106, 0.05);
}

.row-failed {
  background: rgba(239, 68, 68, 0.05);
}

/* 状态标签样式 */
.status-tag {
  padding: 6px 12px;
  font-weight: 600;
  font-size: 0.875rem;
  border-radius: 16px;
  transition: all 0.3s ease;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  border: 1px solid transparent;
}

.status-tag :deep(.el-icon) {
  margin-right: 4px;
}

/* 进度条样式增强 */
:deep(.el-progress-line) {
  margin: 6px 0;
}

:deep(.el-progress-bar__outer) {
  background: rgba(0, 0, 0, 0.05);
  border-radius: 6px;
}

:deep(.el-progress-bar__inner) {
  border-radius: 6px;
  transition: all 0.3s ease;
}

/* 状态码样式增强 */
.status-code {
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 16px;
  font-size: 0.875rem;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

/* 表格内容样式 */
.case-id {
  font-weight: 700;
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
  padding: 3px 10px;
  border-radius: 16px;
  font-size: 0.8125rem;
}

.case-name {
  font-weight: 600;
  color: #333;
}

.tag-icon {
  margin-right: 4px;
}

.status-code {
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 16px;
  font-size: 0.8125rem;
}

.status-code.success {
  background: rgba(102, 187, 106, 0.1);
  color: #38a169;
}

.status-code.danger {
  background: rgba(239, 68, 68, 0.1);
  color: #e53e3e;
}

/* 执行时间样式 */
.execution-time-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.execution-time-progress {
  margin: 0;
}

.execution-time-text {
  font-weight: 700;
  font-size: 0.8125rem;
  color: #333;
}

/* 错误信息样式 */
.error-message-container {
  display: flex;
  align-items: center;
  gap: 6px;
}

.error-text-wrapper {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
}

.error-icon {
  color: #e53e3e;
  font-size: 0.875rem;
}

.success-icon {
  color: #38a169;
  font-size: 0.875rem;
  margin-right: 4px;
}

.error-text {
  color: #e53e3e;
  font-weight: 600;
  text-decoration: underline;
  word-break: break-all;
  font-size: 0.8125rem;
}

.no-error {
  color: #38a169;
  font-weight: 600;
  display: flex;
  align-items: center;
  font-size: 0.8125rem;
}

.error-popover-content {
  white-space: pre-wrap;
  font-family: 'Courier New', Courier, monospace;
  font-size: 0.8125rem;
  line-height: 1.4;
  max-height: 250px;
  overflow-y: auto;
}

/* 执行时间进度条样式 */
:deep(.execution-time-progress .el-progress-bar__inner) {
  border-radius: 4px;
}

:deep(.execution-time-progress .el-progress__text) {
  display: none;
}

/* 底部操作按钮 */
.result-footer-enhanced {
  margin-top: 25px;
  display: flex;
  justify-content: center;
  gap: 15px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 12px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.08);
  border: 1px solid #e2e8f0;
}

/* 对话框关闭按钮样式 */
:deep(.el-dialog__headerbtn) {
  right: 16px;
  top: 16px;
  transform: none;
  width: 24px;
  height: 24px;
  border-radius: 4px;
  background: transparent;
  transition: all 0.2s ease;
  margin-right: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: none;
  border: none;
  box-shadow: none;
}

:deep(.el-dialog__headerbtn:hover) {
  background: rgba(255, 255, 255, 0.1);
  transform: none;
  box-shadow: none;
  border: none;
}

:deep(.el-dialog__headerbtn:active) {
  background: rgba(255, 255, 255, 0.15);
  transform: scale(0.95);
  box-shadow: none;
}

:deep(.el-dialog__headerbtn .el-icon-close) {
  color: white;
  font-size: 16px;
  font-weight: 400;
  opacity: 0.8;
  transition: opacity 0.2s ease;
}

:deep(.el-dialog__headerbtn:hover .el-icon-close) {
  opacity: 1;
}

:deep(.el-dialog__headerbtn:focus) {
  outline: none;
  background: rgba(255, 255, 255, 0.08);
}

.footer-btn {
  padding: 10px 28px;
  font-size: 0.9375rem;
  font-weight: 700;
  border-radius: 12px;
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.12);
  transition: all 0.3s ease;
  border: 1px solid transparent;
  min-width: 120px;
}

.footer-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.18);
}

.footer-btn :deep(.el-icon) {
  margin-right: 6px;
  font-size: 1rem;
}

/* 按钮类型特定样式 */
.footer-btn:deep(.el-button--primary) {
  background: #667eea;
  border-color: #667eea;
  color: white;
}

.footer-btn:deep(.el-button--primary):hover {
  background: #5a67d8;
  border-color: #5a67d8;
}

.footer-btn:deep(.el-button--success) {
  background: #38a169;
  border-color: #38a169;
  color: white;
}

.footer-btn:deep(.el-button--success):hover {
  background: #2f855a;
  border-color: #2f855a;
}

.footer-btn:deep(.el-button--default) {
  background: #e2e8f0;
  border-color: #e2e8f0;
  color: #4a5568;
}

.footer-btn:deep(.el-button--default):hover {
  background: #cbd5e0;
  border-color: #cbd5e0;
  color: #2d3748;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .execution-content {
    grid-template-columns: 1fr;
  }
  
  .execution-left :deep(.el-table) {
    height: 350px;
  }
  
  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: 15px;
  }
}

@media (max-width: 768px) {
  .execution-header {
    padding: 20px;
  }
  
  .execution-header h3 {
    font-size: 1.5rem;
  }
  
  .execution-header p {
    font-size: 0.95rem;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }
  
  .pass-rate-card {
    padding: 20px;
  }
  
  .progress-percentage {
    font-size: 2rem;
  }
  
  .result-footer {
    flex-direction: column;
    gap: 10px;
  }
  
  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}
</style>