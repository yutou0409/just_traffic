@echo off
echo Starting Django Backend Server...
cd /d "%~dp0..\backend"

REM 激活虚拟环境（如果存在）
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM 运行数据库迁移
python manage.py migrate

REM 启动服务器
python manage.py runserver 0.0.0.0:8000

pause
