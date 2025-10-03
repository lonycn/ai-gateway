#!/bin/bash
# AI Gateway Quick Start Script

set -e

echo "🚀 AI Gateway 启动脚本"
echo "===================="
echo ""

# Check Python version
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "✓ Python 版本: $PYTHON_VERSION"

# Check dependencies
echo ""
echo "检查依赖..."
python -c "import fastapi" 2>/dev/null && echo "  ✓ fastapi" || echo "  ✗ fastapi (需要安装)"
python -c "import uvicorn" 2>/dev/null && echo "  ✓ uvicorn" || echo "  ✗ uvicorn (需要安装)"
python -c "import httpx" 2>/dev/null && echo "  ✓ httpx" || echo "  ✗ httpx (需要安装)"
python -c "import pydantic" 2>/dev/null && echo "  ✓ pydantic" || echo "  ✗ pydantic (需要安装)"
python -c "import pydantic_settings" 2>/dev/null && echo "  ✓ pydantic-settings" || echo "  ✗ pydantic-settings (需要安装)"

# Check .env file
echo ""
if [ -f ".env" ]; then
    echo "✓ .env 配置文件存在"
else
    echo "⚠️  .env 文件不存在，将使用 .env.example 创建"
    cp .env.example .env
    echo "请编辑 .env 文件填入您的 API Key"
    read -p "按回车继续..."
fi

# Check static files
echo ""
if [ -d "app/static" ]; then
    FILE_COUNT=$(ls -1 app/static/*.html 2>/dev/null | wc -l)
    echo "✓ 静态文件目录存在 ($FILE_COUNT 个 HTML 文件)"
else
    echo "✗ 静态文件目录不存在"
    exit 1
fi

echo ""
echo "===================="
echo "🌟 启动服务..."
echo ""
echo "访问地址:"
echo "  • 首页:     http://localhost:8808"
echo "  • 文本对话: http://localhost:8808/static/demo.html"
echo "  • 语音对话: http://localhost:8808/static/voice-demo.html"
echo "  • API文档:  http://localhost:8808/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo "===================="
echo ""

# Start server
exec uvicorn app.main:app --reload --host 0.0.0.0 --port 8808
