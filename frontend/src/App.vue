<template>
  <div class="app-container">
    <!-- 固定顶部导航栏 -->
    <nav class="app-nav">
      <div class="nav-content">
        <div class="nav-logo">
          <el-icon><ChatLineSquare /></el-icon>
          <span class="logo-text">Charles API Recorder</span>
        </div>
        
        <el-tabs
          v-model="activeMenu"
          class="nav-tabs"
          @tab-click="handleTabClick"
          stretch
          placement="bottom"
        >
          <el-tab-pane label="首页" name="1">
            <template #label>
              <span>
                <el-icon><HomeFilled /></el-icon>
                首页
              </span>
            </template>
          </el-tab-pane>
          <el-tab-pane label="HAR上传" name="2">
            <template #label>
              <span>
                <el-icon><Upload /></el-icon>
                HAR上传
              </span>
            </template>
          </el-tab-pane>
          <el-tab-pane label="测试用例" name="3">
            <template #label>
              <span>
                <el-icon><List /></el-icon>
                测试用例
              </span>
            </template>
          </el-tab-pane>
          <el-tab-pane label="执行测试" name="4">
            <template #label>
              <span>
                <el-icon><Right /></el-icon>
                执行测试
              </span>
            </template>
          </el-tab-pane>
          <el-tab-pane label="执行历史" name="5">
            <template #label>
              <span>
                <el-icon><Document /></el-icon>
                执行历史
              </span>
            </template>
          </el-tab-pane>
        </el-tabs>
      </div>
    </nav>
    
    <!-- 主内容区 -->
    <main class="app-main">
      <!-- 首页内容 -->
      <div v-if="activeMenu === '1'" class="home-container">
        <div class="home-header">
          <h1 class="home-title">欢迎使用 Charles API Recorder</h1>
          <p class="home-subtitle">智能API测试录制与执行平台，让API测试更简单高效</p>
        </div>
        
        <!-- 功能快捷入口 -->
        <div class="quick-actions">
          <div class="quick-action-item" @click="handleFeatureClick('1')">
            <el-card shadow="hover" class="quick-card">
              <div class="quick-card-content">
                <el-icon class="quick-icon"><Upload /></el-icon>
                <h3>上传HAR文件</h3>
                <p>将Charles抓包转换为测试用例</p>
              </div>
            </el-card>
          </div>
          
          <div class="quick-action-item" @click="handleFeatureClick('2')">
            <el-card shadow="hover" class="quick-card">
              <div class="quick-card-content">
                <el-icon class="quick-icon"><List /></el-icon>
                <h3>管理用例</h3>
                <p>查看和管理测试用例</p>
              </div>
            </el-card>
          </div>
          
          <div class="quick-action-item" @click="handleFeatureClick('3')">
            <el-card shadow="hover" class="quick-card">
              <div class="quick-card-content">
                <el-icon class="quick-icon"><Right /></el-icon>
                <h3>执行测试</h3>
                <p>运行测试用例</p>
              </div>
            </el-card>
          </div>
          
          <div class="quick-action-item" @click="handleFeatureClick('4')">
            <el-card shadow="hover" class="quick-card">
              <div class="quick-card-content">
                <el-icon class="quick-icon"><Document /></el-icon>
                <h3>查看报告</h3>
                <p>查看执行历史和报告</p>
              </div>
            </el-card>
          </div>
        </div>
        
        <!-- 快速开始 -->
        <div class="quick-start">
          <el-card shadow="hover">
            <template #header>
              <h3 class="section-title">
                <el-icon class="section-icon"><Guide /></el-icon>
                快速开始
              </h3>
            </template>
            <div class="quick-start-steps">
              <div class="step-item">
                <div class="step-number">1</div>
                <div class="step-content">
                  <h4>准备HAR文件</h4>
                  <p>使用Charles抓包工具生成HAR格式的请求记录</p>
                </div>
              </div>
              <div class="step-arrow">
                <el-icon><ArrowRight /></el-icon>
              </div>
              <div class="step-item">
                <div class="step-number">2</div>
                <div class="step-content">
                  <h4>上传并解析</h4>
                  <p>上传HAR文件，系统自动解析为测试用例</p>
                </div>
              </div>
              <div class="step-arrow">
                <el-icon><ArrowRight /></el-icon>
              </div>
              <div class="step-item">
                <div class="step-number">3</div>
                <div class="step-content">
                  <h4>执行测试</h4>
                  <p>选择测试用例执行，查看实时结果</p>
                </div>
              </div>
              <div class="step-arrow">
                <el-icon><ArrowRight /></el-icon>
              </div>
              <div class="step-item">
                <div class="step-number">4</div>
                <div class="step-content">
                  <h4>查看报告</h4>
                  <p>分析执行结果，生成详细报告</p>
                </div>
              </div>
            </div>
          </el-card>
        </div>
        
        <!-- 系统统计 -->
        <div class="system-stats">
          <el-card shadow="hover">
            <template #header>
              <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 class="section-title">
                  <el-icon class="section-icon"><DataAnalysis /></el-icon>
                  系统统计
                </h3>
                <el-button type="primary" size="small" @click="refreshStats">
                  <el-icon><Refresh /></el-icon>
                  刷新
                </el-button>
              </div>
            </template>
            <div class="stats-grid">
              <div class="stat-item" v-for="stat in stats" :key="stat.label">
                <div class="stat-value">{{ stat.value }}</div>
                <div class="stat-label">{{ stat.label }}</div>
              </div>
            </div>
          </el-card>
        </div>
      </div>
      
      <!-- 功能模块内容 -->
      <div v-else class="module-container">
        <HarUpload v-if="activeMenu === '2'" />
        <TestCases v-else-if="activeMenu === '3'" />
        <TestExecution v-else-if="activeMenu === '4'" />
        <ExecutionHistory v-else-if="activeMenu === '5'" />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Upload, List, Right, Document, ChatLineSquare, HomeFilled, Guide, DataAnalysis, Refresh } from '@element-plus/icons-vue'
