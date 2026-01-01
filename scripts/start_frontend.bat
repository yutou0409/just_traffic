@echo off
echo Starting Vue.js Frontend Server...
cd /d "%~dp0..\frontend"

REM 检查是否已安装依赖
if not exist "node_modules" (
    echo Installing dependencies...
    npm install
)

REM 启动开发服务器
npm run dev

pause
