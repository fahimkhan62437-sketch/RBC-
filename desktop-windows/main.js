const { app, BrowserWindow, Menu, session, ipcMain } = require('electron');
const path = require('path');
const fs = require('fs');

const appDataPath = path.join(app.getPath('appData'), 'RBC Company Offline');
app.setPath('userData', appDataPath);
const databaseFile = path.join(appDataPath, 'rbc-company-db.json');

function createWindow() {
  const win = new BrowserWindow({
    width: 1440,
    height: 920,
    minWidth: 980,
    minHeight: 680,
    backgroundColor: '#f1f5f9',
    title: 'RBC Company Offline',
    icon: path.join(__dirname, 'assets', 'icon.png'),
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
      preload: path.join(__dirname, 'preload.js'),
      spellcheck: false
    }
  });

  win.setMenuBarVisibility(true);
  win.loadFile(path.join(__dirname, 'www', 'index.html'));
}

ipcMain.handle('rbc-storage-load', async () => {
  try {
    return { ok: true, data: await fs.promises.readFile(databaseFile, 'utf8') };
  } catch (error) {
    if (error.code === 'ENOENT') return { ok: true, data: null };
    return { ok: false, error: error.message };
  }
});

ipcMain.handle('rbc-storage-save', async (_event, data) => {
  try {
    await fs.promises.mkdir(appDataPath, { recursive: true });
    const tempFile = `${databaseFile}.tmp`;
    await fs.promises.writeFile(tempFile, String(data), 'utf8');
    await fs.promises.rename(tempFile, databaseFile);
    return { ok: true };
  } catch (error) {
    return { ok: false, error: error.message };
  }
});

app.whenReady().then(() => {
  session.defaultSession.setPermissionRequestHandler((_webContents, _permission, callback) => callback(false));
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    {
      label: 'RBC',
      submenu: [
        { label: 'بازکردن برنامه', click: () => BrowserWindow.getAllWindows()[0]?.focus() },
        { type: 'separator' },
        { role: 'quit', label: 'خروج' }
      ]
    },
    {
      label: 'نمایش',
      submenu: [
        { role: 'reload', label: 'بارگذاری دوباره' },
        { role: 'toggleDevTools', label: 'ابزار توسعه‌دهنده' },
        { type: 'separator' },
        { role: 'resetZoom', label: 'اندازهٔ اصلی' },
        { role: 'zoomIn', label: 'بزرگ‌نمایی' },
        { role: 'zoomOut', label: 'کوچک‌نمایی' },
        { type: 'separator' },
        { role: 'togglefullscreen', label: 'تمام‌صفحه' }
      ]
    }
  ]));
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
