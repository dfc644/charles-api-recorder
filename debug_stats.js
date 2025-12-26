// 调试脚本，用于验证前端fetchStats函数的执行
const axios = require('axios');

// 模拟前端fetchStats函数
async function fetchStats() {
  try {
    console.log('开始获取统计数据...');
    
    // 初始化统计数据
    const statsData = {
      har_files_processed: 0,
      test_cases_generated: 0,
      test_runs: 0,
      execution_histories: 0
    };
    
    // 从现有接口获取数据并计算统计值
    // 1. 获取测试用例数量
    console.log('获取测试用例数量...');
    const testCasesResponse = await axios.get('http://127.0.0.1:8000/api/test-cases');
    statsData.test_cases_generated = testCasesResponse.data.length || 0;
    console.log(`测试用例数量: ${statsData.test_cases_generated}`);
    
    // 2. 获取执行历史记录数量
    console.log('获取执行历史记录数量...');
    const historiesResponse = await axios.get('http://127.0.0.1:8000/api/execution/histories');
    statsData.execution_histories = historiesResponse.data.length || 0;
    statsData.test_runs = historiesResponse.data.length || 0;
    console.log(`执行历史记录数量: ${statsData.execution_histories}`);
    
    // 3. 已处理HAR文件数量
    console.log('获取已处理HAR文件数量...');
    try {
      const harStatsResponse = await axios.get('http://127.0.0.1:8000/api/har/stats');
      console.log(`HAR统计响应: ${JSON.stringify(harStatsResponse.data)}`);
      statsData.har_files_processed = harStatsResponse.data.processed_count || 0;
      console.log(`已处理HAR文件数量: ${statsData.har_files_processed}`);
    } catch (error) {
      console.error('获取HAR文件统计失败:', error);
      // 如果接口调用失败，暂时显示为0
      statsData.har_files_processed = 0;
    }
    
    // 更新统计数据
    const updatedStats = [
      { label: '已处理HAR文件', value: statsData.har_files_processed, icon: 'Upload' },
      { label: '生成测试用例', value: statsData.test_cases_generated, icon: 'List' },
      { label: '执行测试次数', value: statsData.test_runs, icon: 'Right' },
      { label: '执行历史记录', value: statsData.execution_histories, icon: 'Document' }
    ];
    
    console.log('更新后的统计数据:', updatedStats);
    return updatedStats;
  } catch (error) {
    console.error('获取统计数据失败:', error);
    return null;
  }
}

// 执行调试
fetchStats().then(result => {
  console.log('调试完成，最终结果:', result);
}).catch(error => {
  console.error('调试失败:', error);
});
