// Local preview only — not deployed (public/ is the deploy root).
const http = require('http');
const fs = require('fs');
const path = require('path');
const ROOT = '/private/tmp/claude-501/-Users-ahadkhot-Documents-Claude/2aa52f5d-78cf-4639-8f04-b0ba4a0f930e/scratchpad/peppin-zip/peppin-sites';
http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0]);
  let file = path.join(ROOT, url === '/' ? 'index.html' : url);
  if (!file.startsWith(ROOT)) { res.writeHead(403).end('forbidden'); return; }
  fs.readFile(file, (err, buf) => {
    if (err) { res.writeHead(404, {'content-type':'text/plain'}).end('404'); return; }
    const ext = path.extname(file);
    const types = {'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml','.png':'image/png'};
    res.writeHead(200, {'content-type': types[ext] || 'application/octet-stream'}).end(buf);
  });
}).listen(4322, () => console.log('preview on http://localhost:4321'));
