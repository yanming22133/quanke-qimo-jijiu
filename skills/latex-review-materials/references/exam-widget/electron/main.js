// Exam Command Center — Electron main process.
// Reads ../plan.json, renders ../widget_ui.html in a transparent frameless window.
const { app, BrowserWindow, ipcMain, shell, screen } = require('electron');
const fs = require('fs');
const path = require('path');

const BASE = path.resolve(__dirname, '..');
const PLAN_PATH = path.join(BASE, 'plan.json');
const STATE_PATH = path.join(BASE, 'widget_state.json');
const CUSTOM_PATH = path.join(BASE, 'custom_schedule.json');
const HTML_PATH = path.join(BASE, 'widget_ui.html');
const WEEKDAYS = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
const SLOTS = [8.5, 14.0, 19.5];
const WIDTH = 420;
const HEIGHT = 520;
const COLLAPSED_HEIGHT = 96;

let win = null;

function loadJSON(p, fallback) {
  try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch (e) { return fallback; }
}
function saveJSON(p, data) {
  try { fs.writeFileSync(p, JSON.stringify(data, null, 1), 'utf8'); } catch (e) {}
}
function pad(n) { return String(n).padStart(2, '0'); }
function fmtClock(h) {
  let hh = Math.floor(h);
  let mm = Math.round((h - hh) * 60);
  if (mm >= 60) { hh += 1; mm = 0; }
  return `${pad(hh)}:${pad(mm)}`;
}
function hoursBetween(start, end) {
  const [ah, am] = String(start || '08:30').split(':').map(Number);
  const [bh, bm] = String(end || '10:45').split(':').map(Number);
  const diff = (bh * 60 + bm) - (ah * 60 + am);
  return Math.max(0.5, Math.round(diff / 15) * 0.25);
}
function parseExam(exam) {
  return new Date(`${exam.date}T${exam.start || '09:00'}:00`);
}
function nearestExam(plan) {
  const now = new Date();
  for (const exam of plan.exams || []) {
    const start = parseExam(exam);
    if (isNaN(start)) continue;
    const end = new Date(start.getTime() + (exam.duration_min || 120) * 60000);
    if (now <= end) return { exam, start, end };
  }
  return null;
}
function todayDay(plan) {
  const today = new Date();
  const key = `${today.getFullYear()}-${pad(today.getMonth() + 1)}-${pad(today.getDate())}`;
  for (const day of plan.days || []) {
    if (day.date === key) return day;
  }
  const future = (plan.days || []).filter(d => d.date >= key);
  return future.length ? future[0] : null;
}
function dayRows(plan, day, doneMap, markDone) {
  if (!day) return [];
  const rows = [];
  let slot = 0;
  (day.rows || []).forEach((row, idx) => {
    const kind = row.kind || 'study';
    const course = row.course || '—';
    const task = row.task || '';
    const hours = Number(row.hours || 0);
    let time1, time2;
    if (kind === 'exam') {
      const exam = (plan.exams || []).find(e => e.name === course) || {};
      const sdt = parseExam(exam);
      let start = isNaN(sdt) ? 9 : sdt.getHours() + sdt.getMinutes() / 60;
      const duration = Math.max(1, Number(exam.duration_min || 120) / 60);
      while (slot < SLOTS.length && SLOTS[slot] < start + duration) slot += 1;
      time1 = fmtClock(start);
      time2 = fmtClock(start + duration);
    } else {
      const start = SLOTS[Math.min(slot, SLOTS.length - 1)];
      slot += 1;
      const duration = Math.max(0.5, hours);
      time1 = fmtClock(start);
      time2 = fmtClock(start + duration);
    }
    rows.push({
      idx, kind, course, task, hours, time1, time2,
      done: markDone ? !!(doneMap && doneMap[String(idx)]) : false,
    });
  });
  return rows;
}
function countdown(plan) {
  const found = nearestExam(plan);
  if (!found) {
    return { num: '✓', unit: '', label: '全部结束', name: '考试全部完成', meta: '—', room: '' };
  }
  const { exam, start, end } = found;
  const now = new Date();
  let num, unit, label;
  if (now < start) {
    const days = Math.floor((start - now) / 86400000);
    if (days > 0) { num = String(days); unit = '天'; label = '后考试'; }
    else { num = '0'; unit = '天'; label = '今天考试'; }
  } else if (now <= end) {
    num = '!'; unit = ''; label = '正在考试';
  } else {
    num = '✓'; unit = ''; label = '本场结束';
  }
  const meta = `${start.getMonth() + 1}月${start.getDate()}日 ${WEEKDAYS[start.getDay()]} · ${exam.start || ''}`;
  return { num, unit, label, name: exam.name || '', meta, room: exam.room || '' };
}
function week(plan) {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const out = [];
  for (const day of plan.days || []) {
    const d = new Date(`${day.date}T00:00:00`);
    if (isNaN(d) || d < today) continue;
    let rows = dayRows(plan, day, null, false);
    const custom = loadJSON(CUSTOM_PATH, {})[day.date];
    if (custom && Array.isArray(custom.tasks) && custom.tasks.length) {
      rows = custom.tasks.map((t, i) => ({
        kind: 'study', course: t.course || '自定义', task: t.task || '',
        hours: Number(t.hours || hoursBetween(t.start, t.end)),
        time1: t.start || '08:30', time2: t.end || '10:45',
      }));
    }
    const items = rows.map(r => ({
      kind: r.kind,
      time: r.kind === 'free' ? '' : r.time1,
      course: r.course,
      task: r.kind === 'free' ? '机动 / 补进度' : `${r.task}（${r.hours || 0}h）`,
    }));
    const near = (plan.exams || []).find(e => new Date(`${e.date}T00:00:00`) >= d);
    const countdown = near ? `${near.name} D-${Math.round((d - today) / 86400000)}` : '';
    out.push({
      label: `${d.getMonth() + 1}月${d.getDate()}日`,
      weekday: WEEKDAYS[d.getDay()],
      countdown,
      items,
    });
    if (out.length >= 7) break;
  }
  return out;
}
function dayData(dateKey) {
  const plan = loadJSON(PLAN_PATH, {});
  const state = loadJSON(STATE_PATH, { done: {} });
  const day = (plan.days || []).find(d => d.date === dateKey);
  const doneMap = (state.done && state.done[dateKey]) || {};
  let rows = dayRows(plan, day, doneMap, true);
  const custom = loadJSON(CUSTOM_PATH, {})[dateKey];
  if (custom && Array.isArray(custom.tasks) && custom.tasks.length) {
    rows = custom.tasks.map((t, i) => ({
      idx: i,
      kind: t.kind || 'study',
      course: t.course || '自定义',
      task: t.task || '',
      hours: Number(t.hours || hoursBetween(t.start, t.end)),
      time1: t.start || '08:30',
      time2: t.end || '10:45',
      done: !!doneMap[String(i)],
    }));
  }
  const total = Math.max(1, rows.filter(r => r.kind !== 'free').length);
  const done = rows.filter(r => r.done && r.kind !== 'free').length;
  const d = new Date(`${dateKey}T00:00:00`);
  const label = isNaN(d) ? dateKey : `${d.getMonth() + 1}月${d.getDate()}日 · ${WEEKDAYS[d.getDay()]}`;
  return { dateKey, label, rows, done, total };
}

