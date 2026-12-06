const { app, BrowserWindow, Menu, session, shell } = require('electron');
const path = require('path');

function configureYouTubeEmbedHeaders() {
  const filter = {
    urls: [
      'https://*.youtube-nocookie.com/*',
      'https://*.youtube.com/*',
      'https://*.googlevideo.com/*',
    ],
  };
  session.defaultSession.webRequest.onBeforeSendHeaders(filter, (details, callback) => {
    const headers = { ...details.requestHeaders };
    headers['Referer'] = 'https://acci-os.app/';
    headers['Origin'] = 'https://acci-os.app';
    callback({ requestHeaders: headers });
  });
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1360,
    height: 860,
    minWidth: 1024,
    minHeight: 680,
    title: 'ACCI OS — FY BCA Semester I',
    backgroundColor: '#F6F4EF',
    icon: path.join(__dirname, '..', 'build', 'icon.png'),
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  Menu.setApplicationMenu(null);

  win.webContents.setWindowOpenHandler(({ url }) => {
    // Keep YouTube embed click-throughs blocked inside Focus Mode
    if (/youtube\.com|youtu\.be/i.test(url)) {
      return { action: 'deny' };
    }
    shell.openExternal(url);
    return { action: 'deny' };
  });

  const distIndex = path.join(__dirname, '..', 'dist', 'index.html');
  win.loadFile(distIndex);
}

app.whenReady().then(() => {
  configureYouTubeEmbedHeaders();
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
