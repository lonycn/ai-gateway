# AI Gateway - UniApp X 客户端

基于 uni-app x 和 **byt-ai-agent-uni 插件**开发的多模态 AI 对话客户端，支持文字和语音交互。

## ✨ 功能特性

- 🤖 **智能对话**: 基于 Qwen 模型的 AI 对话
- 💬 **文字聊天**: 支持文字输入和流畅对话
- 🎤 **语音识别**: 实时语音转文字 (ASR)
- 🔊 **语音合成**: 17种多语言音色 (TTS)
- 📱 **跨平台**: 支持 H5、小程序、APP 多端部署
- 💾 **历史记录**: 本地存储对话历史
- 🎨 **精美UI**: 使用 byt-ai-agent-uni 专业对话组件
- 🔌 **插件化**: 基于成熟的开源插件，快速集成

## 📋 技术栈

- **框架**: uni-app x (基于 Vue 3)
- **语言**: UTS (uni TypeScript)
- **UI组件**: [byt-ai-agent-uni](https://ext.dcloud.net.cn/plugin?id=22507) - 专业AI对话组件
- **后端**: AI Gateway (FastAPI + Qwen)
- **API**: RESTful API

## 🚀 快速开始

### 1. 环境要求

- HBuilderX 4.0+ (推荐使用最新版本)
- Node.js 16+
- AI Gateway 后端服务已启动 (默认端口: 8808)

### 2. 安装项目

```bash
# 克隆项目
cd frontend/chat_uniapp_x

# 使用 HBuilderX 打开项目
# 或者通过命令行启动
```

### 3. 配置后端地址

编辑 `envConfig.js` 文件，配置后端 API 地址：

```javascript
export const envConfig = {
  // 开发环境
  API_BASE_URL: 'http://localhost:8808',

  // 生产环境（部署时修改）
  // API_BASE_URL: 'https://your-domain.com',
};
```

### 4. 运行项目

#### H5 端运行

1. 在 HBuilderX 中打开项目
2. 点击"运行" -> "运行到浏览器" -> "Chrome"
3. 浏览器自动打开 `http://localhost:8080`

#### 小程序运行

1. 点击"运行" -> "运行到小程序模拟器" -> "微信开发者工具"
2. 确保微信开发者工具已安装并登录
3. 在微信开发者工具中预览效果

#### APP 运行

1. 连接真机或启动模拟器
2. 点击"运行" -> "运行到手机或模拟器"
3. 选择对应设备运行

## 📱 页面说明

### 首页 (`pages/index/index.uvue`)

- 应用介绍和功能展示
- 健康检查（自动检测后端服务状态）
- 跳转到对话页面

### 对话页 (`pages/chat/chat.uvue`)

使用 **byt-ai-agent-uni** 专业对话组件，功能包括：

- **文字对话**
  - 实时发送文字消息
  - AI 智能回复
  - 消息历史滚动
  - 推荐问题快速提问

- **语音对话**
  - 语音录音输入
  - 自动语音识别 (ASR)
  - AI 语音回复 (TTS)
  - 17种音色可选
  - 音频播放控制

- **UI特性**
  - 欢迎语和头像
  - 渐变背景
  - 消息气泡
  - 加载动画
  - 响应式布局

## 🔧 项目结构

```
chat_uniapp_x/
├── pages/                    # 页面文件
│   ├── index/               # 首页
│   │   └── index.uvue      # 欢迎页和功能介绍
│   └── chat/                # 对话页
│       └── chat.uvue       # 🎯 使用 byt-dialogue 组件
├── service/                 # 服务层
│   ├── request.js          # 统一请求封装
│   └── api/
│       └── ai-agent.js     # 🎯 API 适配层（适配插件接口）
├── uni_modules/            # uni-app 插件
│   └── byt-ai-agent-uni/  # 🎯 AI 智能体插件（核心组件）
│       ├── components/     # 组件库
│       │   ├── agent-dialogue/
│       │   │   └── byt-dialogue/  # 主对话组件
│       │   ├── core/       # 核心组件（气泡、输入框等）
│       │   └── ...
│       ├── common/         # 公共模块
│       ├── utils/          # 工具函数
│       └── readme.md       # 插件文档
├── static/                 # 静态资源
├── envConfig.js           # 🎯 环境配置（插件和项目共用）
├── uni.scss               # 🎯 全局样式（已引入插件样式）
├── pages.json             # 页面配置
├── manifest.json          # 应用配置
├── README.md              # 项目说明
├── QUICKSTART.md          # 快速开始
├── INTEGRATION.md         # 🎯 组件集成说明
└── App.uvue              # 应用入口
```

**重要文件说明**:
- 🎯 标记的文件是核心配置文件
- `byt-ai-agent-uni/` 是引入的专业对话组件
- `service/api/ai-agent.js` 负责将插件 API 适配到我们的后端

## 🌐 API 接口说明

### 对话接口

```javascript
// 发送文字消息
POST /api/chat
{
  "message": "你好",
  "stream": false
}

// 流式对话（暂不支持）
POST /api/chat/stream
{
  "message": "你好",
  "stream": true
}
```

### 语音识别

```javascript
// 上传音频文件识别
POST /api/asr/upload
FormData: {
  file: <audio_file>
}

// 返回
{
  "code": 200,
  "data": {
    "text": "识别的文字内容",
    "transcript": "识别的文字内容"
  }
}
```

### 语音合成

```javascript
// 语音合成
POST /api/voice
{
  "text": "要合成的文字",
  "voice": "Cherry",
  "streaming": false,
  "speed": 1.0,
  "volume": 50
}

// 返回
{
  "code": 200,
  "data": {
    "audio_url": "http://..."
  }
}
```

## 🎨 可用语音列表

支持 17 种多语言音色：

**通用多语言**:
- `Cherry` (芊悦) - 阳光积极小姐姐 [默认]
- `Ethan` (晨煦) - 阳光温暖活力男声
- `Jennifer` (詹妮弗) - 品牌级美语女声
- `William` (威廉) - 经典英式男声
- `Alice` (艾丽丝) - 温柔知性女声
- `Bob` (鲍勃) - 成熟稳重男声
- `Emma` (艾玛) - 活泼开朗女声
- `Frank` (弗兰克) - 专业播音男声
- `Grace` (格蕾丝) - 优雅气质女声
- `Henry` (亨利) - 磁性低音男声
- `Isabella` (伊莎贝拉) - 甜美少女音
- `Jackson` (杰克逊) - 青年阳光男声
- `Kimberly` (金伯莉) - 职场女性音
- `Lucas` (卢卡斯) - 少年清澈男声
- `Mia` (米娅) - 温馨邻家女孩音
- `Noah` (诺亚) - 沉稳商务男声
- `Olivia` (奥利维亚) - 知性成熟女声

## 🔧 本地存储

应用使用 uni.storage 存储以下数据：

- `chat_history`: 对话历史记录
- `chat_session_id`: 当前会话ID
- `ai_gateway_token`: 认证 Token（如需要）

## 🐛 常见问题

### 1. 无法连接后端服务

**问题**: 提示"无法连接到服务器"

**解决**:
- 确认后端服务已启动（`python -m uvicorn app.main:app --reload --port 8808`）
- 检查 `envConfig.js` 中的 API 地址是否正确
- H5 端需要配置跨域，或使用代理

### 2. 录音功能无法使用

**问题**: 点击录音按钮没有反应

**解决**:
- 检查是否授予了麦克风权限
- 真机测试时需要在 manifest.json 中配置权限
- 小程序需要在后台配置录音权限

### 3. 语音播放失败

**问题**: AI 回复后无法播放语音

**解决**:
- 检查后端 TTS 服务是否正常
- 确认返回的 audio_url 可访问
- 小程序需要配置 downloadFile 和 playAudio 权限

### 4. H5 跨域问题

**问题**: H5 端请求 API 提示跨域错误

**解决方案 1** - 后端配置 CORS（已配置）:
```python
# app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**解决方案 2** - 配置开发代理:
在 HBuilderX 的 `manifest.json` 中配置 H5 代理：
```json
{
  "h5": {
    "devServer": {
      "proxy": {
        "/api": {
          "target": "http://localhost:8808",
          "changeOrigin": true
        }
      }
    }
  }
}
```

## 📝 开发说明

### 添加新功能

1. 在 `service/api/ai-agent.js` 中添加 API 接口
2. 在对应页面中调用接口
3. 更新 UI 显示结果

### 修改样式

所有样式都在对应的 `.uvue` 文件的 `<style>` 标签中，使用标准 CSS 语法。

### 调试技巧

```javascript
// 在代码中添加日志
console.log('调试信息', data);

// 使用 uni.showToast 显示提示
uni.showToast({
  title: '提示信息',
  icon: 'none',
  duration: 2000
});

// 使用 uni.showModal 显示对话框
uni.showModal({
  title: '提示',
  content: '详细信息',
  success: (res) => {
    if (res.confirm) {
      console.log('用户点击确定');
    }
  }
});
```

## 🚀 部署说明

### 小程序部署

1. 在 HBuilderX 中点击"发行" -> "小程序-微信"
2. 填写小程序 AppID (在 manifest.json 中配置)
3. 上传到微信小程序后台
4. 提交审核

### H5 部署

1. 点击"发行" -> "网站-H5"
2. 构建完成后，将 `unpackage/dist/build/h5` 目录部署到服务器
3. 配置 Nginx 或其他 Web 服务器

### APP 部署

1. 点击"发行" -> "原生App-云打包"
2. 选择打包平台（Android/iOS）
3. 配置证书和签名
4. 提交云打包
5. 下载安装包

## 🔌 关于 byt-ai-agent-uni 插件

### 插件信息
- **名称**: byt-ai-agent-uni
- **官网**: https://ext.dcloud.net.cn/plugin?id=22507
- **作者**: 百叶桐科技
- **许可**: 开源插件

### 核心组件
- `<byt-dialogue>` - 主对话组件
- `<byt-dialogueFloating>` - 悬浮对话窗（H5/APP）

### 已集成功能
- ✅ 文字对话
- ✅ 语音识别 (ASR)
- ✅ 语音合成 (TTS)
- ✅ 推荐问题
- ✅ 消息历史
- ✅ 主题定制

### 未启用功能（需后端支持）
- ⏸️ WebSocket 实时通信
- ⏸️ 流式对话
- ⏸️ 深度思考
- ⏸️ 联网搜索

> 详细集成说明请查看 [INTEGRATION.md](./INTEGRATION.md)

## 📚 相关文档

- **快速开始**: [QUICKSTART.md](./QUICKSTART.md) - 5分钟快速上手
- **组件集成**: [INTEGRATION.md](./INTEGRATION.md) - 插件集成详解
- **插件文档**: `uni_modules/byt-ai-agent-uni/readme.md` - 插件官方文档
- **API文档**: http://localhost:8808/docs - 后端 API 文档

## 📄 许可证

MIT License

## 🙏 致谢

- [uni-app](https://uniapp.dcloud.net.cn/) - 跨平台应用开发框架
- [byt-ai-agent-uni](https://ext.dcloud.net.cn/plugin?id=22507) - 专业AI对话组件
- [DashScope](https://dashscope.aliyun.com/) - 阿里云模型服务
- [Qwen](https://qwen.ai/) - 通义千问大模型

## 📧 联系方式

如有问题，请：
1. 查看 [INTEGRATION.md](./INTEGRATION.md) 集成说明
2. 查看 [QUICKSTART.md](./QUICKSTART.md) 快速指南
3. 检查浏览器控制台和后端日志
4. 提交 Issue 或联系开发团队

---

**享受与 AI 的智能对话吧！** 🎉

**使用 byt-ai-agent-uni 专业组件 | Powered by AI Gateway**
