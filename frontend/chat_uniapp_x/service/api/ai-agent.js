// service/api/ai-agent.js - AI Gateway API 接口封装
// 提供对话、语音合成、语音识别等 API 的统一访问

import request from '../request.js';

/**
 * 获取历史对话消息列表
 * TODO: 后端需要实现完整的历史记录接口
 *
 * @param {Object} data - 查询参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatHistoryList = (data, config = {}) => {
  // TODO: 后端需要实现历史记录接口
  // 暂时返回空列表，允许插件正常工作
  return Promise.resolve({
    code: 200,
    message: 'success',
    data: {
      list: [],
      total: 0,
      pageNum: 1,
      pageSize: 20
    }
  });
};

/**
 * 获取语音识别的token
 * 我们的后端不需要单独的token，直接返回成功
 *
 * @param {Object} data - 请求参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatAudioToken = (data, config = {}) => {
  // 我们的API不需要单独的语音token
  return Promise.resolve({
    code: 200,
    message: 'success',
    data: {
      token: 'not-required'
    }
  });
};

/**
 * 清除chatGPT的上下文内容
 * 本地实现，清除本地缓存
 *
 * @param {Object} data - 清除参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatClearMessage = (data, config = {}) => {
  // 清除本地消息缓存
  try {
    uni.removeStorageSync('chat_history');
    uni.removeStorageSync('chat_session_id');
    return Promise.resolve({
      code: 200,
      message: '清除成功',
      data: true
    });
  } catch (e) {
    return Promise.reject(new Error('清除失败'));
  }
};

/**
 * 获取打开一个新的对话的historyId
 * 生成一个新的会话ID
 *
 * @param {Object} data - 创建参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatOpenNewHistory = (data, config = {}) => {
  // 生成新的会话ID
  const historyId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);

  // 保存到本地
  uni.setStorageSync('chat_session_id', historyId);

  return Promise.resolve({
    code: 200,
    message: 'success',
    data: {
      historyId: historyId,
      createTime: new Date().toISOString()
    }
  });
};

/**
 * 获取所有常问问题
 * 返回预设的常见问题
 *
 * @param {Object} data - 查询参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatGuessProblem = (data, config = {}) => {
  // 返回预设的常见问题
  const problems = [
    { id: 1, btnName: '功能介绍', text: '你能做什么？', category: 'intro' },
    { id: 2, btnName: '功能介绍', text: '你支持哪些语音？', category: 'intro' },
    { id: 3, btnName: '使用帮助', text: '如何使用语音对话？', category: 'help' },
    { id: 4, btnName: '使用帮助', text: '支持哪些语言？', category: 'help' },
    { id: 5, btnName: '快速测试', text: '给我讲个笑话', category: 'test' },
    { id: 6, btnName: '快速测试', text: '今天天气怎么样？', category: 'test' }
  ];

  return Promise.resolve({
    code: 200,
    message: 'success',
    data: problems
  });
};

/**
 * 对话列表
 * 获取会话列表
 *
 * @param {Object} data - 查询参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatSessionList = (data, config = {}) => {
  // TODO: 后端需要实现会话列表接口
  // 暂时返回空列表
  return Promise.resolve({
    code: 200,
    message: 'success',
    data: {
      list: [],
      total: 0
    }
  });
};

/**
 * 新智能体列表
 * 返回可用的AI智能体列表
 *
 * @param {Object} data - 查询参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatTechnologyList = (data, config = {}) => {
  // 返回我们的AI Gateway支持的"智能体"
  const agents = [
    {
      id: 'qwen-turbo',
      name: 'Qwen通用助手',
      description: '基于Qwen模型的通用对话助手',
      avatar: '',
      modelName: 'qwen-turbo',
      isDefault: true
    }
  ];

  return Promise.resolve({
    code: 200,
    message: 'success',
    data: agents
  });
};

/**
 * 获取智能体列表详情
 *
 * @param {Object} data - 查询参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatTechnologyDetail = (data, config = {}) => {
  const agentDetail = {
    id: data.agentId || 'qwen-turbo',
    name: 'Qwen通用助手',
    description: '基于Qwen模型的通用对话助手，支持文字和语音交互',
    avatar: '',
    modelName: 'qwen-turbo',
    capabilities: ['文字对话', '语音识别', '语音合成'],
    voices: [
      'Cherry', 'Ethan', 'Jennifer', 'William', 'Alice', 'Bob',
      'Emma', 'Frank', 'Grace', 'Henry', 'Isabella', 'Jackson',
      'Kimberly', 'Lucas', 'Mia', 'Noah', 'Olivia'
    ],
    isDefault: true
  };

  return Promise.resolve({
    code: 200,
    message: 'success',
    data: agentDetail
  });
};

/**
 * 获取默认智能体
 *
 * @param {Object} data - 查询参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchGetDefaultAgent = (data, config = {}) => {
  const defaultAgent = {
    id: 'qwen-turbo',
    name: 'Qwen通用助手',
    description: '基于Qwen模型的通用对话助手',
    avatar: '',
    modelName: 'qwen-turbo',
    isDefault: true
  };

  return Promise.resolve({
    code: 200,
    message: 'success',
    data: defaultAgent
  });
};

/**
 * 获取智能体详情
 *
 * @param {Object} data - 查询参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchGetAgentDetail = (data, config = {}) => {
  return fetchChatTechnologyDetail(data, config);
};

/**
 * 语音识别接口（适配到AI Gateway的ASR接口）
 *
 * @param {Object} data - 语音数据 {file: base64或文件路径}
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchBaiduAudioRecognition = (data, config = {}) => {
  // 适配到我们的 /api/asr/recognize 接口
  return request.post('/api/asr/recognize', {
    audio_data: data.file,
    format: data.format || 'mp3',
    sample_rate: data.sampleRate || 16000
  }, {
    timeout: 60000,
    custom: {
      showErrorToast: true,
      ...config.custom
    },
    ...config
  });
};

/**
 * 创建对话会话
 *
 * @param {Object} data - 创建参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const fetchChatCreateSession = (data, config = {}) => {
  // 生成新的会话ID
  const sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);

  // 保存到本地
  uni.setStorageSync('chat_session_id', sessionId);

  return Promise.resolve({
    code: 200,
    message: 'success',
    data: {
      sessionId: sessionId,
      agentId: data.agentId || 'qwen-turbo',
      createTime: new Date().toISOString()
    }
  });
};

/**
 * ======== 实际使用的核心接口（对接AI Gateway后端） ========
 */

