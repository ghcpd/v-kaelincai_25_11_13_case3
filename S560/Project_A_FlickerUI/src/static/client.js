const wsUrl = `ws://${location.hostname}:${location.port}/ws`;
const ws = new WebSocket(wsUrl);

const cursorLayer = document.querySelector('#cursor-layer');
const users = {}; // { username: { pos, el, avatarEl } }

function createCursorEl(user) {
  const wrapper = document.createElement('div');
  wrapper.className = 'cursor-wrapper';
  const cursor = document.createElement('div');
  cursor.className = 'cursor';
  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.innerText = user.charAt(0).toUpperCase();
  const status = document.createElement('span');
  status.className = 'status';
  status.innerText = 'editing';
  wrapper.appendChild(avatar);
  wrapper.appendChild(status);
  wrapper.appendChild(cursor);
  cursorLayer.appendChild(wrapper);
  return { wrapper, cursor, avatar, status };
}

function updatePositions() {
  // Lay out cursors based on pos (simple: x=pos*6) — no overlap handling, immediate update
  for (const [u, s] of Object.entries(users)) {
    const x = s.pos * 6;
    s.wrapper.style.left = x + 'px';
    s.wrapper.style.top = (30 + (s.offset || 0)) + 'px';
  }
}

ws.addEventListener('open', () => {
  console.log('connected');
});

ws.addEventListener('message', (evt) => {
  const msg = JSON.parse(evt.data);
  // events: cursor_move, edit_start, edit_end, join
  if (msg.action === 'cursor_move') {
    const user = msg.user;
    users[user] = users[user] || { pos: 0 };
    // immediate pos update — causes flicker under bursts
    users[user].pos = msg.pos;
    if (!users[user].wrapper) {
      users[user] = Object.assign({pos: msg.pos}, createCursorEl(user));
    }
    updatePositions();
  } else if (msg.action === 'edit_start') {
    const user = msg.user;
    users[user] = users[user] || { pos: 0 };
    if (!users[user].wrapper) users[user] = Object.assign({pos: 0}, createCursorEl(user));
    users[user].status.innerText = 'editing';
  } else if (msg.action === 'edit_end') {
    const user = msg.user;
    if (users[user]) users[user].status.innerText = '';
  }
});

// assist tests — allow a manual send
window.__ws_send = (m)=>{ ws.send(JSON.stringify(m)); };

// Hook a simple window function to export positions
window.__get_cursor_positions = function() {
  const res = [];
  for (const [u, s] of Object.entries(users)) {
    const rect = s.wrapper.getBoundingClientRect();
    const cursorRect = s.cursor.getBoundingClientRect();
    res.push({ user: u, pos: s.pos, x: rect.left, y: rect.top, width: cursorRect.width, height: cursorRect.height });
  }
  return res;
}

