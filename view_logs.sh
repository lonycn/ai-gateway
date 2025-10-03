#!/bin/bash
# 日志查看工具

echo "AI Gateway 日志查看工具"
echo "======================="
echo ""
echo "选择要查看的日志:"
echo "1) 实时应用日志 (tail -f logs/app.log)"
echo "2) 实时错误日志 (tail -f logs/error.log)"
echo "3) 查看今天的应用日志 (cat logs/app.log)"
echo "4) 查看今天的错误日志 (cat logs/error.log)"
echo "5) 列出所有日志文件"
echo "6) 搜索日志 (grep)"
echo ""

read -p "请输入选项 (1-6): " choice

case $choice in
    1)
        echo "实时查看应用日志 (Ctrl+C 退出)..."
        tail -f logs/app.log
        ;;
    2)
        echo "实时查看错误日志 (Ctrl+C 退出)..."
        tail -f logs/error.log
        ;;
    3)
        echo "查看今天的应用日志:"
        echo "===================="
        cat logs/app.log
        ;;
    4)
        echo "查看今天的错误日志:"
        echo "===================="
        cat logs/error.log
        ;;
    5)
        echo "所有日志文件:"
        echo "===================="
        ls -lh logs/
        ;;
    6)
        read -p "请输入搜索关键词: " keyword
        echo "在应用日志中搜索 '$keyword':"
        echo "===================="
        grep -i "$keyword" logs/app.log --color=always || echo "未找到匹配项"
        ;;
    *)
        echo "无效选项"
        ;;
esac