/**
 * 发送文字消息（非流式）
 * 对接 /api/chat 接口
 *
 * @param {Object} data - 消息数据 {message, sessionId}
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const sendChatMessage = (data, config = {}) => {
  return request.post('/api/chat', {
    message: data.message || data.text,
    stream: false
  }, {
    timeout: 60000,
    custom: {
      showErrorToast: true,
      ...config.custom
    },
    ...config
  });
};

/**
 * 发送文字消息（流式）
 * 对接 /api/chat/stream 接口
 * 注意：uniapp 的 uni.request 不直接支持 SSE 流式响应
 * 需要使用其他方案（如 WebSocket 或分段请求）
 *
 * @param {Object} data - 消息数据
 * @param {Function} onChunk - 流式数据回调
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const sendChatMessageStream = (data, onChunk, config = {}) => {
  // TODO: 实现流式接口适配
  // uniapp不直接支持SSE，暂时使用非流式接口
  return sendChatMessage(data, config);
};

/**
 * 语音合成接口
 * 对接 /api/voice 接口
 *
 * @param {Object} data - 合成参数 {text, voice, streaming}
 * @param {Object} config - 配置参数
 * @returns {Promise} 返回音频URL或base64
 */
export const synthesizeVoice = (data, config = {}) => {
  return request.post('/api/voice', {
    text: data.text,
    useRealAI: true,
    streaming: data.streaming || false,
    voice: data.voice || 'Cherry',
    speed: data.speed || 1.0,
    volume: data.volume || 50
  }, {
    timeout: 60000,
    custom: {
      showErrorToast: true,
      ...config.custom
    },
    ...config
  });
};

/**
 * 上传音频文件进行识别
 * 对接 /api/asr/upload 接口
 *
 * @param {String} filePath - 音频文件路径
 * @param {Object} data - 额外参数
 * @param {Object} config - 配置参数
 * @returns {Promise}
 */
export const uploadAudioFile = (filePath, data = {}, config = {}) => {
  return request.upload('/api/asr/upload', filePath, data, config);
};
