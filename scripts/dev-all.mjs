import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';

const root = process.cwd();
const win = process.platform === 'win32';
const venvPython = resolve(root, win ? '.venv/Scripts/python.exe' : '.venv/bin/python');
const python = existsSync(venvPython) ? venvPython : (win ? 'python' : 'python3');
const vite = resolve(root, 'node_modules/vite/bin/vite.js');
const ollamaUrl = (process.env.OLLAMA_URL || 'http://127.0.0.1:11434').replace(/\/$/, '');
const children = [];

function launch(label, command, args) {
  const child = spawn(command, args, { cwd: root, stdio: 'inherit', env: process.env });
  children.push(child);
  child.on('error', (error) => {
    console.error(`[${label}] Could not start: ${error.message}`);
    stop(1);
  });
  child.on('exit', (code) => {
    if (!stopping) {
      console.error(`[${label}] exited${code == null ? '' : ` with code ${code}`}. Stopping the other service.`);
      stop(code || 1);
    }
  });
}

async function ollamaReady() {
  try {
    const response = await fetch(`${ollamaUrl}/api/tags`, { signal: AbortSignal.timeout(1200) });
    return response.ok;
  } catch {
    return false;
  }
}

async function startOllama() {
  if (await ollamaReady()) {
    console.log(`[ollama] Already running at ${ollamaUrl}`);
    return;
  }

  console.log('[ollama] Starting local Ollama service…');
  let child;
  let startFailed = false;
  try {
    child = spawn('ollama', ['serve'], { cwd: root, stdio: 'inherit', env: process.env });
    children.push(child);
    child.on('error', (error) => {
      startFailed = true;
      console.error(`[ollama] Could not start: ${error.message}. Install Ollama and reopen this terminal.`);
    });
    child.on('exit', (code) => {
      if (!stopping && code) console.error(`[ollama] Service exited with code ${code}.`);
    });
  } catch (error) {
    console.error(`[ollama] Could not start: ${error.message}. Install Ollama and reopen this terminal.`);
    return;
  }

  for (let attempt = 0; attempt < 30; attempt += 1) {
    if (stopping || startFailed) return;
    if (await ollamaReady()) {
      console.log(`[ollama] Ready at ${ollamaUrl}`);
      return;
    }
    await new Promise((resolveWait) => setTimeout(resolveWait, 1000));
  }
  console.error(`[ollama] Did not become ready at ${ollamaUrl}. API and web will still start in fallback mode.`);
}

let stopping = false;
function stop(code = 0) {
  if (stopping) return;
  stopping = true;
  for (const child of children) if (child.exitCode == null) child.kill('SIGTERM');
  process.exitCode = code;
}

process.on('SIGINT', () => stop(0));
process.on('SIGTERM', () => stop(0));

await startOllama();
launch('api', python, ['-m', 'uvicorn', 'backend.main:app', '--host', '127.0.0.1', '--port', '8000', '--reload']);
launch('web', process.execPath, [vite, '--host', '127.0.0.1']);

console.log('Starting Sentinel AI API on http://127.0.0.1:8000 and Vite on http://127.0.0.1:5173');
