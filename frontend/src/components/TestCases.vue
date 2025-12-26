<template>
  <div class="test-cases-container">
    <div class="test-cases-header">
      <!-- 搜索栏 -->
      <el-input
        v-model="searchKeyword"
        placeholder="搜索测试用例名称、URL或标签"
        prefix-icon="Search"
        clearable
        class="search-input"
        @input="handleSearch"
      />
      
      <!-- 方法筛选 -->
      <el-select
        v-model="filterMethod"
        placeholder="按方法筛选"
        clearable
        class="filter-select"
        @change="handleFilter"
      >
        <el-option
          v-for="method in methods"
          :key="method"
          :label="method"
          :value="method"
        />
      </el-select>
      
      <!-- 分组筛选 -->
      <el-select
        v-model="filterGroup"
        placeholder="按分组筛选"
        clearable
        class="filter-select"
        @change="handleFilter"
      >
        <el-option
          v-for="group in groups"
          :key="group"
          :label="group"
          :value="group"
        />
      </el-select>
      
      <!-- 标签筛选 -->
      <el-select
        v-model="filterTags"
        placeholder="按标签筛选"
        clearable
        multiple
        class="filter-select"
        @change="handleFilter"
      >
        <el-option
          v-for="tag in allTags"
          :key="tag"
          :label="tag"
          :value="tag"
        />
      </el-select>
      
      <!-- 批量操作按钮 -->
      <div class="header-actions">
        <el-dropdown @command="handleBatchOperation">
          <el-button type="primary">
            <el-icon><More /></el-icon>
            批量操作
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="add-tag">添加标签</el-dropdown-item>
              <el-dropdown-item command="move-group">移动分组</el-dropdown-item>
              <el-dropdown-item command="delete">删除选中项</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button type="success" @click="exportVisible = true">
          <el-icon><Download /></el-icon>
          导出
        </el-button>
      </div>
    </div>
    
    <div class="test-cases-content">
      <el-table
        v-loading="loading"
        :data="paginatedTestCases"
        @selection-change="handleSelectionChange"
        stripe
        border
        fit
        :resizable="false"
        class="test-cases-table"
      >
        <el-table-column
          type="selection"
          width="55"
          fixed="left"
        />
        <el-table-column
          label="ID"
          width="80"
          fixed="left"
          align="center"
        >
          <template #default="scope">
            {{ (currentPage - 1) * pageSize + scope.$index + 1 }}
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
          prop="group"
          label="分组"
          width="120"
          show-overflow-tooltip
        >
          <template #default="scope">
            <el-tag
              v-if="scope.row.group"
              type="info"
              size="small"
            >
              {{ scope.row.group }}
            </el-tag>
            <span v-else class="empty-text">未分组</span>
          </template>
        </el-table-column>
        
        <el-table-column
          prop="tags"
          label="标签"
          min-width="150"
          show-overflow-tooltip
        >
          <template #default="scope">
              <template v-if="scope.row.tags && scope.row.tags.length > 0">
                <el-tag
                  v-for="tag in scope.row.tags"
                  :key="tag"
                  type="primary"
                  size="small"
                  class="tag-item"
                >
                  {{ tag }}
                </el-tag>
              </template>
              <span v-else class="empty-text">无标签</span>
            </template>
        </el-table-column>
        <el-table-column
          prop="url"
          label="URL"
          min-width="250"
          show-overflow-tooltip
        />
        <el-table-column
          prop="expected_status_code"
          label="预期状态码"
          width="120"
        />
        <el-table-column
          prop="created_at"
          label="创建时间"
          width="180"
          :formatter="dateFormatter"
        />
        <el-table-column
          label="操作"
          width="110"
          fixed="right"
          align="center"
        >
          <template #default="scope">
            <div style="display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 5px 0;">
              <el-button
                type="primary"
                size="small"
                @click="handleViewDetail(scope.row)"
                style="
                  width: 90px;
                  border-radius: 12px;
                  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                  border: none;
                  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
                  transition: all 0.3s ease;
                  font-weight: 600;
                "
                :hover="{ transform: 'translateY(-1px)', boxShadow: '0 4px 12px rgba(102, 126, 234, 0.4)' }"
              >
                <el-icon><View /></el-icon>
                详情
              </el-button>
              <el-button
                type="danger"
                size="small"
                @click="handleDelete(scope.row.id)"
                style="
                  width: 90px;
                  border-radius: 12px;
                  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
                  border: none;
                  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
                  transition: all 0.3s ease;
                  font-weight: 600;
                "
                :hover="{ transform: 'translateY(-1px)', boxShadow: '0 4px 12px rgba(239, 68, 68, 0.4)' }"
              >
                <el-icon><Delete /></el-icon>
                删除
              </el-button>
            </div>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[5, 10, 20, 50, 100]"
          :total="filteredTestCases.length"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>
    
    <!-- 测试用例详情/编辑对话框 -->
    <el-dialog
      v-model="detailVisible"
      :title="isEditing ? '编辑测试用例' : '测试用例详情'"
      width="70%"
      height="80vh"
      :before-close="handleDetailClose"
      :modal-append-to-body="false"
      :append-to-body="true"
      center
    >
      <div v-if="selectedTestCase" class="detail-content" style="max-height: calc(80vh - 120px); overflow-y: auto; padding-right: 10px;">
        <el-form
          v-if="isEditing"
          ref="editFormRef"
          :model="editForm"
          :rules="editRules"
          label-position="top"
          label-width="100px"
        >
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="名称" prop="name">
                <el-input v-model="editForm.name" placeholder="请输入测试用例名称" />
              </el-form-item>
            </el-col>
            <el-col :span="6">
              <el-form-item label="方法" prop="method">
                <el-select v-model="editForm.method" placeholder="请选择HTTP方法">
                  <el-option label="GET" value="GET" />
                  <el-option label="POST" value="POST" />
                  <el-option label="PUT" value="PUT" />
                  <el-option label="PATCH" value="PATCH" />
                  <el-option label="DELETE" value="DELETE" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="6">
              <el-form-item label="预期状态码" prop="expected_status_code">
                <el-input-number v-model="editForm.expected_status_code" :min="100" :max="599" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-form-item label="URL" prop="url">
            <el-input v-model="editForm.url" placeholder="请输入请求URL" />
          </el-form-item>
          
          <el-form-item label="请求头" prop="headers">
            <el-input
              v-model="editForm.headers"
              type="textarea"
              placeholder="请输入请求头JSON格式"
              :rows="4"
            />
          </el-form-item>
          
          <el-form-item label="请求体" prop="body">
            <el-input
              v-model="editForm.body"
              type="textarea"
              placeholder="请输入请求体JSON格式"
              :rows="6"
            />
          </el-form-item>
        </el-form>
        
        <!-- Python测试用例预览 -->
        <div v-if="isEditing" class="python-preview-section" style="margin-top: 20px;">
          <h4 style="margin-bottom: 15px; color: #667eea; font-weight: 600;">Python测试用例预览</h4>
          <el-card shadow="hover" style="margin-bottom: 0;">
            <pre style="margin: 0; padding: 15px; max-height: 300px; overflow-y: auto; background-color: #f8f9fa; color: #333;"><code>{{ generatePreviewPythonTestCase() }}</code></pre>
          </el-card>
          <div style="margin-top: 10px; text-align: right;">
            <el-button type="primary" size="small" @click="copyPythonTestCase">
              <el-icon><CopyDocument /></el-icon>
              复制代码
            </el-button>
          </div>
        </div>
        
        <template v-else>
          <el-descriptions title="基本信息" :column="2" border>
            <el-descriptions-item label="ID">{{ selectedTestCase.id }}</el-descriptions-item>
            <el-descriptions-item label="名称">{{ selectedTestCase.name }}</el-descriptions-item>
            <el-descriptions-item label="方法">{{ selectedTestCase.method }}</el-descriptions-item>
            <el-descriptions-item label="预期状态码">{{ selectedTestCase.expected_status_code }}</el-descriptions-item>
            <el-descriptions-item label="URL" :span="2">{{ selectedTestCase.url }}</el-descriptions-item>
            <el-descriptions-item label="创建时间" :span="2">{{ selectedTestCase.created_at }}</el-descriptions-item>
          </el-descriptions>
          
          <div class="detail-section" style="margin-top: 20px;">
            <h4 style="margin-bottom: 10px;">请求头</h4>
            <el-card shadow="hover" class="code-card" style="margin-bottom: 0;">
              <pre style="margin: 0; padding: 15px; max-height: 200px; overflow-y: auto;"><code>{{ formatJson(selectedTestCase.headers) }}</code></pre>
            </el-card>
          </div>
          
          <div v-if="selectedTestCase.body" class="detail-section" style="margin-top: 15px;">
            <h4 style="margin-bottom: 10px;">请求体</h4>
            <el-card shadow="hover" class="code-card" style="margin-bottom: 0;">
              <pre style="margin: 0; padding: 15px; max-height: 200px; overflow-y: auto;"><code>{{ formatJson(selectedTestCase.body) }}</code></pre>
            </el-card>
          </div>
          
          <!-- Python测试用例 -->
          <div class="detail-section" style="margin-top: 15px;">
            <h4 style="margin-bottom: 10px;">Python测试用例</h4>
            <el-card shadow="hover" class="code-card" style="margin-bottom: 0;">
              <pre style="margin: 0; padding: 15px; max-height: 300px; overflow-y: auto; background-color: #f8f9fa; color: #333;"><code>{{ generateSinglePythonTestCase(selectedTestCase) }}</code></pre>
            </el-card>
          </div>
        </template>
      </div>
      
      <template #footer>
        <span class="dialog-footer">
          <template v-if="isEditing">
            <el-button @click="handleCancelEdit">取消</el-button>
            <el-button type="primary" @click="handleSaveEdit" :loading="saving">保存</el-button>
          </template>
          <template v-else>
            <el-button @click="handleDetailClose">取消</el-button>
            <el-button type="primary" @click="handleEdit">编辑</el-button>
          </template>
        </span>
      </template>
    </el-dialog>
    
    <!-- 导出对话框 -->
    <el-dialog
      v-model="exportVisible"
      title="导出测试用例"
      width="50%"
    >
      <el-form :model="exportForm" label-position="top">
        <el-form-item label="导出范围">
          <el-radio-group v-model="exportForm.range">
            <el-radio label="all">全部测试用例</el-radio>
            <el-radio label="selected">已选择测试用例</el-radio>
            <el-radio label="filtered">当前筛选结果</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <el-form-item label="导出格式">
          <el-select v-model="exportForm.format" placeholder="请选择导出格式">
            <el-option label="Python测试用例" value="python" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="exportVisible = false">取消</el-button>
          <el-button type="primary" @click="handleExport" :loading="exporting">导出</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { Search, Delete, View, More, ArrowDown, CopyDocument } from '@element-plus/icons-vue'
