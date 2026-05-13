@echo off
chcp 65001 > nul
echo 正在启动服务器监控告警系统...

if not exist .env (
    copy .env.example .env
    echo 已创建 .env 配置文件，请修改数据库连接信息后重新运行
    pause
    exit /b 1
)

pip install -r requirements.txt -q
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause
