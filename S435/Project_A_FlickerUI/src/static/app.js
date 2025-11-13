const ws = new WebSocket(`ws://${location.host}/ws`);
const editor = document.getElementById('editor');
let users = {};
let debug = { users };

function renderCursor(u) {
  let el = document.getElementById('cursor-' + u.id);
  if (!el) {
    el = document.createElement('div');
    el.className = 'cursor';
    el.id = 'cursor-' + u.id;
    el.style.background = u.color;
    document.body.appendChild(el);
    let label = document.createElement('div');
    label.className = 'label';
    label.id = 'label-' + u.id;
    label.innerText = u.id;
    document.body.appendChild(label);
    let status = document.createElement('div');
    status.className = 'status';
    status.id = 'status-' + u.id;
    status.innerText = 'editing';
    document.body.appendChild(status);
    u.dom = {cursor: el, label: label, status: status};
  }
  const elCursor = document.getElementById('cursor-' + u.id);
  const elLabel = document.getElementById('label-' + u.id);
  const elStatus = document.getElementById('status-' + u.id);
  // Unoptimized: snap directly
  elCursor.style.left = (u.pos * 10) + 'px';
  elCursor.style.top = '60px';
  elLabel.style.left = (u.pos * 10) + 'px';
  elLabel.style.top = '80px';
  elStatus.style.left = (u.pos * 10) + 'px';
  elStatus.style.top = '100px';
  elStatus.style.display = u.editing ? 'block' : 'none';
  // tests: record status change time
  if (u.dom) { window.__lastStatusChangeTime = performance.now(); }
}

ws.onmessage = (ev) => {
  const data = JSON.parse(ev.data);
  if (data.action === 'join') {
    users[data.user] = { id: data.user, pos: data.pos, color: data.color || '#'+Math.floor(Math.random()*16777215).toString(16), editing: false };
  }
  if (data.action === 'cursor_move') {
    if (!users[data.user]) {
      users[data.user] = { id: data.user, pos: data.pos, color: data.color || '#'+Math.floor(Math.random()*16777215).toString(16), editing: false };
    } else {
      users[data.user].pos = data.pos;
    }
  }
  if (data.action === 'edit_start') {
    users[data.user].editing = true;
  }
  if (data.action === 'edit_end') {
    users[data.user].editing = false;
  }
  for (let k in users) renderCursor(users[k]);
};

// expose debug
window.__debug = debug;

// join as test user
ws.onopen = () => {
  ws.send(JSON.stringify({ action: 'join', user: 'test', pos: 0, color: '#ff0000' }));
}