import api from '../api/client'
import { ElMessage, ElMessageBox } from 'element-plus'

// 状态
const testCases = ref([])
const filteredTestCases = ref([])
const selectedCases = ref([])
const searchKeyword = ref('')
const filterMethod = ref('')
const filterGroup = ref('')
const filterTags = ref([])
const loading = ref(false)
const uploading = ref(false)
const resultVisible = ref(false)
const result = ref({})
const detailVisible = ref(false)
const selectedTestCase = ref(null)

// 编辑相关状态
const isEditing = ref(false)
const saving = ref(false)
const editFormRef = ref(null)
const editForm = ref({
  id: null,
  name: '',
  method: 'GET',
  url: '',
  headers: '{}',
  body: '',
  expected_status_code: 200
})

// 验证JSON格式
const validateJson = (rule, value, callback) => {
  if (!value) {
    callback()
    return
  }
  try {
    JSON.parse(value)
    callback()
  } catch (error) {
    callback(new Error('JSON格式不正确'))
  }
}

// 编辑表单验证规则
const editRules = {
  name: [{ required: true, message: '请输入测试用例名称', trigger: 'blur' }],
  method: [{ required: true, message: '请选择HTTP方法', trigger: 'change' }],
  url: [{ required: true, message: '请输入请求URL', trigger: 'blur' }],
  expected_status_code: [{ required: true, message: '请输入预期状态码', trigger: 'blur' }],
  headers: [{ validator: validateJson, trigger: 'blur' }],
  body: [{ validator: validateJson, trigger: 'blur' }]
}

