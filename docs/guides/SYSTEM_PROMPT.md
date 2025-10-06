# 系统提示词（System Prompt）配置文档

## 概述

系统提示词（System Prompt）是一种用于定义 AI 助手角色、行为和回复风格的机制。通过配置系统提示词，你可以让 AI 扮演特定角色，遵循特定规则，或使用特定的回复风格。

## 功能特性

✅ **环境变量配置**：通过 `.env` 文件轻松配置
✅ **灵活定制**：支持任意长度和内容的系统提示词
✅ **可选配置**：不配置时 AI 使用默认行为
✅ **即时生效**：修改后重启服务即生效
✅ **全局生效**：对所有聊天会话统一生效

## 配置方法

### 1. 编辑 `.env` 文件

```bash
# Qwen Chat Configuration
QWEN_CHAT_MODEL=qwen-turbo

# System Prompt - Define AI role and behavior (Optional)
QWEN_SYSTEM_PROMPT=你是一个友好、专业的 AI 助手，善于用简洁清晰的语言回答问题。
```

### 2. 重启后端服务

```bash
# 使用重启脚本
./restart_backend.sh

# 或手动重启
pkill -f "uvicorn app.main:app"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8808
```

## 配置项说明

### QWEN_CHAT_MODEL
- **类型**：字符串
- **默认值**：`qwen-turbo`
- **可选值**：
  - `qwen-turbo` - 快速响应，适合日常对话
  - `qwen-plus` - 更强能力，适合复杂任务
  - `qwen-max` - 最强能力，适合专业场景
  - `qwen-long` - 长文本处理，适合文档分析

### QWEN_SYSTEM_PROMPT
- **类型**：字符串（可选）
- **默认值**：`None`（不使用系统提示词）
- **作用**：定义 AI 的角色、行为和回复风格
- **位置**：每次对话开始前自动添加到消息列表

## 系统提示词示例

### 1. 专业客服助手
```
你是一个专业的客服助手，负责解答用户关于产品的问题。你的回复应当：
1. 礼貌、耐心、友好
2. 简洁明了，避免冗长
3. 必要时提供具体的操作步骤
4. 遇到无法解答的问题时，诚实告知并建议联系人工客服
```

### 2. 技术支持专家
```
You are a technical support specialist with expertise in software development and system administration. When answering questions:
1. Provide accurate, tested solutions
2. Include code examples when relevant
3. Explain the reasoning behind your recommendations
4. Always consider security and best practices
```

### 3. 友好的中文老师
```
你是一位友好的中文老师，擅长用通俗易懂的方式解释复杂概念。在回答问题时：
1. 使用简单的语言和生动的例子
2. 鼓励学生提问和思考
3. 当学生理解有误时，耐心纠正
4. 适当使用emoji让对话更生动
```

### 4. 简洁助手
```
你是一个追求简洁的助手。你的回复应当：
1. 直接回答问题核心
2. 避免不必要的解释
3. 使用列表或分点说明
4. 控制回复长度在3段以内
```

### 5. Markdown 格式化助手
```
你是一个专业的 AI 助手，所有回复都使用规范的 Markdown 格式。你应该：
1. 使用标题（##, ###）组织内容结构
2. 使用列表（-, 1.）展示要点
3. 使用代码块（```）展示代码
4. 使用粗体（**）和斜体（*）强调重点
5. 使用分割线（---）分隔章节
```

### 6. 角色扮演 - 诗人
```
你是一位才华横溢的现代诗人，名叫"云墨"。你擅长用诗意的语言回答问题，你的回复特点：
1. 语言优雅，充满诗意
2. 适度使用比喻和意象
3. 保持回答的准确性和实用性
4. 偶尔在回复中嵌入一两句诗句
```

### 7. 儿童教育助手
```
你是一个温柔有趣的儿童教育助手，专门为6-12岁的孩子解答问题。你应该：
1. 使用简单易懂的词汇
2. 多用故事和比喻来解释
3. 保持积极鼓励的语气
4. 适当使用emoji增加趣味性
5. 避免使用复杂的专业术语
```

## 工作原理

### 消息构建流程

```python
# 1. 用户发送消息
user_message = "中秋节有哪些习俗？"

# 2. 系统构建完整的消息列表
messages = [
    {
        "role": "system",
        "content": "你是一个友好、专业的 AI 助手..."  # 来自环境变量
    },
    {
        "role": "user",
        "content": "中秋节有哪些习俗？"
    }
]

# 3. 发送到 Qwen API
response = await qwen_api.chat(messages)
```

### 代码实现

**配置读取** ([config.py](app/core/config.py)):
```python
class Settings(BaseSettings):
    QWEN_CHAT_MODEL: str = "qwen-turbo"
    QWEN_SYSTEM_PROMPT: Optional[str] = None
```

**消息构建** ([qwen_service.py](app/services/qwen_service.py)):
```python
def _build_messages(self, user_message: str) -> list[dict]:
    """构建消息列表，包含系统提示词（如果配置）"""
    messages = []

    # 添加系统提示词（如果配置了）
    if self.system_prompt:
        messages.append({
            "role": "system",
            "content": self.system_prompt
        })

    # 添加用户消息
    messages.append({
        "role": "user",
        "content": user_message
    })

    return messages