function data() {
  const plan = loadJSON(PLAN_PATH, {});
  const state = loadJSON(STATE_PATH, { done: {}, collapsed: false });
  const day = todayDay(plan);
  const key = day ? day.date : '';
  const doneMap = (state.done && state.done[key]) || {};
  let rows = dayRows(plan, day, doneMap, true);
  const custom = loadJSON(CUSTOM_PATH, {})[key];
  if (custom && Array.isArray(custom.tasks) && custom.tasks.length) {
    rows = custom.tasks.map((t, i) => ({
      idx: i,
      kind: t.kind || 'study',
      course: t.course || '自定义',
      task: t.task || '',
      hours: Number(t.hours || hoursBetween(t.start, t.end)),
      time1: t.start || '08:30',
      time2: t.end || '10:45',
      done: !!doneMap[String(i)],
    }));
  }
  const total = Math.max(1, rows.filter(r => r.kind !== 'free').length);
  const done = rows.filter(r => r.done && r.kind !== 'free').length;
  let label = '';
  if (day) {
    const d = new Date(`${day.date}T00:00:00`);
    label = `${d.getMonth() + 1}月${d.getDate()}日 · ${WEEKDAYS[d.getDay()]}`;
  }
  const now = new Date();
  return {
    countdown: countdown(plan),
    today: { label, dateKey: key, rows, done, total },
    week: week(plan),
    updated: `${pad(now.getHours())}:${pad(now.getMinutes())} 更新`,
    collapsed: !!state.collapsed,
  };
}

