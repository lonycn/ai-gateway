import { defineConfig } from 'vite';
import uni from '@dcloudio/vite-plugin-uni';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [uni()],

  // SCSS 全局配置 - 自动导入 BEM mixins
  css: {
    preprocessorOptions: {
      scss: {
        // 在每个 SCSS 文件前自动导入 BEM mixins
        additionalData: `@import "@/uni_modules/byt-ai-agent-uni/index.scss";`
      }
    }
  },

  // 服务器配置
  server: {
    port: 5173,
    host: '0.0.0.0',
    open: false,
  },

  // 构建配置 - 减少警告输出
  build: {
    // 忽略第三方库的类型警告
    rollupOptions: {
      onwarn(warning, warn) {
        // 忽略 uni_modules 中的警告
        if (warning.id && warning.id.includes('uni_modules')) {
          return;
        }
        warn(warning);
      }
    }
  }
});