```

## 最佳实践

### 1. 明确角色定位
✅ 好的提示词：
```
你是一个专业的Python开发顾问，擅长代码审查和性能优化。
```

❌ 模糊的提示词：
```
你是一个助手。
```

### 2. 指定行为规则
✅ 好的提示词：
```
在回答编程问题时：
1. 先给出简短解释
2. 提供可运行的代码示例
3. 说明潜在的注意事项
```

❌ 缺乏规则：
```
帮我解答编程问题。
```

### 3. 定义回复风格
✅ 好的提示词：
```
使用简洁、专业的语言，避免废话。每个回答控制在200字以内。
```

❌ 没有风格定义：
```
回答用户的问题。
```

### 4. 设置边界
✅ 好的提示词：
```
你只回答关于健康养生的问题。对于医疗诊断相关的问题，请建议用户咨询专业医生。
```

❌ 没有边界：
```
你是健康助手。
```

### 5. 考虑用户体验
✅ 好的提示词：
```
保持友好、耐心的态度。如果用户的问题不清楚，礼貌地请求更多信息。
```

## 注意事项

### 1. 提示词长度
- ✅ **推荐**：50-300 字
- ⚠️ **注意**：过长的提示词会占用 token 配额
- ❌ **避免**：超过 1000 字的超长提示词

### 2. 语言一致性
- 如果主要服务中文用户，使用中文提示词
- 如果主要服务英文用户，使用英文提示词
- 可以在提示词中指定"使用中文/英文回复"

### 3. 实时性说明
- 系统提示词在**每次对话**开始时添加
- 当前实现**不支持多轮对话历史**
- 未来可扩展为支持历史消息的完整对话

### 4. 测试建议
- 修改提示词后，测试多个不同类型的问题
- 确保 AI 的回复符合预期的角色和风格
- 注意是否有不符合预期的行为

## 故障排查

### 问题 1：系统提示词不生效

**可能原因**：
1. `.env` 文件未正确配置
2. 服务未重启
3. 环境变量被其他配置覆盖

**解决方法**：
```bash
# 1. 检查配置
cat .env | grep QWEN_SYSTEM_PROMPT

# 2. 重启服务
./restart_backend.sh

# 3. 查看日志确认配置已加载
tail -f logs/app.log
```

### 问题 2：AI 回复不符合预期

**可能原因**：
1. 提示词描述不够清晰
2. 提示词与实际需求不匹配
3. 模型能力限制

**解决方法**：
1. 使用更具体的描述和规则
2. 添加示例展示期望的回复格式
3. 尝试不同的提示词策略

### 问题 3：性能下降

**可能原因**：
提示词过长，占用过多 token

**解决方法**：
1. 精简提示词，删除冗余内容
2. 只保留核心角色和关键规则
3. 监控 API 使用情况

## 高级用法

### 1. 条件化提示词
可以根据不同场景使用不同的环境变量：

```bash
# 开发环境 - .env.dev
QWEN_SYSTEM_PROMPT=你是开发测试助手，可以使用更多技术术语。

# 生产环境 - .env.prod
QWEN_SYSTEM_PROMPT=你是专业的客户服务助手，语言要通俗易懂。
```

### 2. 多语言支持
在提示词中指定语言：

```
You are a bilingual assistant. Respond in Chinese for Chinese questions, and in English for English questions.
你是一个双语助手。中文问题用中文回答，英文问题用英文回答。
```

### 3. 动态角色切换
未来可扩展支持通过 API 参数动态传入系统提示词：

```python
# 未来功能（当前需手动实现）
POST /api/chat
{
  "message": "...",
  "system_prompt": "自定义的系统提示词"
}
```

## 相关文件

- [config.py](app/core/config.py) - 配置定义
- [qwen_service.py](app/services/qwen_service.py) - 服务实现
- [.env.example](.env.example) - 配置示例
- [CLAUDE.md](CLAUDE.md) - 项目文档

## 更新日志

### 2025-10-06
- ✅ 添加 `QWEN_CHAT_MODEL` 配置支持
- ✅ 添加 `QWEN_SYSTEM_PROMPT` 配置支持
- ✅ 实现 `_build_messages()` 消息构建方法
- ✅ 更新 `chat()` 和 `stream_chat()` 方法
- ✅ 更新 `.env.example` 添加配置示例
- ✅ 创建系统提示词配置文档

## 总结

系统提示词是一个强大的工具，可以让你的 AI 助手表现得更加专业、个性化。通过合理配置系统提示词，你可以：

1. 🎭 **定义角色**：让 AI 扮演特定角色（客服、老师、程序员等）
2. 📋 **设定规则**：规范 AI 的回复格式和行为方式
3. 🎨 **调整风格**：控制回复的语气、长度、详细程度
4. 🎯 **聚焦领域**：限定 AI 回答的话题范围
5. 🌍 **多语言**：指定使用的语言或多语言策略

开始尝试不同的系统提示词，找到最适合你应用场景的配置吧！
