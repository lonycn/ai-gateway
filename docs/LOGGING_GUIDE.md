# 📋 日志系统使用指南

AI Gateway项目已集成完善的日志系统，支持按天轮转和分级管理。

## ✨ 特性

- ✅ **按天轮转**: 每天午夜自动创建新日志文件
- ✅ **自动归档**: 保留最近30天的日志
- ✅ **分级记录**: 应用日志 + 错误日志分离
- ✅ **详细追踪**: 包含时间、文件、行号、异常堆栈
- ✅ **UTF-8编码**: 完美支持中文日志

## 📁 日志文件位置

```
logs/
├── app.log              # 今天的应用日志 (INFO级别及以上)
├── app.log.2025-10-01   # 历史应用日志
├── error.log            # 今天的错误日志 (ERROR级别及以上)
└── error.log.2025-10-01 # 历史错误日志
```

## 🔍 查看日志

### 方法1: 使用日志查看工具 (推荐)

```bash
./view_logs.sh
```

交互式菜单包含:
1. 实时应用日志
2. 实时错误日志
3. 查看今天的应用日志
4. 查看今天的错误日志
5. 列出所有日志文件
6. 搜索日志

### 方法2: 直接命令

```bash
# 实时查看应用日志
tail -f logs/app.log

# 实时查看错误日志
tail -f logs/error.log

# 查看最近50行
tail -n 50 logs/app.log

# 搜索关键词
grep "TTS" logs/app.log

# 搜索错误
grep "ERROR" logs/app.log --color

# 查看特定日期的日志
cat logs/app.log.2025-10-01
```

## 📊 日志级别

日志按严重程度分为5个级别：

| 级别 | 用途 | 示例 |
|------|------|------|
| **DEBUG** | 调试信息 | 请求payload详情、流式chunk内容 |
| **INFO** | 一般信息 | API请求、服务启动、操作完成 |
| **WARNING** | 警告信息 | JSON解析失败、资源即将耗尽 |
| **ERROR** | 错误信息 | API调用失败、异常处理 |
| **CRITICAL** | 严重错误 | 系统崩溃、数据丢失 |

## 📝 日志格式

```
2025-10-02 12:18:30 - ai_gateway - INFO - main.py:22 - Starting AI Gateway application
│                    │            │      │           │
│                    │            │      │           └─ 日志消息
│                    │            │      └─────────── 文件名:行号
│                    │            └────────────────── 日志级别
│                    └─────────────────────────────── Logger名称
└──────────────────────────────────────────────────── 时间戳
```

## 🔧 日志配置

日志系统配置在 `app/core/logger.py`：

```python
# 日志轮转设置
when="midnight"       # 午夜轮转
interval=1           # 每1天
backupCount=30       # 保留30天
```

修改这些参数可以调整日志行为。

## 🎯 常见场景

### 1. 调试TTS问题

```bash
# 查看TTS相关日志
grep "TTS" logs/app.log

# 查看TTS错误
grep "TTS" logs/error.log
```

### 2. 监控API请求

```bash
# 实时监控所有请求
tail -f logs/app.log | grep "request"

# 查看失败的请求
grep "ERROR" logs/app.log | grep "request"
```

### 3. 分析错误

```bash
# 查看所有错误
cat logs/error.log

# 查看包含堆栈的错误
grep -A 10 "Traceback" logs/error.log
```

### 4. 性能分析

```bash
# 查看慢请求 (假设有时间记录)
grep "duration" logs/app.log | awk '$NF > 1000'
```

## ⚠️ 注意事项

1. **磁盘空间**: 日志会占用磁盘空间，注意监控
   ```bash
   du -sh logs/
   ```

2. **清理旧日志**: 超过30天的日志会自动删除

3. **日志级别**: 生产环境建议设置为INFO，开发环境可用DEBUG
   ```python
   # 在 app/core/logger.py 修改
   logger.setLevel(logging.DEBUG)  # 开发环境
   logger.setLevel(logging.INFO)   # 生产环境
   ```

4. **敏感信息**: 不要记录密码、API密钥等敏感信息

## 📊 日志分析工具推荐

- **grep**: 文本搜索
- **awk**: 数据提取和分析
- **sed**: 文本处理
- **tail**: 实时监控
- **jq**: JSON日志解析 (如果使用JSON格式)
- **Grafana Loki**: 日志聚合和可视化
- **ELK Stack**: 企业级日志分析

## 🔗 相关文件

- `app/core/logger.py` - 日志系统配置
- `view_logs.sh` - 日志查看工具
- `logs/` - 日志文件目录

---

**提示**: 遇到问题时，始终先查看日志！日志是诊断问题的第一手资料。