// 导出相关状态
const exportVisible = ref(false)
const exporting = ref(false)
const exportForm = ref({
  range: 'all',
  format: 'python'
})

// 分页
const currentPage = ref(1)
const pageSize = ref(5)

// 分页后的数据
const paginatedTestCases = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredTestCases.value.slice(start, end)
})

// 支持的HTTP方法
const methods = ref(['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS'])

// 提取所有分组
const groups = computed(() => {
  const groupSet = new Set()
  testCases.value.forEach(caseItem => {
    if (caseItem.group) {
      groupSet.add(caseItem.group)
    }
  })
  return Array.from(groupSet)
})

// 提取所有标签
const allTags = computed(() => {
  const tagSet = new Set()
  testCases.value.forEach(caseItem => {
    if (caseItem.tags && Array.isArray(caseItem.tags)) {
      caseItem.tags.forEach(tag => {
        tagSet.add(tag)
      })
    }
  })
  return Array.from(tagSet)
})

// 格式化日期
const dateFormatter = (row, column, cellValue) => {
  // 优先显示更新时间，如果没有更新时间则显示创建时间
  const dateToShow = row.updated_at || cellValue;
  return new Date(dateToShow).toLocaleString()
}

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

// 格式化JSON（兼容后端返回对象/字符串）
const formatJson = (value) => {
  if (value === null || value === undefined) return ''
  if (typeof value === 'object') {
    try {
      return JSON.stringify(value, null, 2)
    } catch (e) {
      return String(value)
    }
  }
  if (typeof value === 'string') {
    try {
      const obj = JSON.parse(value)
      return JSON.stringify(obj, null, 2)
    } catch (e) {
      return value
    }
  }
  return String(value)
}

// 获取测试用例列表
const fetchTestCases = async () => {
  loading.value = true
  try {
    const response = await api.get('/api/test-cases')
    // 按创建时间倒序排序，新创建的用例显示在前面
    const sortedCases = response.data.sort((a, b) => {
      const dateA = new Date(a.created_at)
      const dateB = new Date(b.created_at)
      return dateB - dateA
    })
    testCases.value = sortedCases
    filteredTestCases.value = [...testCases.value]
  } catch (error) {
    ElMessage.error(error.userMessage || '获取测试用例失败')
  } finally {
    loading.value = false
  }
}

// 搜索和筛选
const handleSearch = () => {
  applyFilters()
}

const handleFilter = () => {
  applyFilters()
}

