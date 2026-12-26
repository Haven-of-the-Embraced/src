const fs = require('fs');
const path = require('path');

function loadDotEnv(envPath) {
  if (!fs.existsSync(envPath)) return {};
  const vars = {};
  const lines = fs.readFileSync(envPath, 'utf8').split(/\r?\n/);
  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) continue;
    const eqIdx = trimmed.indexOf('=');
    if (eqIdx === -1) continue;
    const key = trimmed.slice(0, eqIdx).trim();
    let val = trimmed.slice(eqIdx + 1).trim();
    if ((val.startsWith('"') && val.endsWith('"')) || (val.startsWith("'") && val.endsWith("'"))) {
      val = val.slice(1, -1);
    }
    vars[key] = val;
  }
  return vars;
}

const fileEnv = loadDotEnv(path.join(__dirname, '.env'));

module.exports = {
  apps: [
    {
      name: fileEnv.PM2_APP_NAME || 'havenmud-web',
      cwd: __dirname,
      script: 'server.js',
      exec_mode: 'fork',
      env: {
        NODE_ENV: 'production',
        HOSTNAME: '127.0.0.1',
        PORT: '3000',
        MUD_HOST: '127.0.0.1',
        MUD_PORT: '2000',
        MUD_PROXY_PROTOCOL: 'false',
        ...fileEnv,
      },
    },
  ],
};
