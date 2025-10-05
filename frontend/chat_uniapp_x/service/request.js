// service/request.js - 统一请求封装
import { envConfig } from '../envConfig.js';

/**
 * 统一请求方法
 * @param {String} url - 请求地址
 * @param {Object} options - 请求配置
 * @returns {Promise}
 */
function request(url, options = {}) {
  const {
    method = 'GET',
    data = {},
    header = {},
    timeout = envConfig.REQUEST_TIMEOUT,
    custom = {}
  } = options;

  // 构建完整URL
  const fullUrl = url.startsWith('http') ? url : `${envConfig.API_BASE_URL}${url}`;

  // 获取token
  const token = uni.getStorageSync(envConfig.TOKEN_KEY);

  // 构建请求头
  const requestHeader = {
    'Content-Type': 'application/json',
    ...header
  };

  // 如果有token，添加到请求头
  if (token) {
    requestHeader['Authorization'] = `Bearer ${token}`;
  }

  return new Promise((resolve, reject) => {
    uni.request({
      url: fullUrl,
      method: method,
      data: data,
      header: requestHeader,
      timeout: timeout,
      success: (res) => {
        // 处理响应
        if (res.statusCode === 200) {
          // 如果接口返回了标准格式 {code, message, data}
          if (res.data && typeof res.data === 'object') {
            if (res.data.code !== undefined) {
              if (res.data.code === 200 || res.data.code === 0) {
                resolve(res.data);
              } else {
                // 业务错误
                const errorMsg = res.data.message || '请求失败';
                if (custom.showErrorToast !== false) {
                  uni.showToast({
                    title: errorMsg,
                    icon: 'none',
                    duration: 2000
                  });
                }
                reject(new Error(errorMsg));
              }
            } else {
              // 直接返回数据
              resolve({
                code: 200,
                message: 'success',
                data: res.data
              });
            }
          } else {
            resolve({
              code: 200,
              message: 'success',
              data: res.data
            });
          }
        } else {
          // HTTP错误
          const errorMsg = `请求失败: ${res.statusCode}`;
          if (custom.showErrorToast !== false) {
            uni.showToast({
              title: errorMsg,
              icon: 'none',
              duration: 2000
            });
          }
          reject(new Error(errorMsg));
        }
      },
      fail: (err) => {
        console.error('请求失败:', err);
        const errorMsg = err.errMsg || '网络请求失败';
        if (custom.showErrorToast !== false) {
          uni.showToast({
            title: errorMsg,
            icon: 'none',
            duration: 2000
          });
        }
        reject(err);
      }
    });
  });
}

/**
 * GET请求
 */
request.get = function(url, data = {}, config = {}) {
  return request(url, {
    method: 'GET',
    data: data,
    ...config
  });
};

/**
 * POST请求
 */
request.post = function(url, data = {}, config = {}) {
  return request(url, {
    method: 'POST',
    data: data,
    ...config
  });
};

/**
 * 上传文件
 */
request.upload = function(url, filePath, formData = {}, config = {}) {
  const fullUrl = url.startsWith('http') ? url : `${envConfig.API_BASE_URL}${url}`;
  const token = uni.getStorageSync(envConfig.TOKEN_KEY);

  const header = {
    ...config.header
  };

  if (token) {
    header['Authorization'] = `Bearer ${token}`;
  }

  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: fullUrl,
      filePath: filePath,
      name: 'file',
      formData: formData,
      header: header,
      success: (res) => {
        if (res.statusCode === 200) {
          try {
            const data = JSON.parse(res.data);
            resolve(data);
          } catch (e) {
            resolve(res.data);
          }
        } else {
          reject(new Error(`上传失败: ${res.statusCode}`));
        }
      },
      fail: (err) => {
        console.error('上传失败:', err);
        reject(err);
      }
    });
  });
};

export default request;