const applyFilters = () => {
  let filtered = [...testCases.value]
  
  // 关键词搜索
  if (searchKeyword.value) {
    const keyword = searchKeyword.value.toLowerCase()
    filtered = filtered.filter(caseItem => 
      caseItem.name.toLowerCase().includes(keyword) || 
      caseItem.url.toLowerCase().includes(keyword) ||
      (caseItem.tags && Array.isArray(caseItem.tags) && caseItem.tags.some(tag => tag.toLowerCase().includes(keyword)))
    )
  }
  
  // 方法筛选
  if (filterMethod.value) {
    filtered = filtered.filter(caseItem => caseItem.method === filterMethod.value)
  }
  
  // 分组筛选
  if (filterGroup.value) {
    filtered = filtered.filter(caseItem => caseItem.group === filterGroup.value)
  }
  
  // 标签筛选
  if (filterTags.value && filterTags.value.length > 0) {
    filtered = filtered.filter(caseItem => {
      if (!caseItem.tags || !Array.isArray(caseItem.tags)) {
        return false
      }
      return filterTags.value.every(tag => caseItem.tags.includes(tag))
    })
  }
  
  filteredTestCases.value = filtered
  // 重置分页
  currentPage.value = 1
}

// 批量操作处理
const handleBatchOperation = (command) => {
  if (selectedCases.value.length === 0) {
    ElMessage.warning('请先选择要操作的测试用例')
    return
  }
  
  switch (command) {
    case 'add-tag':
      handleAddTag()
      break
    case 'move-group':
      handleMoveGroup()
      break
    case 'delete':
      handleDeleteSelected()
      break
    default:
      break
  }
}

// 添加标签
const handleAddTag = () => {
  // 模拟添加标签功能
  ElMessage.success('已为 ' + selectedCases.value.length + ' 个测试用例添加标签')
}

// 移动分组
const handleMoveGroup = () => {
  // 模拟移动分组功能
  ElMessage.success('已将 ' + selectedCases.value.length + ' 个测试用例移动到新分组')
}

// 分页处理
const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
}

const handleCurrentChange = (current) => {
  currentPage.value = current
}

// 选中项处理
const handleSelectionChange = (selection) => {
  selectedCases.value = selection
}

// 删除测试用例
const handleDelete = async (caseId) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个测试用例吗？此操作不可恢复。',
      '删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await api.delete('/api/test-cases/' + caseId)
    ElMessage.success('删除成功')
    fetchTestCases() // 重新获取列表
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.userMessage || '删除失败')
    }
  }
}

// 批量删除
const handleDeleteSelected = async () => {
  if (selectedCases.value.length === 0) {
    return
  }
  
  try {
    await ElMessageBox.confirm(
      '确定要删除选中的 ' + selectedCases.value.length + ' 个测试用例吗？此操作不可恢复。',
      '批量删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 逐个删除（可以优化为批量API）
    for (const caseItem of selectedCases.value) {
      await api.delete('/api/test-cases/' + caseItem.id)
    }
    
    ElMessage.success('批量删除成功')
    fetchTestCases() // 重新获取列表
    selectedCases.value = [] // 清空选中
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量删除失败:', error)
      ElMessage.error('批量删除失败')
    }
  }
}

// 查看详情
const handleViewDetail = (testCase) => {
  selectedTestCase.value = testCase
  // 初始化编辑表单
  initEditForm(testCase)
  isEditing.value = false
  detailVisible.value = true
}

// 关闭详情对话框
const handleDetailClose = () => {
  selectedTestCase.value = null
  detailVisible.value = false
  isEditing.value = false
}

// 初始化编辑表单
const initEditForm = (testCase) => {
  editForm.value = {
    id: testCase.id,
    name: testCase.name,
    method: testCase.method,
    url: testCase.url,
    headers: typeof testCase.headers === 'string' ? testCase.headers : JSON.stringify(testCase.headers, null, 2),
    body: typeof testCase.body === 'string' ? testCase.body : JSON.stringify(testCase.body, null, 2),
    expected_status_code: testCase.expected_status_code
  }
}

// 开始编辑
const handleEdit = () => {
  isEditing.value = true
}

// 取消编辑
const handleCancelEdit = () => {
  isEditing.value = false
  // 重新初始化表单
  initEditForm(selectedTestCase.value)
}

// 保存编辑
const handleSaveEdit = async () => {
  if (!editFormRef.value) return
  
  try {
    await editFormRef.value.validate()
    saving.value = true
    
    // 解析 headers 和 body 字符串为对象
    let headers = null
    let body = null
    
    try {
      headers = editForm.value.headers ? JSON.parse(editForm.value.headers) : null
    } catch (e) {
      headers = editForm.value.headers
    }
    
    try {
      body = editForm.value.body ? JSON.parse(editForm.value.body) : null
    } catch (e) {
      body = editForm.value.body
    }
    
    // 发送更新请求
    const response = await api.put('/api/test-cases/' + editForm.value.id, {
      name: editForm.value.name,
      method: editForm.value.method,
      url: editForm.value.url,
      headers: headers,
      body: body,
      expected_status_code: editForm.value.expected_status_code
    })
    
    // 更新列表中的数据
    const index = testCases.value.findIndex(item => item.id === editForm.value.id)
    if (index > -1) {
      testCases.value[index] = response.data
      // 更新筛选后的列表
      applyFilters()
    }
    
    ElMessage.success('测试用例更新成功')
    isEditing.value = false
    // 更新选中的测试用例
    selectedTestCase.value = response.data
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.userMessage || '更新测试用例失败')
    }
  } finally {
    saving.value = false
  }
}

