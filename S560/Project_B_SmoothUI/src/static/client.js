const wsUrl = `ws://${location.hostname}:${location.port}/ws`;
const ws = new WebSocket(wsUrl);

const cursorLayer = document.querySelector('#cursor-layer');
const users = {};

function makeAvatarColorIndex(username) {
  let h = 0; for (let i=0;i<username.length;i++) h = (h * 31 + username.charCodeAt(i)) % 7; return h;
}

function createCursorEl(user) {
  const wrapper = document.createElement('div');
  wrapper.className = 'cursor-wrapper';
  wrapper.setAttribute('active', 'false');
  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.classList.add('u' + makeAvatarColorIndex(user));
  avatar.innerText = user.slice(0,1).toUpperCase();
  const status = document.createElement('span');
  status.className = 'status';
  status.innerText = 'editing';
  const cursor = document.createElement('div');
  cursor.className = 'cursor';
  wrapper.appendChild(avatar);
  wrapper.appendChild(status);
  wrapper.appendChild(cursor);
  cursorLayer.appendChild(wrapper);
  return { wrapper, cursor, avatar, status };
}

function lerp(a, b, t) { return a + (b-a) * t }

function smooth_move(el, startX, endX, dur = 260) {
  // apply transform to wrapper for smooth GPU accelerated movement
  el.style.transition = `transform ${dur}ms cubic-bezier(.2,.9,.3,1)`;
  el.style.transform = `translateX(${endX}px)`;
}

function updatePositions() {
  Object.entries(users).forEach(([u,s]) => {
    // compute x from pos
    const x = s.pos * 6;
    if (!s.renderX) s.renderX = x;
    // apply smoothing interpolation using CSS transform
    const offsetY = s.offset || 0;
    if (!s.wrapper) return;
    // Set left top using transform for smooth GPU acc
    smooth_move(s.wrapper, s.renderX, x);
    s.renderX = x;
    s.wrapper.style.top = (30 + offsetY) + 'px';
  });
}

function computeAntiOverlap() {
  // simple separation algorithm: jitter avatars vertically if positions collide
  const list = Object.values(users);
  list.sort((a,b)=>a.pos-b.pos);
  for (let i=0;i<list.length;i++) {
    const cur = list[i];
    cur.offset = 0;
    for (let j=0;j<i;j++) {
      const prev = list[j];
      const dx = Math.abs(cur.pos - prev.pos)
      if (dx < 6) { // threshold roughly same x
        cur.offset += 20; // push down
      }
    }
  }
}

ws.addEventListener('open', ()=>console.log('connected'));
ws.addEventListener('message', (evt) => {
  const msg = JSON.parse(evt.data);
  if (msg.action === 'cursor_move') {
    const user = msg.user;
    users[user] = users[user] || { pos: 0 };
    users[user].pos = msg.pos;
    if (!users[user].wrapper) {
      users[user] = Object.assign({pos: msg.pos}, createCursorEl(user));
    }
    computeAntiOverlap();
    updatePositions();
    // set visible status and fade
    users[user].wrapper.setAttribute('active', 'true');
    clearTimeout(users[user].inactiveTimer);
    users[user].inactiveTimer = setTimeout(()=>{
      users[user].wrapper.setAttribute('active', 'false');
    }, 1100);
  } else if (msg.action === 'edit_start') {
    const user = msg.user;
    users[user] = users[user] || { pos: 0 };
    if (!users[user].wrapper) users[user] = Object.assign({pos: 0}, createCursorEl(user));
    users[user].status.innerText = 'editing';
    users[user].wrapper.setAttribute('active', 'true');
    clearTimeout(users[user].inactiveTimer);
  } else if (msg.action === 'edit_end') {
    const user = msg.user;
    if (users[user]) {
      users[user].status.innerText = '';
      users[user].wrapper.setAttribute('active', 'false');
    }
  }
});

// helper for tests
window.__get_cursor_positions = function() {
  const res = [];
  for (const [u,s] of Object.entries(users)) {
    const rect = s.wrapper.getBoundingClientRect();
    const cursorRect = s.cursor.getBoundingClientRect();
    res.push({ user: u, pos: s.pos, x: rect.left, y: rect.top, width: cursorRect.width, height: cursorRect.height, active: s.wrapper.getAttribute('active') });
  }
  return res;
}

window.__ws_send = (m)=>{ ws.send(JSON.stringify(m)); };

