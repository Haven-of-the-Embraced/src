const { createServer } = require('http');
const { parse } = require('url');
const next = require('next');
const { WebSocketServer } = require('ws');
const net = require('net');

const dev = process.env.NODE_ENV !== 'production';
const hostname = process.env.HOSTNAME || 'localhost';
const port = parseInt(process.env.PORT || '3000', 10);
const mudHost = process.env.MUD_HOST || '127.0.0.1';
const mudPort = parseInt(process.env.MUD_PORT || '2000', 10);
const mudProxyProtocol = process.env.MUD_PROXY_PROTOCOL === 'true';
const app = next({ dev, hostname, port });
const handle = app.getRequestHandler();

function getClientIp(req) {
  const remoteAddr = req?.socket?.remoteAddress || '';
  const isLoopback =
    remoteAddr === '127.0.0.1' ||
    remoteAddr === '::1' ||
    remoteAddr === '::ffff:127.0.0.1';

  let rawIp = remoteAddr;
  if (isLoopback) {
    const xRealIp = req?.headers?.['x-real-ip'];
    const xForwardedFor = req?.headers?.['x-forwarded-for'];
    if (typeof xRealIp === 'string' && xRealIp.trim()) {
      rawIp = xRealIp.trim();
    } else if (typeof xForwardedFor === 'string' && xForwardedFor.trim()) {
      rawIp = xForwardedFor.split(',')[0].trim();
    }
  }

  return rawIp.replace(/^::ffff:/, '') || '127.0.0.1';
}

app.prepare().then(() => {
  const server = createServer(async (req, res) => {
    try {
      const parsedUrl = parse(req.url, true);
      await handle(req, res, parsedUrl);
    } catch (err) {
      console.error('Error occurred handling', req.url, err);
      res.statusCode = 500;
      res.end('internal server error');
    }
  });

  const wss = new WebSocketServer({ noServer: true });

  wss.on('connection', (ws, req) => {
    const clientIp = getClientIp(req);
    const clientPort = req?.socket?.remotePort || 0;
    let proxyHeaderSent = !mudProxyProtocol;

    console.log(`Client connected to WebSocket (${clientIp}).`);
    ws.isAlive = true;
    ws.on('pong', () => { ws.isAlive = true; });

    const pingInterval = setInterval(() => {
      if (ws.isAlive === false) {
        console.log('WebSocket client inactive, terminating.');
        return ws.terminate();
      }
      ws.isAlive = false;
      ws.ping();
    }, 15000);

    // Connect to the MUD
    const mudClient = net.createConnection({ port: mudPort, host: mudHost }, () => {
      console.log(`Connected to MUD server (client: ${clientIp}).`);
      if (mudProxyProtocol) {
        const ipVersion = net.isIP(clientIp);
        if (ipVersion === 4) {
          mudClient.write(`PROXY TCP4 ${clientIp} 127.0.0.1 ${clientPort} ${mudPort}\r\n`);
        } else if (ipVersion === 6) {
          mudClient.write(`PROXY TCP6 ${clientIp} ::1 ${clientPort} ${mudPort}\r\n`);
        }
        proxyHeaderSent = true;
      }
      // Send IAC DO GMCP (255, 253, 201) after any PROXY v1 header
      mudClient.write(Buffer.from([255, 253, 201]));
    });

    let iacState = 0; // 0 = normal, 1 = IAC, 2 = WILL/WONT/DO/DONT, 3 = SB
    let sbBuffer = [];

    mudClient.on('data', (data) => {
      if (ws.readyState === ws.OPEN) {
        // Strip Telnet IAC sequences to prevent xterm from showing garbage
        // and capture GMCP subnegotiation (201)
        const cleanData = [];
        for (let i = 0; i < data.length; i++) {
          const byte = data[i];
          if (iacState === 0) {
            if (byte === 255) iacState = 1;
            else cleanData.push(byte);
          } else if (iacState === 1) {
            if (byte >= 251 && byte <= 254) iacState = 2;
            else if (byte === 250) { iacState = 3; sbBuffer = []; }
            else if (byte === 255) { cleanData.push(255); iacState = 0; }
            else iacState = 0;
          } else if (iacState === 2) {
            iacState = 0; // Option byte read
          } else if (iacState === 3) { // Inside SB
            if (byte === 255) iacState = 4;
            else sbBuffer.push(byte);
          } else if (iacState === 4) { // IAC inside SB
            if (byte === 240) {
              // SE received, process subnegotiation
              iacState = 0;
              if (sbBuffer.length > 0 && sbBuffer[0] === 201) { // GMCP
                // Convert buffer to string, skip the 201 byte
                const gmcpStr = Buffer.from(sbBuffer.slice(1)).toString('utf8');
                ws.send('GMCP:' + gmcpStr);
              }
            }
            else if (byte === 255) { sbBuffer.push(255); iacState = 3; } // Escaped IAC
            else { sbBuffer.push(byte); iacState = 3; }
          }
        }
        if (cleanData.length > 0) {
          ws.send(Buffer.from(cleanData));
        }
      }
    });

    mudClient.on('end', () => {
      console.log('MUD connection ended.');
      if (ws.readyState === ws.OPEN) {
        ws.close();
      }
    });

    mudClient.on('error', (err) => {
      console.error('MUD connection error:', err);
      if (ws.readyState === ws.OPEN) {
        ws.close();
      }
    });

    ws.on('message', (message) => {
      if (mudClient.readyState === 'open' && proxyHeaderSent) {
        mudClient.write(message);
      }
    });

    ws.on('close', () => {
      clearInterval(pingInterval);
      console.log('Client disconnected from WebSocket.');
      if (!mudClient.destroyed) {
        mudClient.end();
      }
    });
  });

  server.on('upgrade', (req, socket, head) => {
    const { pathname } = parse(req.url);

    if (pathname === '/api/ws') {
      wss.handleUpgrade(req, socket, head, (ws) => {
        wss.emit('connection', ws, req);
      });
    } else if (pathname === '/_next/webpack-hmr') {
      // In development, handle Next.js hot reloading
      app.getUpgradeHandler()(req, socket, head);
    } else {
      // Allow Next.js routing handles other upgrade requests
      app.getUpgradeHandler()(req, socket, head);
    }
  });

  server.once('error', (err) => {
    console.error(err);
    process.exit(1);
  });

  server.listen(port, () => {
    console.log(`> Ready on http://${hostname}:${port}`);
  });
});