// 处理导出
const handleExport = async () => {
  try {
    exporting.value = true
    let exportData = []
    
    // 根据选择的范围准备导出数据
    switch (exportForm.value.range) {
      case 'all':
        exportData = [...testCases.value]
        break
      case 'selected':
        exportData = [...selectedCases.value]
        break
      case 'filtered':
        exportData = [...filteredTestCases.value]
        break
      default:
        exportData = [...testCases.value]
    }
    
    // 生成导出内容
    let content = ''
    let filename = 'test-cases-' + new Date().toISOString().slice(0, 10)
    
    // 生成Python测试用例
    content = generatePythonTestCases(exportData)
    filename = filename + '.py'
    
    // 创建下载链接
    const blob = new Blob([content], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
    
    ElMessage.success('测试用例导出成功')
    exportVisible.value = false
  } catch (error) {
    console.error('导出测试用例失败:', error)
    ElMessage.error('导出测试用例失败')
  } finally {
    exporting.value = false
  }
}

// 生成单个Python测试用例
const generateSinglePythonTestCase = (testCase) => {
  let pythonCode = 'import requests\n\n';
  
  // 生成测试函数名
  const funcName = 'test_case_' + testCase.id;
  
  // 解析headers和body
  let headers = {};
  let body = null;
  
  try {
    headers = typeof testCase.headers === 'string' ? JSON.parse(testCase.headers) : testCase.headers;
  } catch (e) {
    headers = {};
  }
  
  try {
    body = typeof testCase.body === 'string' ? JSON.parse(testCase.body) : testCase.body;
  } catch (e) {
    body = testCase.body;
  }
  
  // 生成测试函数
  pythonCode += 'def ' + funcName + '():\n';
  pythonCode += '    """\n';
  pythonCode += '    ' + testCase.name + '\n';
  pythonCode += '    Method: ' + testCase.method + '\n';
  pythonCode += '    URL: ' + testCase.url + '\n';
  pythonCode += '    Expected Status Code: ' + testCase.expected_status_code + '\n';
  pythonCode += '    """\n';
  
  pythonCode += '    url = "' + testCase.url + '"\n';
  pythonCode += '    method = "' + testCase.method + '"\n';
  pythonCode += '    expected_status = ' + testCase.expected_status_code + '\n';
  pythonCode += '    \n';
  
  // 添加headers
  if (headers && Object.keys(headers).length > 0) {
    pythonCode += '    headers = ' + JSON.stringify(headers, null, 4) + '\n';
    pythonCode += '    \n';
  } else {
    pythonCode += '    headers = {}\n';
    pythonCode += '    \n';
  }
  
  // 添加body
  if (body) {
    if (typeof body === 'object') {
      pythonCode += '    body = ' + JSON.stringify(body, null, 4) + '\n';
      pythonCode += '    \n';
    } else {
      pythonCode += '    body = "' + body + '"\n';
      pythonCode += '    \n';
    }
  }
  
  // 生成请求代码
  pythonCode += '    # 发送请求\n';
  pythonCode += '    response = requests.request(\n';
  pythonCode += '        method=method,\n';
  pythonCode += '        url=url,\n';
  pythonCode += '        headers=headers,\n';
  
  if (body) {
    if (typeof body === 'object') {
      pythonCode += '        json=body,\n';
    } else {
      pythonCode += '        data=body,\n';
    }
  }
  
  pythonCode += '        timeout=30\n';
  pythonCode += '    )\n';
  pythonCode += '    \n';
  
  // 生成断言
  pythonCode += '    # 验证状态码\n';
  pythonCode += '    assert response.status_code == expected_status, \\n';
  pythonCode += '        "Expected status " + str(expected_status) + ", got " + str(response.status_code)\n';
  pythonCode += '    \n';
  
  // 生成响应处理
  pythonCode += '    # 打印响应信息\n';
  pythonCode += '    print("Test " + funcName + " passed!")\n';
  pythonCode += '    print("Status Code: " + str(response.status_code))\n';
  pythonCode += '    print("Response Time: " + str(round(response.elapsed.total_seconds(), 2)) + "s")\n';
  pythonCode += '    print("=" * 50)\n';
  
  return pythonCode;
}

// 生成多个Python测试用例
const generatePythonTestCases = (testCases) => {
  let pythonCode = 'import requests\n\n# Charles API Recorder 生成的测试用例\n\n';

  testCases.forEach((testCase, index) => {
    // 生成测试函数名
    const funcName = 'test_case_' + (testCase.id || index + 1);
    
    // 解析headers和body
    let headers = {};
    let body = null;
    
    try {
      headers = typeof testCase.headers === 'string' ? JSON.parse(testCase.headers) : testCase.headers;
    } catch (e) {
      headers = {};
    }
    
    try {
      body = typeof testCase.body === 'string' ? JSON.parse(testCase.body) : testCase.body;
    } catch (e) {
      body = testCase.body;
    }
    
    // 生成测试函数
    pythonCode += 'def ' + funcName + '():\n';
    pythonCode += '    """\n';
    pythonCode += '    ' + testCase.name + '\n';
    pythonCode += '    Method: ' + testCase.method + '\n';
    pythonCode += '    URL: ' + testCase.url + '\n';
    pythonCode += '    Expected Status Code: ' + testCase.expected_status_code + '\n';
    pythonCode += '    """\n';
    
    pythonCode += '    url = "' + testCase.url + '"\n';
    pythonCode += '    method = "' + testCase.method + '"\n';
    pythonCode += '    expected_status = ' + testCase.expected_status_code + '\n';
    pythonCode += '    \n';
    
    // 添加headers
    if (headers && Object.keys(headers).length > 0) {
      pythonCode += '    headers = ' + JSON.stringify(headers, null, 4) + '\n';
      pythonCode += '    \n';
    } else {
      pythonCode += '    headers = {}\n';
      pythonCode += '    \n';
    }
    
    // 添加body
    if (body) {
      if (typeof body === 'object') {
        pythonCode += '    body = ' + JSON.stringify(body, null, 4) + '\n';
        pythonCode += '    \n';
      } else {
        pythonCode += '    body = "' + body + '"\n';
        pythonCode += '    \n';
      }
    }
    
    // 生成请求代码
    pythonCode += '    # 发送请求\n';
    pythonCode += '    response = requests.request(\n';
    pythonCode += '        method=method,\n';
    pythonCode += '        url=url,\n';
    pythonCode += '        headers=headers,\n';
    
    if (body) {
      if (typeof body === 'object') {
        pythonCode += '        json=body,\n';
      } else {
        pythonCode += '        data=body,\n';
      }
    }
    
    pythonCode += '        timeout=30\n';
    pythonCode += '    )\n';
    pythonCode += '    \n';
    
    // 生成断言
    pythonCode += '    # 验证状态码\n';
    pythonCode += '    assert response.status_code == expected_status, \\n';
    pythonCode += '        "Expected status " + str(expected_status) + ", got " + str(response.status_code)\n';
    pythonCode += '    \n';
    
    // 生成响应处理
    pythonCode += '    # 打印响应信息\n';
    pythonCode += '    print("Test " + funcName + " passed!")\n';
    pythonCode += '    print("Status Code: " + str(response.status_code))\n';
    pythonCode += '    print("Response Time: " + str(round(response.elapsed.total_seconds(), 2)) + "s")\n';
    pythonCode += '    print("=" * 50)\n';
    pythonCode += '    \n';
  });
  
  // 生成主函数
  pythonCode += 'if __name__ == "__main__":\n';
  pythonCode += '    print("Running API Test Cases...\n")\n';
  pythonCode += '    \n';
  
  testCases.forEach((testCase, index) => {
    const funcName = 'test_case_' + (testCase.id || index + 1);
    pythonCode += '    ' + funcName + '()\n';
    pythonCode += '    \n';
  });
  
  pythonCode += '    print("All tests completed!")\n';
  
  return pythonCode;
}

// 生成预览Python测试用例
const generatePreviewPythonTestCase = () => {
  if (!editForm.value) return '';
  
  let pythonCode = 'import requests\n\n';
  
  // 生成测试函数名
  const funcName = 'test_case_' + (editForm.value.id || 'preview');
  
  // 解析headers和body
  let headers = {};
  let body = null;
  
  try {
    headers = editForm.value.headers ? JSON.parse(editForm.value.headers) : {};
  } catch (e) {
    headers = {};
  }
  
  try {
    body = editForm.value.body ? JSON.parse(editForm.value.body) : null;
  } catch (e) {
    body = editForm.value.body;
  }
  
  // 生成测试函数
  pythonCode += 'def ' + funcName + '():\n';
  pythonCode += '    """\n';
  pythonCode += '    ' + editForm.value.name + '\n';
  pythonCode += '    Method: ' + editForm.value.method + '\n';
  pythonCode += '    URL: ' + editForm.value.url + '\n';
  pythonCode += '    Expected Status Code: ' + editForm.value.expected_status_code + '\n';
  pythonCode += '    """\n';
  
  pythonCode += '    url = "' + editForm.value.url + '"\n';
  pythonCode += '    method = "' + editForm.value.method + '"\n';
  pythonCode += '    expected_status = ' + editForm.value.expected_status_code + '\n';
  pythonCode += '    \n';
  
  // 添加headers
  if (headers && Object.keys(headers).length > 0) {
    pythonCode += '    headers = ' + JSON.stringify(headers, null, 4) + '\n';
    pythonCode += '    \n';
  } else {
    pythonCode += '    headers = {}\n';
    pythonCode += '    \n';
  }
  
  // 添加body
  if (body) {
    if (typeof body === 'object') {
      pythonCode += '    body = ' + JSON.stringify(body, null, 4) + '\n';
      pythonCode += '    \n';
    } else {
      pythonCode += '    body = "' + body + '"\n';
      pythonCode += '    \n';
    }
  }
  
  // 生成请求代码
  pythonCode += '    # 发送请求\n';
  pythonCode += '    response = requests.request(\n';
  pythonCode += '        method=method,\n';
  pythonCode += '        url=url,\n';
  pythonCode += '        headers=headers,\n';
  
  if (body) {
    if (typeof body === 'object') {
      pythonCode += '        json=body,\n';
    } else {
      pythonCode += '        data=body,\n';
    }
  }
  
  pythonCode += '        timeout=30\n';
  pythonCode += '    )\n';
  pythonCode += '    \n';
  
  // 生成断言
  pythonCode += '    # 验证状态码\n';
  pythonCode += '    assert response.status_code == expected_status, \\n';
  pythonCode += '        "Expected status " + str(expected_status) + ", got " + str(response.status_code)\n';
  pythonCode += '    \n';
  
  // 生成响应处理
  pythonCode += '    # 打印响应信息\n';
  pythonCode += '    print("Test " + funcName + " passed!")\n';
  pythonCode += '    print("Status Code: " + str(response.status_code))\n';
  pythonCode += '    print("Response Time: " + str(round(response.elapsed.total_seconds(), 2)) + "s")\n';
  pythonCode += '    print("=" * 50)\n';
  
  return pythonCode;
}

// 复制Python测试用例
const copyPythonTestCase = () => {
  const code = generatePreviewPythonTestCase();
  if (!code) {
    ElMessage.warning('没有可复制的Python测试用例');
    return;
  }
  
  // 复制到剪贴板
  navigator.clipboard.writeText(code).then(() => {
    ElMessage.success('Python测试用例已复制到剪贴板');
  }).catch(err => {
    console.error('复制失败:', err);
    ElMessage.error('复制失败，请手动复制');
  });
}

// 重置
const handleReset = () => {
  searchKeyword.value = ''
  filterMethod.value = ''
  applyFilters()
}

// 初始化
onMounted(() => {
  fetchTestCases()
})
</script>

<style scoped>
.test-cases-container {
  padding: 20px;
  overflow: hidden;
  box-sizing: border-box;
}

/* 头部搜索和筛选区域 */
.test-cases-header {
  display: flex;
  gap: 20px;
  align-items: center;
  justify-content: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  padding: 25px;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 2px solid rgba(102, 126, 234, 0.1);
}

.search-input {
  width: 350px;
}

.filter-select {
  width: 180px;
}

.test-cases-header :deep(.el-input__wrapper) {
  border-radius: 14px;
  border: 2px solid rgba(102, 126, 234, 0.2);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  background: white;
  height: 50px;
}

.test-cases-header :deep(.el-input__wrapper:focus-within) {
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.3);
  border-color: #667eea;
  transform: translateY(-1px);
}