import HarUpload from './components/HarUpload.vue'
import TestCases from './components/TestCases.vue'
import TestExecution from './components/TestExecution.vue'
import ExecutionHistory from './components/ExecutionHistory.vue'
import axios from 'axios'
import { ElMessage } from 'element-plus'

const activeMenu = ref('1')

// 首页统计数据
const stats = ref([
  { label: '已处理HAR文件', value: 0, icon: Upload },
  { label: '生成测试用例', value: 0, icon: List },
  { label: '执行测试次数', value: 0, icon: Right },
  { label: '执行历史记录', value: 0, icon: Document }
])

// 添加一个手动刷新统计数据的函数，用于调试
const refreshStats = () => {
  console.log('手动调用refreshStats()');
  fetchStats()
}

// 获取统计数据
const fetchStats = async () => {
  console.log('开始获取统计数据...');
  try {
    // 初始化统计数据
    const statsData = {
      har_files_processed: 0,
      test_cases_generated: 0,
      test_runs: 0,
      execution_histories: 0
    }
    
    console.log('1. 获取测试用例数量...');
    // 1. 获取测试用例数量
    const testCasesResponse = await axios.get('/api/test-cases')
    statsData.test_cases_generated = testCasesResponse.data.length || 0
    console.log(`测试用例数量: ${statsData.test_cases_generated}`);
    
    console.log('2. 获取执行历史记录数量...');
    // 2. 获取执行历史记录数量
    const historiesResponse = await axios.get('/api/execution/histories')
    statsData.execution_histories = historiesResponse.data.length || 0
    statsData.test_runs = historiesResponse.data.length || 0
    console.log(`执行历史记录数量: ${statsData.execution_histories}`);
    
    console.log('3. 获取已处理HAR文件数量...');
    // 3. 已处理HAR文件数量
    try {
      const harStatsResponse = await axios.get('/api/har/stats');
      console.log('HAR统计响应:', harStatsResponse.data);
      // 注意：API返回的格式是 {data: {processed_count: 2}, ...}
      statsData.har_files_processed = harStatsResponse.data.data.processed_count || 0;
      console.log(`已处理HAR文件数量: ${statsData.har_files_processed}`);
    } catch (error) {
      console.error('获取HAR文件统计失败:', error);
      // 如果接口调用失败，暂时显示为0
      statsData.har_files_processed = 0;
    }
    
    console.log('4. 更新统计数据...');
    // 更新统计数据
    const updatedStats = [
      { label: '已处理HAR文件', value: statsData.har_files_processed, icon: Upload },
      { label: '生成测试用例', value: statsData.test_cases_generated, icon: List },
      { label: '执行测试次数', value: statsData.test_runs, icon: Right },
      { label: '执行历史记录', value: statsData.execution_histories, icon: Document }
    ];
    console.log('更新后的统计数据:', updatedStats);
    
    // 使用展开运算符创建新数组，确保Vue能检测到变化
    stats.value = [...updatedStats];
    console.log('stats.value更新后:', stats.value);
  } catch (error) {
    console.error('获取统计数据失败:', error)
    // 不显示错误提示，避免影响用户体验
  } finally {
    console.log('获取统计数据完成');
  }
}

