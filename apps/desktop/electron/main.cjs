const { app, BrowserWindow, Menu, session, shell } = require('electron');
const http = require('http');
const fs = require('fs');
const path = require('path');

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf',
};

let localServer = null;
let localOrigin = null;

/**
 * Serves the built SPA from `dist/` on a real local HTTP origin (`http://localhost:<PORT>`)
 * so YouTube IFrame API `origin: window.location.origin` and postMessage work identically
 * to production web without `file://` restrictions or mismatched Origin rewrites.
 */
function startLocalDistServer(distDir) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      try {
        const reqPath = decodeURIComponent((req.url || '/').split('?')[0]);
        let rel = reqPath.replace(/^\/+/, '');
        if (!rel) rel = 'index.html';
        let filePath = path.resolve(distDir, rel);

        // Path traversal guard + SPA fallback
        if (!filePath.startsWith(path.resolve(distDir))) {
          res.writeHead(403);
          res.end('Forbidden');
          return;
        }
        if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
          filePath = path.join(distDir, 'index.html');
        }
        const ext = path.extname(filePath).toLowerCase();
        const mime = MIME_TYPES[ext] || 'application/octet-stream';
        res.writeHead(200, {
          'Content-Type': mime,
          'Cache-Control': ext === '.html' ? 'no-cache' : 'public, max-age=3600',
        });
        fs.createReadStream(filePath).pipe(res);
      } catch {
        res.writeHead(500);
        res.end('Internal Error');
      }
    });

    server.on('error', reject);
    // Bind strictly to loopback 127.0.0.1 on an ephemeral port (0)
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address();
      const port = typeof addr === 'object' && addr ? addr.port : 0;
      localServer = server;
      localOrigin = `http://localhost:${port}`;
      resolve(localOrigin);
    });
  });
}

function configureYouTubeEmbedHeaders(originUrl) {
  const filter = {
    urls: [
      'https://*.youtube-nocookie.com/*',
      'https://*.youtube.com/*',
      'https://*.googlevideo.com/*',
    ],
  };
  session.defaultSession.webRequest.onBeforeSendHeaders(filter, (details, callback) => {
    const headers = { ...details.requestHeaders };
    // Never rewrite Origin (mismatched Origin breaks YouTube's postMessage API).
    // Only inject a fallback Referer matching our real local origin if missing.
    if (!headers['Referer'] && !headers['referer'] && originUrl) {
      headers['Referer'] = `${originUrl}/`;
    }
    callback({ requestHeaders: headers });
  });
}

async function createWindow() {
  const distDir = path.join(__dirname, '..', 'dist');
  const originUrl = localOrigin || (await startLocalDistServer(distDir));
  configureYouTubeEmbedHeaders(originUrl);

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
    // Strictly block external YouTube click-through tabs from opening
    if (/youtube\.com|youtube-nocookie\.com|youtu\.be/i.test(url)) {
      return { action: 'deny' };
    }
    shell.openExternal(url);
    return { action: 'deny' };
  });

  await win.loadURL(`${originUrl}/`);
}

app.whenReady().then(() => {
  void createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) void createWindow();
  });
});

app.on('before-quit', () => {
  if (localServer) {
    try {
      localServer.close();
    } catch {
      // ignore
    }
    localServer = null;
  }
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
