const ws = new WebSocket(`ws://${location.host}/ws`);
const editor = document.getElementById('editor');
let users = {};
// smoothing helpers
function lerp(a, b, t) { return a + (b-a)*t; }

function ensureDom(u) {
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
}

function place(u) {
  ensureDom(u);
  const el = u.dom.cursor;
  const label = u.dom.label;
  const status = u.dom.status;
  // motion interpolation: smooth position using transform with lerp
  if (!('x' in u)) { u.x = u.pos*10; u.y = 60; }
  u.x = lerp(u.x, u.pos*10, 0.25);
  el.style.left = (u.x) + 'px';
  el.style.top = (u.y) + 'px';
  label.style.left = (u.x) + 'px';
  label.style.top = (u.y + 24) + 'px';
  if (u.editing) {
    status.style.left = (u.x) + 'px';
    status.style.top = (u.y + 46) + 'px';
    status.style.opacity = 1;
    window.__lastStatusChangeTime = performance.now();
  } else {
    if (status.style.opacity !== '0') { window.__lastStatusChangeTime = performance.now(); }
    status.style.opacity = 0;
  }
}

// spacing to avoid overlap: slight offsets by index
function layoutAvoidOverlap() {
  const list = Object.values(users);
  list.sort((a,b)=>a.id.localeCompare(b.id));
  for (let i = 0; i < list.length; i++) {
    const u = list[i];
    // apply an offset based on order to evenly space
    u.pos = u.pos + (i - (list.length-1)/2) * 0.3; // spacing factor
  }
}

function renderAll(){
  layoutAvoidOverlap();
  for (let k in users) place(users[k]);
  requestAnimationFrame(renderAll);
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
      // set target position; animation interpolates
      users[data.user].pos = data.pos;
    }
  }
  if (data.action === 'edit_start') {
    users[data.user].editing = true;
  }
  if (data.action === 'edit_end') {
    users[data.user].editing = false;
  }
};

// reduce flicker on start by fade-in
window.__debug = { users };
ws.onopen = () => {
  ws.send(JSON.stringify({ action: 'join', user: 'test', pos: 0, color: '#00aaFF' }));
}

renderAll();
