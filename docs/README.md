# 文档与开发指南

本目录包含项目的详细文档和开发指南。

## 📁 目录结构

```
docs/
├── README.md                          # 本文件
├── LOGGING_GUIDE.md                   # 日志系统使用指南
├── python-sdk-refactor-guide.md       # Python SDK 重构指南
└── demo/                              # 演示文件和示例
```

## 📖 文档列表

### 开发指南

- **[LOGGING_GUIDE.md](./LOGGING_GUIDE.md)** - 日志系统配置和使用指南
  - 日志配置说明
  - 日志级别设置
  - 日志格式化
  - 日志轮转策略

- **[python-sdk-refactor-guide.md](./python-sdk-refactor-guide.md)** - Python SDK 重构指南
  - SDK 架构设计
  - 代码重构建议
  - 最佳实践

### 演示文件

- **demo/** - 示例代码和演示文件
  - 包含项目的演示代码
  - 测试用例示例

## 📝 注意事项

⚠️ **本目录已在 `.gitignore` 中配置为忽略**，不会被提交到 Git 仓库。

本目录主要用于存放：
- 开发过程中的临时文档
- 内部开发指南
- 实验性功能说明
- 已废弃的文档

如需在项目中公开分享某些文档，请将其移至项目根目录或其他合适位置。