// 组件挂载时获取统计数据
onMounted(() => {
  fetchStats()
})

const handleMenuSelect = (key) => {
  activeMenu.value = key
}

// 处理标签页点击
const handleTabClick = (tab) => {
  activeMenu.value = tab.props.name
  // 切换到首页时重新获取统计数据
  if (tab.props.name === '1') {
    fetchStats()
  }
}

// 处理功能卡片点击
const handleFeatureClick = (key) => {
  // 将功能卡片索引转换为对应的标签页索引
  const tabMap = {
    '1': '2', // 上传HAR文件 -> HAR上传
    '2': '3', // 管理测试用例 -> 测试用例
    '3': '4', // 执行测试 -> 执行测试
    '4': '5'  // 查看历史 -> 执行历史
  }
  activeMenu.value = tabMap[key] || '1'
}

// 监听菜单切换事件
window.addEventListener('menu-select', (event) => {
  activeMenu.value = event.detail
})

// 监听HAR文件上传成功事件，更新统计数据
window.addEventListener('har-uploaded', () => {
  // 如果当前在首页，直接更新统计数据
  if (activeMenu.value === '1') {
    fetchStats()
  }
})
</script>

<style scoped>
/* 基础容器样式 */
.app-container {
  width: 100%;
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  position: relative;
  overflow-x: hidden;
  display: flex;
  flex-direction: column;
}

/* 顶部导航栏 */
.app-nav {
  background: white;
  box-shadow: 0 2px 20px rgba(102, 126, 234, 0.15);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  border-bottom: 2px solid #f0f4f8;
}

.nav-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.nav-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px 0;
}

.nav-logo .el-icon {
  font-size: 2rem;
  color: #667eea;
  font-weight: bold;
}