function createWindow() {
  const state = loadJSON(STATE_PATH, {});
  win = new BrowserWindow({
    width: WIDTH,
    height: state.collapsed ? COLLAPSED_HEIGHT : HEIGHT,
    frame: false,
    transparent: true,
    backgroundColor: '#00000000',
    hasShadow: false,
    resizable: true,
    alwaysOnTop: true,
    skipTaskbar: true,
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });
  win.loadFile(HTML_PATH);
  const wa = screen.getPrimaryDisplay().workArea;
  let x = wa.x + wa.width - WIDTH - 24;
  let y = wa.y + 40;
  const pos = state.pos;
  if (Array.isArray(pos) && pos.length === 2 &&
      pos[0] >= wa.x && pos[0] <= wa.x + wa.width - WIDTH &&
      pos[1] >= wa.y && pos[1] <= wa.y + wa.height - (state.collapsed ? COLLAPSED_HEIGHT : HEIGHT)) {
    x = pos[0];
    y = pos[1];
  }
  win.setPosition(Math.round(x), Math.round(y));
  win.on('moved', () => {
    const st = loadJSON(STATE_PATH, {});
    st.pos = win.getPosition();
    saveJSON(STATE_PATH, st);
  });
  win.once('ready-to-show', () => {
    win.show();
    win.setAlwaysOnTop(true, 'screen-saver');
    win.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });
  });
  win.on('minimize', (event) => {
    event.preventDefault();
    win.restore();
    win.show();
  });
  setInterval(() => {
    if (win && !win.isDestroyed() && win.isVisible()) {
      win.moveTop();
    }
  }, 5000);
}

function registerIPC() {
  ipcMain.handle('data', () => data());
  ipcMain.handle('dayData', (event, date) => dayData(date));
  ipcMain.handle('toggle', (event, idx) => {
    const plan = loadJSON(PLAN_PATH, {});
    const state = loadJSON(STATE_PATH, { done: {}, collapsed: false });
    const day = todayDay(plan);
    if (day) {
      state.done = state.done || {};
      state.done[day.date] = state.done[day.date] || {};
      const key = String(idx);
      state.done[day.date][key] = !state.done[day.date][key];
      saveJSON(STATE_PATH, state);
    }
    return data();
  });
  ipcMain.handle('saveCustom', (event, date, payload) => {
    const custom = loadJSON(CUSTOM_PATH, {});
    if (date) custom[date] = payload || {};
    saveJSON(CUSTOM_PATH, custom);
    return data();
  });
  ipcMain.handle('resetCustom', (event, date) => {
    const custom = loadJSON(CUSTOM_PATH, {});
    if (date && custom[date]) delete custom[date];
    saveJSON(CUSTOM_PATH, custom);
    return data();
  });
  ipcMain.handle('collapse', () => {
    const state = loadJSON(STATE_PATH, { done: {}, collapsed: false });
    state.collapsed = !state.collapsed;
    saveJSON(STATE_PATH, state);
    if (win) win.setSize(WIDTH, state.collapsed ? COLLAPSED_HEIGHT : HEIGHT);
    return data();
  });
  ipcMain.on('close', () => { if (win) win.close(); });
  ipcMain.on('folder', () => { shell.openPath(BASE); });
  ipcMain.handle('reload', () => data());
}

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on('second-instance', () => { if (win) win.show(); });
  app.whenReady().then(() => {
    registerIPC();
    createWindow();
    app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
  });
  app.on('window-all-closed', () => app.quit());
}
