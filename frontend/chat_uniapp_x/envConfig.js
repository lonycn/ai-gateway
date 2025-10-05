// envConfig.js - 环境配置文件
// AI Gateway 项目环境配置

export const envConfig = {
    // 基础配置
    NODE_ENV: "development", // development | production

    // API配置 - 根据环境切换
    API_BASE_URL: "http://localhost:8808", // 开发环境API地址

    // Mock配置 - 临时启用Mock模式测试UI
    // 注意：Mock模式使用模拟数据，不会真正调用后端API
    OPEN_MOKE: false, // false=正式模式，true=Mock模式
    USE_MOCK: false,
    MOCK_URL: "",

    // WebSocket配置
    WEBSOCKET_URL: "ws://localhost:8808",
    WS_CHAT_PATH: "/api/ws/chat", // ⚠️ 注意：路径包含 /api 前缀

    // Token存储key
    TOKEN_KEY: "ai_gateway_token",

    // 请求超时配置
    REQUEST_TIMEOUT: 60000, // 60秒
};

// 生产环境配置（可以通过构建工具切换）
if (envConfig.NODE_ENV === "production") {
    envConfig.API_BASE_URL = "https://your-domain.com";
    envConfig.WEBSOCKET_URL = "wss://your-domain.com";
}

export default envConfig;