.logo-text {
  font-size: 1.5rem;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* 导航标签样式 */
.nav-tabs {
  flex: 1;
  max-width: 800px;
  margin-left: 40px;
}

.nav-tabs :deep(.el-tabs__nav-wrap::after) {
  display: none;
}

.nav-tabs :deep(.el-tabs__header) {
  background: transparent;
  border-bottom: none;
  padding: 0;
}

.nav-tabs :deep(.el-tabs__nav) {
  display: flex;
  justify-content: center;
  gap: 10px;
}

.nav-tabs :deep(.el-tabs__item) {
  color: #64748b;
  font-size: 1rem;
  font-weight: 600;
  padding: 15px 25px;
  transition: all 0.3s ease;
  border-radius: 12px;
  margin: 5px 0;
  position: relative;
}

.nav-tabs :deep(.el-tabs__item::before) {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 0;
  height: 3px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  transition: all 0.3s ease;
  border-radius: 3px;
}

.nav-tabs :deep(.el-tabs__item.is-active) {
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
}

.nav-tabs :deep(.el-tabs__item.is-active::before) {
  width: 60%;
}

.nav-tabs :deep(.el-tabs__item:hover) {
  color: #667eea;
  background: rgba(102, 126, 234, 0.08);
}

.nav-tabs :deep(.el-icon) {
  margin-right: 8px;
  font-size: 1.1rem;
}

/* 主内容区样式 */
.app-main {
  flex: 1;
  max-width: 1400px;
  margin: 0 auto;
  padding: 100px 20px 20px;
  width: 100%;
}

/* 首页样式 */
.home-container {
  max-width: 1200px;
  margin: 0 auto;
}

.home-header {
  text-align: center;
  margin-bottom: 40px;
  padding: 40px 20px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.home-title {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 15px 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.home-subtitle {
  font-size: 1.1rem;
  color: #64748b;
  margin: 0;
  font-weight: 500;
}

/* 快速操作卡片 */
.quick-actions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 25px;
  margin-bottom: 40px;
}

.quick-action-item {
  cursor: pointer;
  transition: all 0.3s ease;
}

.quick-action-item:hover {
  transform: translateY(-4px);
}

.quick-card {
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  border: 2px solid transparent;
  transition: all 0.3s ease;
  height: 100%;
}

.quick-action-item:hover .quick-card {
  box-shadow: 0 12px 40px rgba(102, 126, 234, 0.2);
  border-color: rgba(102, 126, 234, 0.3);
}

.quick-card-content {
  padding: 30px;
  text-align: center;
  background: white;
}

.quick-icon {
  font-size: 3rem;
  color: #667eea;
  margin-bottom: 20px;
  transition: all 0.3s ease;
}

.quick-action-item:hover .quick-icon {
  transform: scale(1.1) rotate(5deg);
}

.quick-card-content h3 {
  font-size: 1.3rem;
  font-weight: 600;
  color: #334155;
  margin: 0 0 10px 0;
}

.quick-card-content p {
  color: #64748b;
  margin: 0;
  font-size: 0.95rem;
  line-height: 1.6;
}

/* 快速开始步骤 */
.quick-start {
  margin-bottom: 40px;
}

.quick-start :deep(.el-card) {
  border-radius: 16px;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.1);
  border: 2px solid #f0f4f8;
}

.quick-start :deep(.el-card__header) {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-bottom: none;
  padding: 20px 30px;
  border-radius: 16px 16px 0 0;
}

.section-title {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 700;
  color: #334155;
  display: flex;
  align-items: center;
  gap: 12px;
}

.section-icon {
  color: #667eea;
  font-size: 1.3rem;
}

.quick-start-steps {
  display: flex;
  align-items: center;
  justify-content: space-around;
  flex-wrap: wrap;
  gap: 20px;
  padding: 30px;
}

.step-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  flex: 1;
  min-width: 180px;
}

.step-number {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 1.5rem;
  margin-bottom: 15px;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.step-content h4 {
  margin: 0 0 8px 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: #334155;
}

.step-content p {
  margin: 0;
  color: #64748b;
  font-size: 0.9rem;
  line-height: 1.5;
}

.step-arrow {
  color: #cbd5e1;
  font-size: 1.5rem;
  margin: 0 10px;
}

/* 系统统计 */
.system-stats {
  margin-bottom: 20px;
}

.system-stats :deep(.el-card) {
  border-radius: 16px;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.1);
  border: 2px solid #f0f4f8;
}

.system-stats :deep(.el-card__header) {
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-bottom: none;
  padding: 20px 30px;
  border-radius: 16px 16px 0 0;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  padding: 30px;
}

.stat-item {
  text-align: center;
  padding: 25px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border: 2px solid #f0f4f8;
  transition: all 0.3s ease;
}

.stat-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.15);
  border-color: rgba(102, 126, 234, 0.3);
}