.test-cases-header :deep(.el-input__inner) {
  font-size: 1rem;
  color: #333;
}

.test-cases-header :deep(.el-select__wrapper) {
  border-radius: 14px;
  border: 2px solid rgba(102, 126, 234, 0.2);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  background: white;
  height: 50px;
}

.test-cases-header :deep(.el-select__wrapper:focus-within) {
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.3);
  border-color: #667eea;
  transform: translateY(-1px);
}

.header-actions {
  margin-left: auto;
  display: flex;
  gap: 12px;
}

.header-actions :deep(.el-button--danger) {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  border: none;
  border-radius: 14px;
  padding: 12px 30px;
  font-weight: 600;
  font-size: 1rem;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.header-actions :deep(.el-button--danger:hover) {
  background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(239, 68, 68, 0.4);
}

/* 测试用例内容区域 */
.test-cases-content {
  margin-top: 20px;
  overflow: hidden;
}

/* 表格样式 */
.test-cases-table {
  width: 100%;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(102, 126, 234, 0.1);
  transition: all 0.3s ease;
}

.test-cases-content :deep(.el-table) {
  border-radius: 12px;
  overflow: auto;
  max-height: calc(100vh - 300px);
}

.test-cases-content :deep(.el-table__header-wrapper th) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 700;
  border-bottom: none;
  padding: 12px 15px;
  font-size: 0.95rem;
  height: 45px;
  line-height: 45px;
  text-align: center;
}

