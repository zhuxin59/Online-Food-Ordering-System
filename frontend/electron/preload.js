import { contextBridge, ipcRenderer } from 'electron'

// 向渲染进程暴露安全的API
contextBridge.exposeInWorld('electronAPI', {
  // 平台信息
  platform: process.platform,
  isDev: process.env.NODE_ENV === 'development',

  // 应用信息
  getAppVersion: () => ipcRenderer.invoke('get-app-version'),

  // 系统操作
  openExternal: (url) => ipcRenderer.invoke('open-external', url),

  // 后端状态
  restartBackend: () => ipcRenderer.invoke('restart-backend')
})