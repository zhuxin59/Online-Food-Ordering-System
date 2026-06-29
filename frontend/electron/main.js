import { app, BrowserWindow, Menu, Tray, shell, dialog } from 'electron'
import path from 'path'
import { spawn } from 'child_process'
import { fileURLToPath } from 'url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged

// 后端进程
let backendProcess = null
let mainWindow = null
let tray = null

// 启动后端服务
function startBackend() {
  if (isDev) {
    // 开发模式：后端已经单独运行
    return
  }

  // 生产模式：打包后启动后端
  const backendPath = path.join(path.dirname(app.getAppPath()), 'backend', 'app.py')
  const pythonPath = 'python' // 或指定 Python 路径

  backendProcess = spawn(pythonPath, [backendPath], {
    cwd: path.dirname(backendPath),
    windowsHide: true
  })

  backendProcess.on('error', (err) => {
    console.error('后端启动失败:', err)
  })
}

// 创建主窗口
function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 900,
    minHeight: 600,
    title: '网上售饭系统',
    icon: path.join(__dirname, 'icon.ico'),
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true
    },
    show: false
  })

  // 窗口准备好后显示
  mainWindow.once('ready-to-show', () => {
    mainWindow.show()
  })

  if (isDev) {
    mainWindow.loadURL('http://localhost:3000')
    mainWindow.webContents.openDevTools()
  } else {
    mainWindow.loadFile(path.join(__dirname, '..', 'dist', 'index.html'))
  }

  // 处理外部链接
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url)
    return { action: 'deny' }
  })

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

// 创建系统托盘
function createTray() {
  tray = new Tray(path.join(__dirname, 'icon.ico'))

  const contextMenu = Menu.buildFromTemplate([
    { label: '显示主窗口', click: () => mainWindow?.show() },
    { label: '重启后端', click: restartBackend },
    { type: 'separator' },
    { label: '退出', click: () => app.quit() }
  ])

  tray.setToolTip('网上售饭系统')
  tray.setContextMenu(contextMenu)

  tray.on('double-click', () => {
    mainWindow?.show()
  })
}

// 重启后端
function restartBackend() {
  if (backendProcess) {
    backendProcess.kill()
  }
  startBackend()
  dialog.showMessageBox(mainWindow, {
    type: 'info',
    title: '提示',
    message: '后端服务已重启'
  })
}

// 应用退出时清理
function cleanup() {
  if (backendProcess) {
    backendProcess.kill()
    backendProcess = null
  }
  if (tray) {
    tray.destroy()
    tray = null
  }
}

// 应用就绪
app.whenReady().then(() => {
  startBackend()
  createWindow()
  createTray()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
})

// 所有窗口关闭
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

// 应用退出前
app.on('before-quit', cleanup)

// 处理未捕获的异常
process.on('uncaughtException', (err) => {
  console.error('未捕获异常:', err)
})