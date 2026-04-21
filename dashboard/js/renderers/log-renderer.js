import { byId } from '../utils/dom.js';

const sessionLog = byId('session-log');

export function logSession(msg, cls = '') {
  const line = document.createElement('div');
  line.className = 'ev-' + cls;
  line.textContent = msg;
  sessionLog.appendChild(line);
  sessionLog.scrollTop = sessionLog.scrollHeight;

  while (sessionLog.children.length > 80) {
    sessionLog.removeChild(sessionLog.firstChild);
  }
}