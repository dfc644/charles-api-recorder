✅ UserGuide.vue 图标已修复
<template>
  <div class="user-guide">
    <el-steps :active="currentStep" direction="vertical" class="guide-steps">
      <el-step title="第一步：准备HAR文件" icon="Document">
        <template #description>
          <div class="step-content">
            <div class="step-image">
              📱 Charles抓包示意图
              <div class="mock-screenshot">
                <div class="charles-window">
                  <div class="charles-header">📊 Charles Proxy</div>
                  <div class="charles-content">
                    <div class="request-item">🔗 GET /api/users</div>
                    <div class="request-item">📤 POST /api/login</div>
                    <div class="request-item">🔍 GET /api/search</div>
                  </div>
                </div>
                <div class="export-arrow">👆 右键 → Export Session</div>
              </div>
            </div>
            <div class="step-description">
              <h4>🎯 操作步骤：</h4>
              <ol>
                <li>打开Charles Proxy工具</li>
                <li>开始录制网络请求（红色圆点）</li>
                <li>在手机/浏览器中操作你的应用</li>
                <li>选择要导出的会话数据</li>
                <li>右键选择 "Export Session"</li>
                <li>选择格式：<strong>HTTP Archive (.har)</strong></li>
              </ol>
            </div>
          </div>
        </template>
      </el-step>

      <el-step title="第二步：上传HAR文件" icon="Upload">
        <template #description>
          <div class="step-content">
            <div class="step-image">
              💻 上传界面示意图
              <div class="mock-screenshot">
                <div class="upload-area">
                  <div class="upload-icon">📁</div>
                  <div class="upload-text">拖拽HAR文件到此处</div>
                  <div class="file-info">✅ example.har (2.3MB)</div>
                </div>
                <div class="upload-button">🚀 开始转换</div>
              </div>
            </div>
            <div class="step-description">
              <h4>📋 支持方式：</h4>
              <ul>
                <li><strong>拖拽上传：</strong>直接把.har文件拖到上传区域</li>
                <li><strong>点击选择：</strong>点击上传区域选择文件</li>
                <li><strong>文件限制：</strong>最大50MB，仅支持.har格式</li>
                <li><strong>安全保证：</strong>文件仅在本地处理，不会上传到外部服务器</li>
              </ul>
            </div>
          </div>
        </template>
      </el-step>

      <el-step title="第三步：自动转换生成" icon="Setting">
        <template #description>
          <div class="step-content">
            <div class="step-image">
              ⚙️ 处理过程示意图
              <div class="mock-screenshot">
                <div class="processing-view">
                  <div class="process-item">🔍 解析HAR文件结构</div>
                  <div class="process-item">📊 提取请求参数</div>
                  <div class="process-item">🛠️ 生成Python代码</div>
                  <div class="process-item">✅ Windows环境优化</div>
                  <div class="progress-bar">████████████ 100%</div>
                </div>
              </div>
            </div>
            <div class="step-description">
              <h4>🚀 自动处理内容：</h4>
              <ul>
                <li><strong>请求解析：</strong>自动识别HTTP方法、URL、参数</li>
                <li><strong>数据提取：</strong>提取请求头、Cookie、POST数据</li>
                <li><strong>代码生成：</strong>生成pytest格式的测试代码</li>
                <li><strong>Windows优化：</strong>处理中文编码、SSL证书等问题</li>
                <li><strong>错误处理：</strong>自动添加异常处理和重试逻辑</li>
              </ul>
            </div>
          </div>
        </template>
      </el-step>

      <el-step title="第四步：查看和下载结果" icon="Download">
        <template #description>
          <div class="step-content">
            <div class="step-image">
              📊 结果展示示意图
              <div class="mock-screenshot">
                <div class="result-tabs">
                  <div class="tab active">📊 概览</div>
                  <div class="tab">💻 代码</div>
                  <div class="tab">📋 请求</div>
                </div>
                <div class="result-content">
                  <div class="stat-item">请求总数: 15个</div>
                  <div class="stat-item">域名: 3个</div>
                  <div class="stat-item">HTTP方法: 4种</div>
                </div>
                <div class="action-buttons">
                  <div class="btn">📋 复制代码</div>
                  <div class="btn">💾 下载文件</div>
                </div>
              </div>
            </div>
            <div class="step-description">
              <h4>📈 结果包含：</h4>
              <ul>
                <li><strong>统计概览：</strong>请求数量、域名分布、方法统计</li>
                <li><strong>完整代码：</strong>可直接运行的pytest测试文件</li>
                <li><strong>请求列表：</strong>详细的请求信息表格</li>
                <li><strong>一键操作：</strong>复制代码或下载.py文件</li>
              </ul>
            </div>
          </div>
        </template>
      </el-step>

      <el-step title="第五步：运行测试代码" icon="VideoPlay">
        <template #description>
          <div class="step-content">
            <div class="step-image">
              💻 命令行运行示意图
              <div class="mock-screenshot">
                <div class="terminal">
                  <div class="terminal-header">Windows PowerShell</div>
                  <div class="terminal-content">
                    <div class="cmd-line">PS C:\Downloads> pip install requests pytest</div>
                    <div class="cmd-line">PS C:\Downloads> python charles_test_20240101.py</div>
                    <div class="cmd-output">✅ test_api_endpoint_1 PASSED</div>
                    <div class="cmd-output">✅ test_api_endpoint_2 PASSED</div>
                    <div class="cmd-output">🎉 All tests completed successfully!</div>
                  </div>
                </div>
              </div>
            </div>
            <div class="step-description">
              <h4>🔧 Windows运行指南：</h4>
              <ol>
                <li>打开命令提示符 (Win + R → cmd)</li>
                <li>安装依赖库：<code>pip install requests pytest</code></li>
                <li>切换到文件目录：<code>cd C:\Downloads</code></li>
                <li>运行测试：<code>python 文件名.py</code></li>
                <li>查看结果：观察测试通过情况和响应数据</li>
              </ol>
            </div>
          </div>
        </template>
      </el-step>
    </el-steps>

    <el-divider content-position="center">
      <el-icon><Star /></el-icon>
      <span style="margin: 0 10px;">功能特色</span>
      <el-icon><Star /></el-icon>
    </el-divider>

    <el-row :gutter="20" style="margin-top: 30px;">
      <el-col :span="8">
        <el-card class="feature-card" shadow="hover">
          <template #header>
            <div class="feature-header">
              <el-icon size="24" color="#409eff"><Monitor /></el-icon>
              <span>Windows优化</span>
            </div>
          </template>
          <ul class="feature-list">
            <li>✅ 中文路径完美支持</li>
            <li>✅ 自动处理编码问题</li>
            <li>✅ SSL证书验证配置</li>
            <li>✅ 防火墙友好设置</li>
          </ul>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card class="feature-card" shadow="hover">
          <template #header>
            <div class="feature-header">
              <el-icon size="24" color="#67c23a"><Lightning /></el-icon>
              <span>智能转换</span>
            </div>
          </template>
          <ul class="feature-list">
            <li>🔍 自动识别请求类型</li>
            <li>📊 智能参数提取</li>
            <li>🛠️ 代码结构优化</li>
            <li>⚡ 快速批量处理</li>
          </ul>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card class="feature-card" shadow="hover">
          <template #header>
            <div class="feature-header">
              <el-icon size="24" color="#f56c6c"><Lock /></el-icon>
              <span>安全可靠</span>
            </div>
          </template>
          <ul class="feature-list">
            <li>🏠 本地化处理</li>
            <li>🔐 数据不外传</li>
            <li>🧹 自动清理临时文件</li>
            <li>🛡️ 隐私信息保护</li>
          </ul>
        </el-card>
      </el-col>
    </el-row>

    <el-divider content-position="center" style="margin-top: 40px;">
      <el-icon><QuestionFilled /></el-icon>
      <span style="margin: 0 10px;">常见问题</span>
      <el-icon><QuestionFilled /></el-icon>
    </el-divider>

    <el-collapse v-model="activeFaq" style="margin-top: 20px;">
      <el-collapse-item title="❓ Charles导出的文件格式不对怎么办？" name="1">
        <div class="faq-content">
          <p><strong>问题：</strong>Charles默认导出的可能是.chls格式</p>
          <p><strong>解决：</strong></p>
          <ol>
            <li>在Charles中右键选择要导出的会话</li>
            <li>选择 "Export Session..." 而不是 "Export..."</li>
            <li>在格式下拉菜单中选择 <strong>"HTTP Archive (.har)"</strong></li>
            <li>确保文件扩展名是 <code>.har</code></li>
          </ol>
        </div>
      </el-collapse-item>

      <el-collapse-item title="❓ 生成的代码运行时出现编码错误？" name="2">
        <div class="faq-content">
          <p><strong>问题：</strong>Python运行时显示中文乱码或编码异常</p>
          <p><strong>解决：</strong></p>
          <ol>
            <li>确保使用UTF-8编码保存Python文件</li>
            <li>在代码文件开头添加：<code># -*- coding: utf-8 -*-</code></li>
            <li>Windows命令行运行：<code>chcp 65001</code> 设置UTF-8</li>
            <li>推荐使用 PowerShell 而不是 cmd</li>
          </ol>
        </div>
      </el-collapse-item>

      <el-collapse-item title="❓ 无法连接到目标服务器？" name="3">
        <div class="faq-content">
          <p><strong>问题：</strong>运行测试时出现连接超时或SSL错误</p>
          <p><strong>解决：</strong></p>
          <ol>
            <li><strong>网络问题：</strong>检查网络连接和防火墙设置</li>
            <li><strong>SSL问题：</strong>代码中已添加 <code>verify=False</code> 参数</li>
            <li><strong>代理问题：</strong>如使用代理，需要配置requests代理参数</li>
            <li><strong>域名解析：</strong>确保目标域名可以正常访问</li>
          </ol>
        </div>
      </el-collapse-item>

      <el-collapse-item title="❓ 如何修改生成的测试代码？" name="4">
        <div class="faq-content">
          <p><strong>自定义建议：</strong></p>
          <ul>
            <li><strong>添加断言：</strong>在测试函数中添加 <code>assert</code> 语句验证响应</li>
            <li><strong>参数化测试：</strong>使用 <code>@pytest.mark.parametrize</code> 进行数据驱动</li>
            <li><strong>设置测试数据：</strong>修改请求参数为你需要的测试数据</li>
            <li><strong>添加等待：</strong>在请求间添加 <code>time.sleep()</code> 控制频率</li>
          </ul>
        </div>
      </el-collapse-item>
    </el-collapse>

    <div class="guide-footer">
      <el-space size="large">
        <el-button @click="currentStep = Math.max(0, currentStep - 1)" :disabled="currentStep === 0">
          上一步
        </el-button>
        <el-button @click="currentStep = Math.min(4, currentStep + 1)" :disabled="currentStep === 4" type="primary">
          下一步
        </el-button>
        <el-button @click="$emit('close')" type="info">
          开始使用
        </el-button>
      </el-space>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { 
  Star, 
  Monitor, 
  Lightning, 
  Lock, 
  QuestionFilled,
  Document,
  Upload,
  Setting,
  Download,
  VideoPlay
} from '@element-plus/icons-vue'

