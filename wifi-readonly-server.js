// سرور محلی فقط-خواندنی برای اشتراک‌گذاری اطلاعات روی شبکه وای‌فای (بدون اجازه ویرایش)
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = process.env.PORT || 8787;
const DATA_FILE = path.join(__dirname, 'live_db.json');

if (!fs.existsSync(DATA_FILE)) {
  fs.writeFileSync(DATA_FILE, JSON.stringify({
    customers: [], products: [], sales: [], payments: [], expenses: [], settings: {}
  }, null, 2), 'utf8');
}

const server = http.createServer((req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  if (req.method === 'OPTIONS') {
    res.writeHead(204);
    return res.end();
  }

  // فقط متد GET مجاز است؛ هیچ مسیر ویرایشی وجود ندارد
  if (req.method === 'GET' && (req.url === '/api/data' || req.url === '/')) {
    try {
      const content = fs.readFileSync(DATA_FILE, 'utf8');
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
      return res.end(content);
    } catch (err) {
      res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
      return res.end(JSON.stringify({ error: 'Read failed' }));
    }
  }

  res.writeHead(405, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify({ error: 'Read-only server: modifications are not allowed' }));
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`RBC Read-Only Wi-Fi Server running at http://0.0.0.0:${PORT}/api/data`);
});
