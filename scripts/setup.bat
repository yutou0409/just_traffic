@echo off
echo ====================================
echo City Vegetation Coverage System Setup
echo ====================================
echo.

REM 创建Python虚拟环境
echo [1/5] Creating Python virtual environment...
cd /d "%~dp0..\backend"
python -m venv venv
call venv\Scripts\activate.bat

REM 安装Python依赖
echo [2/5] Installing Python dependencies...
pip install -r requirements.txt

REM 创建必要的目录
echo [3/5] Creating directories...
if not exist "media\uploads" mkdir media\uploads
if not exist "media\exports" mkdir media\exports
if not exist "media\ndvi_results" mkdir media\ndvi_results
if not exist "media\mae_results" mkdir media\mae_results
if not exist "media\reports" mkdir media\reports
if not exist "staticfiles" mkdir staticfiles

REM 安装前端依赖
echo [4/5] Installing frontend dependencies...
cd /d "%~dp0..\frontend"
npm install

REM 初始化数据库
echo [5/5] Initializing database...
cd /d "%~dp0..\backend"
python manage.py makemigrations users data_manager vegetation_analysis model_service visualization system_monitor
python manage.py migrate
python "%~dp0\init_db.py"

echo.
echo ====================================
echo Setup Complete!
echo ====================================
echo.
echo To start the backend server:
echo   cd backend ^&^& python manage.py runserver
echo.
echo To start the frontend server:
echo   cd frontend ^&^& npm run dev
echo.
echo Default login credentials:
echo   Admin: admin / admin123
echo   Analyst: analyst / analyst123
echo   User: user / user123
echo   Operator: operator / operator123
echo.
pause
