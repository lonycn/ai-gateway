#!/bin/bash
# 重启后端服务脚本

echo "正在停止后端服务..."
pkill -f "uvicorn app.main:app"
sleep 2

echo "正在启动后端服务..."
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8808 > logs/backend.log 2>&1 &

echo "后端服务已启动！"
echo "日志位置: logs/backend.log"
echo "API文档: http://localhost:8808/docs"
