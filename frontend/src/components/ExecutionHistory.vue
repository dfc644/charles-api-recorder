<template>
  <div class="execution-history-container">
    <div class="history-header">
      <h3>执行历史</h3>
      <p>查看和管理测试执行历史记录</p>
    </div>
    
    <div class="history-content">
      <div class="history-list">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <h4>执行记录列表</h4>
            </div>
          </template>
          
          <el-table
            v-loading="loading"
            :data="paginatedHistories"
            @row-click="handleRowClick"
            stripe
            border
            class="history-table"
          >
            <el-table-column
              prop="id"
              label="ID"
              width="80"
            />
            <el-table-column
              prop="name"
              label="执行名称"
              min-width="200"
              show-overflow-tooltip
            />
            <el-table-column
              prop="status"
              label="状态"
              width="120"
            >
              <template #default="scope">
                <el-tag
                  :type="getStatusTagType(scope.row.status)"
                  size="small"
                >
                  {{ scope.row.status }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column
              prop="total_cases"
              label="总用例数"
              width="100"
            />
            <el-table-column
              prop="passed_cases"
              label="通过"
              width="80"
              align="center"
            >
              <template #default="scope">
                <el-tag type="success" size="small">
                  {{ scope.row.passed_cases }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column
              prop="failed_cases"
              label="失败"
              width="80"
              align="center"
            >
              <template #default="scope">
                <el-tag type="danger" size="small">
                  {{ scope.row.failed_cases }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column
              prop="execution_time"
              label="执行时间(秒)"
              width="120"
            >
              <template #default="scope">
                {{ scope.row.execution_time || 0 }}s
              </template>
            </el-table-column>
            <el-table-column
              prop="created_at"
              label="执行时间"
              width="180"
              :formatter="dateFormatter"
            />
            <el-table-column
              label="操作"
              width="150"
            >
              <template #default="scope">
                <el-button
                  type="primary"
                  size="small"
                  @click.stop="handleViewDetails(scope.row)"
                >
                  <el-icon><View /></el-icon>
                  详情
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          
          <div class="pagination-container">
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :page-sizes="[5, 10, 20, 50, 100]"
              :total="executionHistories.length"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            />
          </div>
        </el-card>
      </div>
    </div>
    
    <!-- 执行详情对话框 -->
    <el-dialog
      v-model="detailVisible"
      title="执行历史详情"
      width="90%"
      :fullscreen="false"
      :close-on-click-modal="false"
      center
    >
      <div v-if="selectedHistory" class="details-content">
        <el-descriptions title="执行信息" :column="3" border>
          <el-descriptions-item label="执行ID">{{ selectedHistory.id }}</el-descriptions-item>
          <el-descriptions-item label="执行名称">{{ selectedHistory.name }}</el-descriptions-item>
          <el-descriptions-item label="执行状态">{{ selectedHistory.status }}</el-descriptions-item>
          <el-descriptions-item label="描述">{{ selectedHistory.description || '无' }}</el-descriptions-item>
          <el-descriptions-item label="总用例数">{{ selectedHistory.total_cases }}</el-descriptions-item>
          <el-descriptions-item label="通过用例数">{{ selectedHistory.passed_cases }}</el-descriptions-item>
          <el-descriptions-item label="失败用例数">{{ selectedHistory.failed_cases }}</el-descriptions-item>
          <el-descriptions-item label="跳过用例数">{{ selectedHistory.skipped_cases }}</el-descriptions-item>
          <el-descriptions-item label="执行时间">{{ selectedHistory.execution_time || 0 }}秒</el-descriptions-item>
          <el-descriptions-item label="开始时间">{{ selectedHistory.start_time ? formatDate(selectedHistory.start_time) : '无' }}</el-descriptions-item>
          <el-descriptions-item label="结束时间">{{ selectedHistory.end_time ? formatDate(selectedHistory.end_time) : '无' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(selectedHistory.created_at) }}</el-descriptions-item>
        </el-descriptions>
        
        <div class="details-stats">
          <el-statistic
            title="通过率"
            :value="getPassRate()"
            :precision="0"
          >
            <template #suffix>
              <el-icon><CircleCheck /></el-icon>
              %
            </template>
          </el-statistic>
        </div>
        
        <el-divider content-position="left">执行结果详情</el-divider>
        
        <el-table
          v-loading="loadingResults"
          :data="executionResults"
          stripe
          border
          class="results-table"
        >
          <el-table-column
            type="index"
            label="用例ID"
            width="100"
            align="center"
            :index="index => index + 1"
          />
          <el-table-column
            prop="test_case.name"
            label="用例名称"
            min-width="200"
            show-overflow-tooltip
          />
          <el-table-column
            prop="status"
            label="执行状态"
            width="120"
          >
            <template #default="scope">
              <el-tag
                :type="getStatusTagType(scope.row.status)"
                size="small"
              >
                {{ scope.row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column
            prop="actual_status_code"
            label="实际状态码"
            width="120"
          />
          <el-table-column
            prop="expected_status_code"
            label="预期状态码"
            width="120"
          />
          <el-table-column
            prop="execution_time"
            label="执行时间(ms)"
            width="120"
          />
          <el-table-column
            prop="error_message"
            label="错误信息"
            min-width="200"
            show-overflow-tooltip
          />
        </el-table>
      </div>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleExportReport">
            <el-icon><Download /></el-icon>
            导出报告
          </el-button>
          <el-button type="danger" @click="handleDeleteHistory">
            <el-icon><Delete /></el-icon>
            删除记录
          </el-button>
          <el-button type="primary" @click="detailVisible = false">
            <el-icon><Check /></el-icon>
            确定
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { View, Download, Delete, CircleCheck } from '@element-plus/icons-vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

// 状态
const executionHistories = ref([])
const selectedHistory = ref(null)
const executionResults = ref([])
const loading = ref(false)
const loadingResults = ref(false)
const detailVisible = ref(false)

// 分页
const currentPage = ref(1)
const pageSize = ref(5)

// 分页后的数据
const paginatedHistories = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return executionHistories.value.slice(start, end)
})

// 格式化日期
const dateFormatter = (row, column, cellValue) => {
  return formatDate(cellValue)
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleString()
}

// 根据状态返回标签类型
const getStatusTagType = (status) => {
  const statusTypes = {
    'pending': 'warning',
    'running': 'info',
    'completed': 'success',
    'failed': 'danger'
  }
  return statusTypes[status] || 'default'
}

// 获取执行历史列表
const fetchExecutionHistories = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/execution/histories')
    executionHistories.value = response.data
  } catch (error) {
    console.error('获取执行历史失败:', error)
    ElMessage.error('获取执行历史失败')
  } finally {
    loading.value = false
  }
}

// 获取执行结果详情
const fetchExecutionResults = async (historyId) => {
  loadingResults.value = true
  try {
    const response = await axios.get(`/api/execution/histories/${historyId}/results`)
    executionResults.value = response.data
  } catch (error) {
    console.error('获取执行结果失败:', error)
    ElMessage.error('获取执行结果失败')
  } finally {
    loadingResults.value = false
  }
}

// 点击行处理
const handleRowClick = (row) => {
  handleViewDetails(row)
}

// 查看详情
const handleViewDetails = async (row) => {
  selectedHistory.value = row
  detailVisible.value = true
  try {
    await fetchExecutionResults(row.id)
  } catch (error) {
    console.error('获取执行结果详情失败:', error)
    ElMessage.error('获取执行结果详情失败，请稍后重试')
  }
}

// 计算通过率
const getPassRate = () => {
  if (!selectedHistory.value || selectedHistory.value.total_cases === 0) {
    return 0
  }
  return Math.round((selectedHistory.value.passed_cases / selectedHistory.value.total_cases) * 100)
}

// 导出报告
const handleExportReport = () => {
  ElMessage.info('导出功能开发中...')
}

// 删除执行记录
const handleDeleteHistory = async () => {
  if (!selectedHistory.value) {
    return
  }
  
  try {
    await ElMessageBox.confirm(
      '确定要删除这个执行记录吗？此操作不可恢复。',
      '删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 这里应该调用删除API，目前先模拟
    ElMessage.success('删除成功')
    detailVisible.value = false
    selectedHistory.value = null
    executionResults.value = []
    fetchExecutionHistories()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
}

const handleCurrentChange = (current) => {
  currentPage.value = current
}

// 初始化
onMounted(() => {
  fetchExecutionHistories()
})
</script>

<style scoped>
.execution-history-container {
  padding: 20px 0;
}

.history-header {
  margin-bottom: 30px;
  text-align: center;
  padding: 30px 20px;
  background: linear-gradient(135deg, #f0f4f8 0%, #e2e8f0 100%);
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.history-header h3 {
  margin: 0 0 12px 0;
  font-size: 2rem;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.history-header p {
  margin: 0;
  color: #666;
  font-size: 1.125rem;
  font-weight: 500;
}

.history-content {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.history-list {
  width: 100%;
}

.history-list :deep(.el-card) {
  border-radius: 16px;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.1);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: none;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
}

.history-list :deep(.el-card:hover) {
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
  transform: translateY(-4px);
}

.history-list :deep(.el-card__header) {
  background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
  border-bottom: none;
  padding: 20px;
  border-radius: 16px 16px 0 0;
}

.history-list :deep(.el-card__header h4) {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 700;
  color: #333;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.history-list :deep(.el-card__body) {
  padding: 25px;
}

.history-table {
  width: 100%;
  cursor: pointer;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #f0f4f8;
}

.history-table :deep(.el-table__header-wrapper th) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 700;
  padding: 12px 15px;
  border-bottom: none;
  font-size: 0.95rem;
  height: 45px;
  line-height: 45px;
  text-align: center;
}

.history-table :deep(.el-table__body-wrapper tr) {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  height: 50px;
}

.history-table :deep(.el-table__body-wrapper tr:hover) {
  background: rgba(102, 126, 234, 0.08);
  box-shadow: 0 2px 12px rgba(102, 126, 234, 0.15);
  transform: translateY(-1px);
}

.history-table :deep(.el-table__body-wrapper td) {
  padding: 12px 15px;
  font-size: 0.95rem;
  color: #374151;
  border-bottom: 1px solid #f0f4f8;
  height: 50px;
  line-height: 50px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  text-align: left;
  font-weight: 500;
}

.history-table :deep(.el-tag) {
  border-radius: 16px;
  padding: 6px 14px;
  font-weight: 600;
  font-size: 0.875rem;
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.pagination-container {
  margin-top: 30px;
  display: flex;
  justify-content: center;
}

.pagination-container :deep(.el-pagination) {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  padding: 16px 20px;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 2px solid rgba(102, 126, 234, 0.1);
}

.pagination-container :deep(.el-pagination__total) {
  font-weight: 600;
  color: #374151;
  font-size: 0.95rem;
}

.pagination-container :deep(.el-pagination__button) {
  border-radius: 10px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 2px solid rgba(102, 126, 234, 0.2);
  background: white;
  padding: 6px 12px;
  font-weight: 600;
}

.pagination-container :deep(.el-pagination__button:hover) {
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
  border-color: #667eea;
  transform: translateY(-1px);
}

.pagination-container :deep(.el-pagination__button--active) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  font-weight: 700;
}



/* 详情内容样式 */
.details-content {
  padding: 25px 0;
}

.details-content :deep(.el-descriptions) {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin-bottom: 30px;
  border: none;
}

.details-content :deep(.el-descriptions__header) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 16px 16px 0 0;
  padding: 20px;
  font-weight: 700;
  font-size: 1.125rem;
}

.details-content :deep(.el-descriptions__body) {
  padding: 25px;
}

.details-content :deep(.el-descriptions__item) {
  padding: 12px 15px;
}

.details-content :deep(.el-descriptions__item-label) {
  background: rgba(102, 126, 234, 0.08);
  color: #667eea;
  font-weight: 600;
  border-right: 2px solid rgba(102, 126, 234, 0.2);
  border-bottom: 2px solid rgba(102, 126, 234, 0.2);
  border-radius: 10px 0 0 10px;
  font-size: 0.95rem;
  padding: 12px 18px;
}

.details-content :deep(.el-descriptions__item-content) {
  border-bottom: 2px solid rgba(102, 126, 234, 0.2);
  border-radius: 0 10px 10px 0;
  font-weight: 500;
  font-size: 0.95rem;
  padding: 12px 18px;
  background: white;
}

.details-stats {
  margin: 30px 0;
  display: flex;
  gap: 25px;
  justify-content: center;
  flex-wrap: wrap;
}

.details-stats :deep(.el-statistic) {
  text-align: center;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  padding: 30px 40px;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  min-width: 220px;
  border: 2px solid rgba(102, 126, 234, 0.1);
  transition: all 0.3s ease;
}

.details-stats :deep(.el-statistic:hover) {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.15);
  border-color: rgba(102, 126, 234, 0.3);
}

.details-stats :deep(.el-statistic__title) {
  color: #666;
  font-weight: 600;
  margin-bottom: 12px;
  font-size: 0.95rem;
}

.details-stats :deep(.el-statistic__value) {
  font-size: 3rem;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.details-stats :deep(.el-statistic__suffix) {
  font-size: 1.25rem;
  color: #667eea;
  font-weight: 600;
}

.results-table {
  margin-top: 30px;
  width: 100%;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #f0f4f8;
}

.results-table :deep(.el-table__header-wrapper th) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 700;
  padding: 16px;
  border-bottom: none;
  font-size: 0.95rem;
}

.results-table :deep(.el-table__body-wrapper tr) {
  transition: all 0.3s ease;
}

.results-table :deep(.el-table__body-wrapper tr:hover) {
  background: rgba(102, 126, 234, 0.08);
  transform: translateY(-1px);
  box-shadow: 0 2px 12px rgba(102, 126, 234, 0.15);
}

.results-table :deep(.el-table__body-wrapper td) {
  padding: 16px;
  font-size: 0.95rem;
  color: #555;
  border-bottom: 1px solid #f0f4f8;
}

/* 对话框样式 */
:deep(.el-dialog) {
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
  max-height: 90vh;
  display: flex;
  flex-direction: column;
}

:deep(.el-dialog__header) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 24px 30px;
  border-bottom: none;
  flex-shrink: 0;
}

:deep(.el-dialog__title) {
  color: white;
  font-weight: 700;
  font-size: 1.35rem;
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

:deep(.el-dialog__body) {
  padding: 30px;
  background: white;
  overflow-y: auto;
  flex: 1;
  max-height: calc(90vh - 120px);
  margin: 0;
}

:deep(.el-dialog__footer) {
  background: #f8fafc;
  padding: 20px 30px;
  border-top: 1px solid #e2e8f0;
  display: flex;
  justify-content: flex-end;
  gap: 15px;
  flex-shrink: 0;
}

.dialog-footer :deep(.el-button) {
  border-radius: 12px;
  font-weight: 600;
  padding: 12px 28px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.12);
  margin: 0;
}

.dialog-footer :deep(.el-button--primary) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: white;
}

.dialog-footer :deep(.el-button--danger) {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  border: none;
  color: white;
}

.dialog-footer :deep(.el-button:hover) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.18);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .details-content :deep(.el-descriptions) {
    /* 响应式调整列数 */
  }
}

@media (max-width: 768px) {
  .history-header {
    padding: 20px;
  }
  
  .history-header h3 {
    font-size: 1.5rem;
  }
  
  .history-header p {
    font-size: 0.95rem;
  }
  
  .history-list :deep(.el-card__body) {
    padding: 15px;
  }
  
  .details-stats {
    flex-direction: column;
    align-items: center;
    gap: 15px;
  }
  
  .details-stats :deep(.el-statistic) {
    width: 100%;
    max-width: 300px;
    padding: 20px;
  }
  
  .details-stats :deep(.el-statistic__value) {
    font-size: 2rem;
  }
  
  .details-content :deep(.el-descriptions) {
    /* 响应式调整列数 */
  }
  
  :deep(.el-dialog__body) {
    padding: 20px;
  }
  
  :deep(.el-dialog__footer) {
    padding: 15px 20px;
    flex-direction: column;
  }
  
  .dialog-footer :deep(.el-button) {
    width: 100%;
  }
}

/* 滚动条样式 */
:deep(.el-dialog__body::-webkit-scrollbar) {
  width: 8px;
}

:deep(.el-dialog__body::-webkit-scrollbar-track) {
  background: #f1f5f9;
  border-radius: 4px;
}

:deep(.el-dialog__body::-webkit-scrollbar-thumb) {
  background: #cbd5e1;
  border-radius: 4px;
  transition: all 0.3s ease;
}

:deep(.el-dialog__body::-webkit-scrollbar-thumb:hover) {
  background: #94a3b8;
}
</style>