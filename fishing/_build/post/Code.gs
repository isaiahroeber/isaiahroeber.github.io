/* Cutbank angler reports.
   Runs in your own Google account. New reports land in a spreadsheet called "Cutbank reports" in your Drive,
   you get an email with Approve and Delete links, and Cutbank only ever shows the approved ones. */

function setup() {   // run this once
  var p = PropertiesService.getScriptProperties();
  if (!p.getProperty('sheet')) {
    var ss = SpreadsheetApp.create('Cutbank reports'), sh = ss.getSheets()[0];
    sh.appendRow(['id', 'status', 'received', 'water', 'state', 'date', 'how', 'fish', 'conditions', 'caught', 'worked', 'note', 'name', 'water id']);
    sh.setFrozenRows(1); p.setProperty('sheet', ss.getId());
  }
  if (!p.getProperty('key')) p.setProperty('key', Utilities.getUuid().replace(/-/g, ''));
  MailApp.sendEmail(Session.getEffectiveUser().getEmail(), 'Cutbank reports are set up', 'New angler reports will come to this address for you to approve.');
}
function sheet_() { return SpreadsheetApp.openById(PropertiesService.getScriptProperties().getProperty('sheet')).getSheets()[0]; }
function json_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
function pick_(v, list) { return list.indexOf(v) >= 0 ? v : ''; }
function text_(v, n) { v = String(v == null ? '' : v).replace(/[\u0000-\u0009\u000b-\u001f<>]/g, ' ').trim().slice(0, n); return /^[=+\-@]/.test(v) ? "'" + v : v; }   // no formulas in the sheet

function doPost(e) {
  var r; try { r = JSON.parse(e.postData.contents.slice(0, 6000)); } catch (x) { return json_({drop: 1}); }
  if (!r || r.hp || !/^[\w-]{2,60}$/.test(r.w || '') || !/^\d{4}-\d\d-\d\d$/.test(r.d || '') || !/^[a-z0-9]{8,24}$/.test(r.id || '')) return json_({drop: 1});
  if (/https?:|www\./i.test([r.n, r.c, r.x, r.by].join(' '))) return json_({drop: 1});   // links are nearly always spam
  var how = pick_(r.h, ['good', 'fair', 'slow', 'look']); if (!how) return json_({drop: 1});
  var lock = LockService.getScriptLock(); if (!lock.tryLock(15000)) return json_({ok: 0});
  try {
    var c = CacheService.getScriptCache(), hour = 'n' + new Date().toISOString().slice(0, 13), n = +(c.get(hour) || 0);
    if (n >= 40) return json_({ok: 0});           // a flood: the phone keeps the report and tries again later
    var sh = sheet_(), ids = sh.getRange(1, 1, sh.getLastRow(), 1).getValues();
    for (var i = ids.length - 1; i > 0; i--) if (ids[i][0] === r.id) return json_({ok: 1});   // sent twice
    var row = [r.id, 'waiting', new Date(), text_(r.wn, 80), pick_(r.st, ['CO', 'WY', 'UT', 'ID', 'MT']), r.d, how, pick_(r.f, ['caught', 'saw', 'none']),
      pick_(r.k, ['clear', 'stained', 'muddy', 'open', 'some', 'iced']), text_(r.c, 120), text_(r.x, 120), text_(r.n, 500), text_(r.by, 24), r.w];
    sh.appendRow(row); sh.getRange(sh.getLastRow(), 6).setNumberFormat('@').setValue(r.d);
    c.put(hour, String(n + 1), 3600);
    if (MailApp.getRemainingDailyQuota() > 5) mail_(row);
  } finally { lock.releaseLock(); }
  return json_({ok: 1});
}
function mail_(v) {
  var u = ScriptApp.getService().getUrl() + '?k=' + PropertiesService.getScriptProperties().getProperty('key') + '&id=' + v[0] + '&a=';
  var esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var line = function (l, x) { return x ? '<p style="margin:4px 0"><b>' + l + ':</b> ' + esc(x) + '</p>' : ''; };
  var btn = function (a, t, c) { return '<a href="' + u + a + '" style="display:inline-block;padding:12px 22px;margin:14px 10px 0 0;border-radius:8px;color:#fff;text-decoration:none;font-weight:bold;background:' + c + '">' + t + '</a>'; };
  MailApp.sendEmail({to: Session.getEffectiveUser().getEmail(), subject: 'Cutbank report: ' + v[3] + ' (' + v[6] + ')', name: 'Cutbank', htmlBody:
    '<h2 style="margin:0 0 8px">' + esc(v[3]) + ', ' + v[4] + '</h2>' + line('Date', v[5]) + line('How it was', v[6]) + line('Fish', v[7]) + line('Water', v[8]) + line('Caught', v[9]) + line('What worked', v[10]) + line('Note', v[11]) + line('Name', v[12]) +
    btn('ok', 'Approve', '#157a43') + btn('no', 'Delete', '#b3293a') + '<p style="color:#666;margin-top:16px">Nothing shows on Cutbank unless you approve it.</p>'});
}
function doGet(e) {
  var q = e.parameter || {}, p = PropertiesService.getScriptProperties();
  if (q.a) {   // from the email
    var msg = 'That link doesn\'t work.';
    if (q.k && q.k === p.getProperty('key')) {
      var sh = sheet_(), v = sh.getDataRange().getValues(); msg = 'That report is already gone.';
      for (var i = 1; i < v.length; i++) if (v[i][0] === q.id) {
        if (q.a === 'ok') { sh.getRange(i + 1, 2).setValue('ok'); msg = 'Approved. It\'s on Cutbank now.'; } else { sh.getRange(i + 1, 2).setValue('no'); msg = 'Deleted. It won\'t show on Cutbank.'; }
        break;
      }
      CacheService.getScriptCache().remove('list');
    }
    return HtmlService.createHtmlOutput('<div style="font:20px system-ui;padding:40px 20px">' + msg + '</div>').addMetaTag('viewport', 'width=device-width,initial-scale=1');
  }
  var c = CacheService.getScriptCache(), hit = c.get('list'); if (hit) return ContentService.createTextOutput(hit).setMimeType(ContentService.MimeType.JSON);
  var rows = sheet_().getDataRange().getValues(), out = [], old = new Date(Date.now() - 45 * 864e5), un = function (s) { return String(s).replace(/^'/, ''); };
  for (var j = rows.length - 1; j > 0 && out.length < 400; j--) {
    var r = rows[j]; if (r[1] !== 'ok' || new Date(r[2]) < old) continue;
    var d = r[5] instanceof Date ? Utilities.formatDate(r[5], Session.getScriptTimeZone(), 'yyyy-MM-dd') : String(r[5]);
    out.push({w: r[13], d: d, h: r[6], f: r[7], k: r[8], c: un(r[9]), x: un(r[10]), n: un(r[11]), by: un(r[12])});
  }
  out.sort(function (a, b) { return a.d < b.d ? 1 : -1; });
  var s = JSON.stringify({r: out}); if (s.length < 95000) c.put('list', s, 300);
  return ContentService.createTextOutput(s).setMimeType(ContentService.MimeType.JSON);
}
