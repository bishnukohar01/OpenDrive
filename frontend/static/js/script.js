const ROOT = 'storage';
const $ = id => document.getElementById(id);

let files = [];          // {rel, name, size, date_modified}
let folders = new Set(); // paths relative to storage
let cwd = '';

const join = (...p) => p.filter(Boolean).join('/');
const parent = rel => rel.split('/').slice(0, -1).join('/');
const base = rel => rel.split('/').pop();
// main.py rejects paths shorter than 2 characters or with "." in the first two
const blocked = p => p.length < 2 || p.slice(0, 2).includes('.');
const exists = rel => [...files.map(f => f.rel), ...folders]
  .some(x => x.toLowerCase() === rel.toLowerCase());
const say = msg => { $('status').textContent = msg; };

async function api(endpoint, params, options) {
  const res = await fetch(`/${endpoint}?${new URLSearchParams(params)}`, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${res.status})`);
  }
  return res;
}

// copy_file, move_file, file_info and count expect paths that include "storage"
const transfer = (kind, from, to) =>
  api(`${kind}_file`, { src: `/${join(ROOT, from)}`, dest: `/${join(ROOT, to)}` });

async function removeFile(rel) {
  if (blocked(rel)) {
    const temp = `__tmp_${Date.now()}_${base(rel)}`;
    await transfer('move', rel, temp);
    rel = temp;
  }
  const res = await api('delete_file', { path: rel });
  // success redirects to "/"; failure returns an empty 200
  if (!res.redirected) throw new Error('File could not be deleted');
}

async function load() {
  const res = await api('file_info', { path: `/${ROOT}` });
  files = (await res.json()).map(f => ({
    ...f, rel: f.path.replace(/\\/g, '/').replace(/^storage\//, '')
  }));
  const dirs = await api('folders', { path: `/${ROOT}` });
  folders = new Set(await dirs.json());
  while (cwd && !folders.has(cwd)) cwd = parent(cwd);
  render();
}

// Runs an action, reports the outcome, then reloads
async function run(working, done, action) {
  say(working);
  let message = done;
  try { await action(); } catch (e) { message = e.message; }
  try { await load(); } catch (e) { message = e.message; }
  say(message);
}

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}
const button = (text, onclick, className = '') =>
  el('button', { type: 'button', textContent: text, onclick, className });
const size = b => b < 1024 ? `${b} B` : b < 1048576 ? `${(b / 1024).toFixed(1)} KB` : `${(b / 1048576).toFixed(1)} MB`;

function open(dir) { cwd = dir; $('search').value = ''; say(''); render(); }

function render() {
  const q = $('search').value.trim().toLowerCase();
  const crumbs = [button('Storage', () => open(''), 'link')];
  cwd.split('/').filter(Boolean).forEach((part, i, all) =>
    crumbs.push('/', button(part, () => open(all.slice(0, i + 1).join('/')), 'link')));
  $('crumbs').replaceChildren(...crumbs);

  const dirs = q ? [] : [...folders].filter(d => parent(d) === cwd).sort();
  const shown = files.filter(f => q ? f.name.toLowerCase().includes(q) : parent(f.rel) === cwd)
    .sort((a, b) => a.name.localeCompare(b.name));

  const rows = dirs.map(d => el('li', {},
    button(base(d), () => open(d), 'name folder'),
    el('span', { className: 'meta', textContent: `${files.filter(f => f.rel.startsWith(d + '/')).length} files` }),
    el('span', { className: 'actions' }, button('Delete', () => deleteFolder(d)))));

  rows.push(...shown.map(f => el('li', {},
    el('span', { className: 'name file', textContent: q ? f.rel : f.name }),
    el('span', { className: 'meta', textContent: `${size(f.size)}, ${f.date_modified}` }),
    el('span', { className: 'actions' },
      button('Download', () => download(f)),
      button('Copy', () => relocate('copy', f)),
      button('Move or rename', () => relocate('move', f)),
      button('Delete', () => deleteFile(f))))));

  if (!rows.length) rows.push(el('li', { textContent: q ? 'No files match your search.' : 'This folder is empty. Drop files here to upload them.' }));
  $('list').replaceChildren(...rows);
}

// Downloads via a temporary copy when /read would reject the file's path
async function download(f) {
  say(`Downloading ${f.name}…`);
  let temp;
  try {
    let path = f.rel;
    if (blocked(path)) {
      path = temp = `__tmp_${Date.now()}_${f.name}`;
      await transfer('copy', f.rel, temp);
    }
    const blob = await (await api('read', { path })).blob();
    const a = el('a', { href: URL.createObjectURL(blob), download: f.name });
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    say('');
  } catch (e) {
    say(e.message);
  } finally {
    if (temp) await removeFile(temp).catch(() => {});
  }
}

function deleteFile(f) {
  if (confirm(`Delete "${f.name}"? This cannot be undone.`))
    run('Deleting…', `Deleted ${f.name}`, () => removeFile(f.rel));
}

function deleteFolder(d) {
  if (blocked(d)) return say('main.py does not allow deleting a folder with this name (too short, or a "." near the start).');
  if (!confirm(`Delete "${base(d)}" and everything inside it? This cannot be undone.`)) return;
  run('Deleting…', `Deleted ${base(d)}`, async () => {
    const text = await (await api('delete_folder', { path: d })).text();
    if (!text.includes('DELETED')) throw new Error('Folder could not be deleted');
  });
}

function ask(title, ok, name, folder) {
  $('dlgTitle').textContent = title;
  $('dlgOk').textContent = ok;
  $('dlgName').value = name;
  $('folderRow').hidden = folder === null;
  $('dlgFolder').replaceChildren(...['', ...[...folders].sort()]
    .map(d => new Option(d || 'Storage', d)));
  $('dlgFolder').value = folder ?? '';
  const dialog = $('dialog');
  dialog.returnValue = '';
  dialog.showModal();
  return new Promise(resolve => dialog.addEventListener('close', () =>
    resolve(dialog.returnValue === 'ok'
      ? { name: $('dlgName').value, folder: $('dlgFolder').value } : null), { once: true }));
}

const validName = n => n && !/[<>:"/\\|?*\x00-\x1f]/.test(n) && !/[ .]$/.test(n);

async function relocate(kind, f) {
  const label = kind === 'copy' ? 'Copy' : 'Move';
  const r = await ask(`${label} ${f.name}`, label, f.name, parent(f.rel));
  if (!r) return;
  const target = join(r.folder, r.name);
  if (!validName(r.name)) return say('That name is not allowed.');
  // the server would silently overwrite, so check first
  if (exists(target)) return say('Something with that name is already there. Choose another name.');
  run(`${label === 'Copy' ? 'Copying' : 'Moving'}…`, `${label === 'Copy' ? 'Copied' : 'Moved'} to ${target}`,
    () => transfer(kind, f.rel, target));
}

$('newFolder').onclick = async () => {
  const r = await ask('New folder', 'Create folder', '', null);
  if (!r) return;
  const rel = join(cwd, r.name);
  if (!validName(r.name) || blocked(rel)) return say('Use a valid name. At the top level it needs 2 or more characters, with no "." in the first two.');
  if (exists(rel)) return say('That name is already taken.');
  run('Creating…', `Created ${r.name}`, () => api('create_folder', { path: rel }));
};

// /upload only saves to the top level, so upload under a temporary name, then move
async function upload(list) {
  const dir = cwd, errors = [];
  for (const file of list) {
    say(`Uploading ${file.name}…`);
    const target = join(dir, file.name);
    const temp = dir ? `__tmp_${Date.now()}_${file.name}` : file.name;
    try {
      if (exists(target)) throw new Error('already exists');
      const data = new FormData();
      data.append('file', file, temp);
      await api('upload', {}, { method: 'POST', body: data });
      if (dir) {
        try { await transfer('move', temp, target); }
        catch (e) { await removeFile(temp).catch(() => {}); throw e; }
      }
    } catch (e) {
      errors.push(`${file.name}: ${e.message}`);
    }
  }
  await run('Refreshing…', errors.join('; ') || 'Upload complete', async () => {});
}

$('uploadBtn').onclick = () => $('picker').click();
$('picker').onchange = e => { upload([...e.target.files]); e.target.value = ''; };
$('refresh').onclick = () => run('Refreshing…', '', async () => {});
$('search').oninput = render;
const drop = $('drop');
drop.ondragover = e => { e.preventDefault(); drop.classList.add('over'); };
drop.ondragleave = e => { if (!drop.contains(e.relatedTarget)) drop.classList.remove('over'); };
drop.ondrop = e => { e.preventDefault(); drop.classList.remove('over'); upload([...e.dataTransfer.files]); };

load().catch(e => say(e.message));