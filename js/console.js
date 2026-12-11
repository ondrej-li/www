(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var form = $('console-form'), input = $('console-input'), drawer = $('console-output');
  var log = $('console-log'), dismiss = $('console-dismiss'), mEl = $('site-manifest');
  if (!form || !input || !drawer || !log || !mEl) return;

  var data = JSON.parse(mEl.textContent || '{}');
  var services = data.services || [], id = data.identity || {}, stack = data.stack || {};
  var COMMANDS = ['help', 'whoami', 'pgp', 'status', 'stack', 'cv', 'open', 'clear'];
  var history = [], hIdx = -1;

  function clearDrawer() { log.textContent = ''; drawer.hidden = true; }

  function emit(cmd, text) {
    var entry = document.createElement('div');
    entry.className = 'console-entry';
    var c = document.createElement('div'), r = document.createElement('div');
    c.className = 'console-entry__cmd'; c.textContent = 'ondra@ondralinek.cz:~$ ' + cmd;
    r.className = 'console-entry__res'; r.textContent = text;
    entry.append(c, r); log.appendChild(entry);
    drawer.hidden = false; log.scrollTop = log.scrollHeight;
    return r;
  }

  function statusLines(list, src) {
    return list.map(function (s) {
      return [s.ref, s.domain.padEnd(20, ' '), '[' + s.status + ']', s.stack].join('  ');
    }).concat(['', 'SOURCE: ' + src]).join('\n');
  }

  function run(raw) {
    var cmd = raw.trim();
    if (!cmd) return;
    if (history[history.length - 1] !== cmd) history.push(cmd);
    hIdx = history.length;

    var parts = cmd.split(/\s+/), head = parts[0].toLowerCase(), arg = (parts[1] || '').toLowerCase();
    if (head === 'clear') return clearDrawer();
    if (head === 'help') return emit(cmd,
      'COMMANDS:\n' +
      '  help                 Show commands & keyboard shortcuts\n' +
      '  whoami               Profile, OSVČ details & location\n' +
      '  pgp [--fingerprint]  PGP key fingerprint & key URL\n' +
      '  status [--all]       Registered services, stack & state\n' +
      '  stack                Production languages, DBs & hosting\n' +
      '  cv [--summary]       Concise engineering CV summary\n' +
      '  open <target>        Navigate (ai | kcna | dp | dossier | clip)\n' +
      '  clear                Clear output and collapse drawer\n\n' +
      'SHORTCUTS:  [/] focus  [Tab] autocomplete  [↑/↓] history  [Esc] dismiss');
    if (head === 'whoami') return emit(cmd, [
      id.name + ' — ' + id.role,
      'ENTITY:   ' + id.entity, 'LOCATION: ' + id.location,
      'CONTACT:  ' + id.email + ' // ' + id.github, 'NOTE:     ' + id.wit
    ].join('\n'));
    if (head === 'pgp') {
      var pgp = id.pgp || {};
      return emit(cmd, ['PGP FINGERPRINT: ' + pgp.fingerprint, 'KEY URL:         ' + pgp.keyUrl, 'NOTE:            ' + pgp.note].join('\n'));
    }
    if (head === 'stack') return emit(cmd, [
      'LANGUAGES:      ' + (stack.languages || []).join(', '),
      'INFRASTRUCTURE: ' + (stack.infrastructure || []).join(', '),
      'SECURITY:       ' + (stack.security || []).join(', '),
      'MESSAGING:      ' + (stack.messaging || []).join(', ')
    ].join('\n'));
    if (head === 'cv') return emit(cmd, [
      'CV SUMMARY // ' + id.name,
      'EXPERIENCE: ~30 years (Exaforce, F5, Volterra, O2.cz, Motability, Logos)',
      'FOCUS:      Go backends, PostgreSQL, Linux/K8s, applied security, agents',
      'STATUS:     Available for consulting & architecture (OSVČ, EU/EEA)',
      'DOSSIER:    Run "open dossier" or visit dossier.html for full timeline.'
    ].join('\n'));
    if (head === 'status') {
      var out = emit(cmd, statusLines(services, 'static manifest (rev ' + (data.site || {}).revision + ')'));
      if (window.fetch && /^https?:/.test(location.protocol)) {
        fetch('/api/status', { headers: { Accept: 'application/json' } })
          .then(function (r) { return r.ok ? r.json() : null; })
          .then(function (j) { if (j && Array.isArray(j.services)) out.textContent = statusLines(j.services, '/api/status live'); })
          .catch(function () {});
      }
      return;
    }
    if (head === 'open') {
      var match = services.find(function (s) { return s.id === arg || s.domain.toLowerCase() === arg; });
      var url = match ? match.url : (arg === 'clip' ? 'clip.html' : (arg === 'github' ? id.github : ''));
      if (!url) return emit(cmd, 'Unknown target "' + arg + '". Try: open ai | kcna | dp | dossier | clip');
      emit(cmd, 'Navigating to ' + url + ' ...');
      return window.location.assign(url);
    }
    emit(cmd, 'Unknown command: "' + head + '". Type "help" for available commands.');
  }

  form.addEventListener('submit', function (e) { e.preventDefault(); run(input.value); input.value = ''; });
  document.querySelectorAll('.console-pill[data-cmd]').forEach(function (btn) {
    btn.addEventListener('click', function () { run(btn.getAttribute('data-cmd') || ''); input.focus(); });
  });
  if (dismiss) dismiss.addEventListener('click', clearDrawer);

  document.addEventListener('keydown', function (e) {
    var el = document.activeElement, tag = el && el.tagName;
    var editing = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (el && el.isContentEditable);
    if (e.key === '/' && !editing && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); input.focus(); }
    else if (e.key === 'Escape') { clearDrawer(); if (el === input) input.blur(); }
  });

  input.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowUp' && history.length) { e.preventDefault(); hIdx = Math.max(0, hIdx - 1); input.value = history[hIdx]; }
    else if (e.key === 'ArrowDown' && history.length) { e.preventDefault(); hIdx = Math.min(history.length, hIdx + 1); input.value = history[hIdx] || ''; }
    else if (e.key === 'Tab') {
      e.preventDefault();
      var v = input.value.trim().toLowerCase();
      var hit = COMMANDS.find(function (c) { return c.indexOf(v) === 0; });
      if (hit) input.value = hit + (hit === 'open' ? ' ' : '');
    }
  });
})();