.test-cases-content :deep(.el-table__body-wrapper tr) {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  height: 50px;
}

.test-cases-content :deep(.el-table__body-wrapper tr:hover) {
  background: rgba(102, 126, 234, 0.08);
  box-shadow: 0 2px 12px rgba(102, 126, 234, 0.15);
  transform: translateY(-1px);
}

.test-cases-content :deep(.el-table__body-wrapper td) {
  padding: 12px 15px;
  border-bottom: 1px solid #f0f4f8;
  font-size: 0.95rem;
  color: #374151;
  height: 50px;
  line-height: 50px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  text-align: left;
  font-weight: 500;
}

/* 操作列按钮容器 */
.test-cases-content :deep(.el-table__body-wrapper td:last-child) {
  text-align: center;
}

/* 操作列按钮 */
.test-cases-content :deep(.el-table__body-wrapper td:last-child .el-button) {
  margin-right: 5px;
  vertical-align: middle;
}

/* 标签样式 */
.test-cases-content :deep(.el-tag) {
  border-radius: 16px;
  padding: 6px 14px;
  font-weight: 600;
  font-size: 0.875rem;
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-right: 8px;
}

/* 标签项样式 */
.tag-item {
  margin-right: 6px;
  margin-bottom: 6px;
  display: inline-block;
}

