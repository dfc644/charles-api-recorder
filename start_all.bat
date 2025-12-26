@echo off
chcp 65001 >nul
echo ===============================================
echo 🚀 Charles API 录制器 - 本地启动脚本
echo ===============================================
echo.
echo 正在启动后端服务...
echo -----------------------------------------------
start "Backend Server" cmd /k "cd backend && call venv\\Scripts\\activate.bat && uvicorn main:app --host 127.0.0.1 --port 8000"

rem 等待后端服务启动
timeout /t 3 /nobreak >nul

echo.
echo 正在启动前端服务...
echo -----------------------------------------------
start "Frontend Server" cmd /k "cd frontend && npm run dev"

rem 等待前端服务启动
timeout /t 3 /nobreak >nul

echo.
echo ===============================================
echo 🎉 服务启动完成！
echo -----------------------------------------------
echo 后端服务地址: http://127.0.0.1:8000
echo 前端访问地址: http://localhost:5173
echo ===============================================
echo.
echo 按任意键关闭此窗口...
pause >nul
