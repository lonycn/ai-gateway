import { defineConfig } from 'vite';
import uni from '@dcloudio/vite-plugin-uni';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [uni()],

  // SCSS 全局配置
  // css: {
  //   preprocessorOptions: {
  //     scss: {
  //       additionalData: `@import "@/common/styles/variables.scss";`
  //     }
  //   }
  // },

  // 服务器配置
  server: {
    port: 5173,
    host: '0.0.0.0',
    open: false,
  },

  // 构建配置
  build: {
    rollupOptions: {}
  }
});