/* 空文本样式 */
.empty-text {
  color: #909399;
  font-size: 0.875rem;
  font-style: italic;
}

/* 批量操作按钮样式 */
.header-actions :deep(.el-dropdown .el-button) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 14px;
  padding: 12px 20px;
  font-weight: 600;
  box-shadow: 0 4px 16px rgba(102, 126, 234, 0.3);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.header-actions :deep(.el-dropdown .el-button:hover) {
  background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

/* 筛选选择器样式 */
.test-cases-header :deep(.el-select) {
  width: 160px;
}

/* 搜索输入框样式 */
.test-cases-header :deep(.el-input) {
  width: 350px;
}

/* 操作按钮样式 */
.test-cases-content :deep(.el-button) {
  border-radius: 10px;
  padding: 6px 14px;
  font-size: 0.875rem;
  font-weight: 600;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  margin-right: 8px;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.12);
  vertical-align: middle;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.test-cases-content :deep(.el-button--primary) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: white;
}

.test-cases-content :deep(.el-button--danger) {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  border: none;
  color: white;
}

.test-cases-content :deep(.el-button:hover) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* 分页样式 */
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

.pagination-container :deep(.el-select__wrapper) {
  border-radius: 10px;
  border: 2px solid rgba(102, 126, 234, 0.2);
}

.pagination-container :deep(.el-pagination__sizes .el-input .el-input__wrapper),
.pagination-container :deep(.el-pagination__jump .el-input .el-input__wrapper) {
  border-radius: 10px;
  border: 2px solid rgba(102, 126, 234, 0.2);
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

/* 详情对话框样式 */
.detail-content {
  padding: 25px 0;
}

.detail-section {
  margin-top: 30px;
}

.detail-section h4 {
  margin: 0 0 18px 0;
  font-size: 1.35rem;
  font-weight: 700;
  color: #333;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.code-card {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: none;
  transition: all 0.3s ease;
}

.code-card:hover {
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.code-card pre {
  margin: 0;
  padding: 25px;
  overflow-x: auto;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 1rem;
  line-height: 1.7;
  background: rgba(0, 0, 0, 0.02);
  border-radius: 12px;
  color: #334155;
  font-weight: 500;
}

/* 描述列表样式 */
.detail-content :deep(.el-descriptions) {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 16px;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.1);
  border: none;
  margin-bottom: 25px;
}

.detail-content :deep(.el-descriptions__header) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 16px 16px 0 0;
  padding: 20px 25px;
  font-weight: 700;
  font-size: 1.125rem;
}

.detail-content :deep(.el-descriptions__body) {
  padding: 25px;
}

.detail-content :deep(.el-descriptions__table) {
  border-collapse: separate;
  border-spacing: 0;
}

.detail-content :deep(.el-descriptions__item) {
  padding: 15px;
}

.detail-content :deep(.el-descriptions__item-label) {
  background: rgba(102, 126, 234, 0.08);
  color: #667eea;
  font-weight: 600;
  border-right: 2px solid rgba(102, 126, 234, 0.2);
  border-bottom: 2px solid rgba(102, 126, 234, 0.2);
  border-radius: 10px 0 0 10px;
  padding: 15px 20px;
  font-size: 0.95rem;
}

.detail-content :deep(.el-descriptions__item-content) {
  border-bottom: 2px solid rgba(102, 126, 234, 0.2);
  border-radius: 0 10px 10px 0;
  padding: 15px 20px;
  font-weight: 500;
  font-size: 0.95rem;
  background: white;
}

.detail-content :deep(.el-descriptions__item:last-child .el-descriptions__item-label) {
  border-right: none;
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
  flex-shrink: 0;
}



/* 响应式设计 */
@media (max-width: 1200px) {
  .test-cases-header {
    flex-direction: column;
    align-items: stretch;
    gap: 15px;
  }
  
  .search-input,
  .filter-select {
    width: 100%;
  }
  
  .header-actions {
    margin-left: 0;
    margin-top: 5px;
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .test-cases-header {
    padding: 20px;
  }
  
  .test-cases-content :deep(.el-table__header-wrapper th),
  .test-cases-content :deep(.el-table__body-wrapper td) {
    padding: 12px;
    font-size: 0.875rem;
  }
  
  .test-cases-content :deep(.el-button) {
    padding: 6px 12px;
    font-size: 0.875rem;
    margin-right: 4px;
  }
  
  .pagination-container :deep(.el-pagination) {
    padding: 15px;
    font-size: 0.875rem;
  }
  
  .code-card pre {
    padding: 20px;
    font-size: 0.9rem;
  }
  
  :deep(.el-dialog__body) {
    padding: 20px;
  }
}
</style>