const currentStep = ref(0)
const activeFaq = ref(['1'])

defineEmits(['close'])
</script>

<style scoped>
.user-guide {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}

.guide-steps {
  margin-bottom: 40px;
}

.step-content {
  display: flex;
  gap: 30px;
  align-items: flex-start;
  margin-top: 15px;
}

.step-image {
  flex: 1;
  text-align: center;
  font-size: 14px;
  color: #909399;
  font-weight: 600;
}

.step-description {
  flex: 1.5;
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.mock-screenshot {
  border: 2px dashed #dcdfe6;
  border-radius: 8px;
  padding: 15px;
  background: #fafafa;
  margin: 10px 0;
  min-height: 120px;
  position: relative;
}

.charles-window {
  background: white;
  border-radius: 6px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.charles-header {
  background: #409eff;
  color: white;
  padding: 8px 12px;
  font-size: 12px;
  font-weight: 600;
}

.charles-content {
  padding: 10px;
}

.request-item {
  padding: 4px 8px;
  margin: 2px 0;
  background: #f0f9ff;
  border-radius: 4px;
  font-size: 12px;
}

.export-arrow {
  position: absolute;
  bottom: 5px;
  right: 10px;
  font-size: 11px;
  color: #f56c6c;
  font-weight: 600;
}

.upload-area {
  background: white;
  border: 2px dashed #409eff;
  border-radius: 6px;
  padding: 20px;
  text-align: center;
}

.upload-icon {
  font-size: 24px;
  margin-bottom: 8px;
}

.upload-text {
  font-size: 12px;
  color: #606266;
  margin-bottom: 8px;
}

.file-info {
  font-size: 11px;
  color: #67c23a;
  font-weight: 600;
}

.upload-button {
  background: #409eff;
  color: white;
  padding: 8px 20px;
  border-radius: 4px;
  margin-top: 10px;
  font-size: 12px;
  font-weight: 600;
}

.processing-view {
  background: white;
  border-radius: 6px;
  padding: 15px;
}

.process-item {
  padding: 6px 0;
  border-bottom: 1px solid #f0f0f0;
  font-size: 12px;
  color: #606266;
}

.progress-bar {
  margin-top: 10px;
  padding: 4px;
  background: #409eff;
  color: white;
  border-radius: 4px;
  font-size: 10px;
  text-align: center;
}

.result-tabs {
  display: flex;
  border-bottom: 2px solid #f0f0f0;
  margin-bottom: 10px;
}

.tab {
  padding: 8px 16px;
  font-size: 12px;
  cursor: pointer;
  border-bottom: 2px solid transparent;
}

.tab.active {
  color: #409eff;
  border-bottom-color: #409eff;
  font-weight: 600;
}

.result-content {
  padding: 10px 0;
}

.stat-item {
  padding: 4px 0;
  font-size: 12px;
  color: #606266;
}

.action-buttons {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.btn {
  padding: 6px 12px;
  background: #409eff;
  color: white;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
}

.terminal {
  background: #1e1e1e;
  color: #d4d4d4;
  border-radius: 6px;
  overflow: hidden;
  font-family: 'Consolas', monospace;
}

.terminal-header {
  background: #2d2d30;
  padding: 8px 12px;
  font-size: 11px;
  color: #cccccc;
}

.terminal-content {
  padding: 10px 12px;
}

.cmd-line {
  font-size: 11px;
  margin: 4px 0;
  color: #569cd6;
}

.cmd-output {
  font-size: 11px;
  margin: 2px 0;
  color: #4ec9b0;
}

.feature-card {
  height: 180px;
}

.feature-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.feature-list {
  margin: 0;
  padding-left: 0;
  list-style: none;
}

.feature-list li {
  padding: 6px 0;
  font-size: 13px;
  color: #606266;
  line-height: 1.4;
}

.faq-content {
  color: #606266;
  line-height: 1.6;
}

.faq-content p {
  margin: 10px 0;
}

.faq-content ol,
.faq-content ul {
  padding-left: 20px;
}

.faq-content li {
  margin: 8px 0;
  font-size: 14px;
}

.faq-content code {
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'Consolas', monospace;
  font-size: 12px;
  color: #e6a23c;
}

.guide-footer {
  text-align: center;
  margin-top: 40px;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
}

.step-description h4 {
  margin: 15px 0 10px 0;
  color: #303133;
  font-size: 14px;
}

.step-description ol,
.step-description ul {
  padding-left: 20px;
}

.step-description li {
  margin: 6px 0;
  line-height: 1.5;
}

.step-description strong {
  color: #409eff;
}

@media (max-width: 768px) {
  .step-content {
    flex-direction: column;
    gap: 15px;
  }
  
  .step-image {
    order: 2;
  }
  
  .step-description {
    order: 1;
  }
}
</style>