.stat-value {
  font-size: 2.5rem;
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

/* 模块容器样式 */
.module-container {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  padding: 30px;
  min-height: 500px;
}

/* 通用组件样式 */
:deep(.el-card) {
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  border: none;
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  background: white;
}

:deep(.el-card:hover) {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

:deep(.el-button) {
  border-radius: 12px;
  font-weight: 600;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.12);
  padding: 10px 20px;
  font-size: 0.95rem;
}

:deep(.el-button:hover) {
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.18);
  transform: translateY(-2px);
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  color: white;
}

:deep(.el-button--primary:hover) {
  background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
  transform: translateY(-2px);
}

:deep(.el-table) {
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #f0f4f8;
}

:deep(.el-table__header-wrapper th) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  font-weight: 700;
  border-bottom: none;
  padding: 16px;
  font-size: 0.95rem;
}

:deep(.el-table__body-wrapper tr:hover) {
  background: rgba(102, 126, 234, 0.08);
  transform: translateY(-1px);
  box-shadow: 0 2px 12px rgba(102, 126, 234, 0.15);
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

:deep(.el-dialog__body) {
  padding: 30px;
  background: white;
  overflow-y: auto;
  flex: 1;
  max-height: calc(90vh - 120px);
  margin: 0;
}

/* 分页样式 */
:deep(.el-pagination) {
  background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .nav-content {
    padding: 0 15px;
  }
  
  .nav-logo .el-icon {
    font-size: 1.8rem;
  }
  
  .logo-text {
    font-size: 1.3rem;
  }
  
  .nav-tabs {
    margin-left: 20px;
  }
  
  .nav-tabs :deep(.el-tabs__item) {
    font-size: 0.95rem;
    padding: 12px 20px;
  }
  
  .app-main {
    padding: 20px 15px;
  }
  
  .quick-actions {
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 20px;
  }
  
  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 15px;
  }
}

@media (max-width: 968px) {
  .nav-content {
    flex-direction: column;
    padding: 10px 15px;
  }
  
  .nav-logo {
    padding: 10px 0;
  }
  
  .nav-tabs {
    margin-left: 0;
    width: 100%;
    max-width: none;
  }
  
  .nav-tabs :deep(.el-tabs__nav) {
    justify-content: space-around;
  }
  
  .nav-tabs :deep(.el-tabs__item) {
    font-size: 0.9rem;
    padding: 10px 15px;
  }
  
  .home-title {
    font-size: 2rem;
  }
  
  .home-subtitle {
    font-size: 1rem;
  }
  
  .quick-start-steps {
    flex-direction: column;
    align-items: stretch;
  }
  
  .step-item {
    flex-direction: row;
    text-align: left;
    gap: 20px;
    min-width: auto;
  }
  
  .step-arrow {
    transform: rotate(90deg);
    margin: 20px 0;
  }
  
  .module-container {
    padding: 20px;
  }
}

@media (max-width: 768px) {
  .app-main {
    padding: 15px;
  }
  
  .quick-actions {
    grid-template-columns: 1fr;
    gap: 15px;
  }
  
  .quick-card-content {
    padding: 25px;
  }
  
  .quick-icon {
    font-size: 2.5rem;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }
  
  .stat-value {
    font-size: 2rem;
  }
  
  .module-container {
    padding: 15px;
    min-height: 400px;
  }
  
  :deep(.el-dialog__body) {
    padding: 20px;
  }
}

/* 滚动条样式 */
:deep(.el-table__body-wrapper::-webkit-scrollbar),
:deep(.el-dialog__body::-webkit-scrollbar) {
  width: 8px;
  height: 8px;
}

:deep(.el-table__body-wrapper::-webkit-scrollbar-track),
:deep(.el-dialog__body::-webkit-scrollbar-track) {
  background: #f1f5f9;
  border-radius: 4px;
}

:deep(.el-table__body-wrapper::-webkit-scrollbar-thumb),
:deep(.el-dialog__body::-webkit-scrollbar-thumb) {
  background: #cbd5e1;
  border-radius: 4px;
  transition: all 0.3s ease;
}

:deep(.el-table__body-wrapper::-webkit-scrollbar-thumb:hover),
:deep(.el-dialog__body::-webkit-scrollbar-thumb:hover) {
  background: #94a3b8;
}
</style>