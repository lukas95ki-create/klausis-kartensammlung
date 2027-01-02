/**
 * @OnlyCurrentDoc
 * Abgleich für Klausis Kartensammlung. Gehört in eine leere, private Google-Tabelle
 * (Erweiterungen > Apps Script). Einrichtung: siehe README.md, Abschnitt „Handy und PC abgleichen“.
 */
var KARTE = /^(de|en|ja|ko|zh|tw)\|[^|]{1,90}\|[^|]{1,90}$/;

// Einmal ausführen: legt die Blätter und den geheimen Schlüssel an
function einrichten() {
  var tab = SpreadsheetApp.getActive(), p = PropertiesService.getScriptProperties();
  var key = p.getProperty('key');
  if (!key) { key = (Utilities.getUuid() + Utilities.getUuid()).replace(/-/g, ''); p.setProperty('key', key); }
  var b = tab.getSheetByName('Bestand') || tab.insertSheet('Bestand');
  b.getRange(1, 1, 1, 5).setValues([['Karte', 'Anzahl', 'Geändert', 'Stand', 'Woher, wann, Wert']]);
  var e = tab.getSheetByName('Einrichtung') || tab.insertSheet('Einrichtung');
  e.getRange(1, 1, 3, 1).setValues([['Web-App-URL hier rechts einfügen:'], ['Link für Klausi (geheim halten):'], ['Diesen Link auf jedem Gerät einmal öffnen.']]);
  // Semikolons gelten in jeder Tabellensprache, Kommas in deutschen Tabellen nicht
  e.getRange(2, 2).setFormula('=IF(B1="";"";IFERROR("https://lukas95ki-create.github.io/klausis-kartensammlung/#sync="&REGEXEXTRACT(B1;"/s/([A-Za-z0-9_-]+)/exec")&".' + key + '";"Das ist nicht die Web-App-URL. Sie endet auf /exec."))');
  e.setColumnWidth(1, 260); e.setColumnWidth(2, 700);
  tab.setActiveSheet(e);
}

function doGet() { return antwort({ ok: true, info: 'Der Abgleich läuft.' }); }

// Anfrage: {key, since, changes:{Karte:[Anzahl, Zeit, {h:Herkunft, d:Datum, w:Wert in Cent}]}}. Antwort: alles, was seit „since“ neu ist
function doPost(anfrage) {
  var lock = LockService.getScriptLock();
  try {
    var q = JSON.parse(anfrage.postData.contents);
    var key = PropertiesService.getScriptProperties().getProperty('key');
    if (!key || q.key !== key) return antwort({ ok: false, error: 'key' });
    lock.waitLock(25000);
    var b = SpreadsheetApp.getActive().getSheetByName('Bestand');
    var n = b.getLastRow() - 1, rows = n > 0 ? b.getRange(2, 1, n, 5).getValues() : [], pos = {}, rev = 0;
    rows.forEach(function (r, i) { pos[r[0]] = i; if (r[3] > rev) rev = r[3]; });
    var neu = rev + 1, dirty = [], alt = rows.length, c = q.changes || {};
    Object.keys(c).forEach(function (k) {
      var v = c[k];
      if (!KARTE.test(k) || !Array.isArray(v) || !isFinite(v[0]) || !isFinite(v[1])) return;
      var a = Math.max(0, Math.floor(v[0])), t = Math.floor(v[1]), i = pos[k], m = infos(v[2]);
      if (i === undefined) { pos[k] = rows.length; rows.push([k, a, t, neu, m]); }
      else if (t > rows[i][2] || (t === rows[i][2] && a > rows[i][1])) { rows[i] = [k, a, t, neu, m || rows[i][4]]; if (i < alt) dirty.push(i); }
    });
    if (dirty.length > 20) b.getRange(2, 1, alt, 5).setValues(rows.slice(0, alt));
    else dirty.forEach(function (i) { b.getRange(i + 2, 1, 1, 5).setValues([rows[i]]); });
    if (rows.length > alt) {
      var fehlt = rows.length + 1 - b.getMaxRows();
      if (fehlt > 0) b.insertRowsAfter(b.getMaxRows(), fehlt);
      b.getRange(alt + 2, 1, rows.length - alt, 5).setValues(rows.slice(alt));
    }
    if (dirty.length || rows.length > alt) rev = neu;
    var since = q.since > rev ? 0 : q.since || 0, out = {};
    rows.forEach(function (r) { if (r[3] > since) out[r[0]] = r[4] ? [r[1], r[2], JSON.parse(r[4])] : [r[1], r[2]]; });
    SpreadsheetApp.flush();
    return antwort({ ok: true, rev: rev, changes: out });
  } catch (e) {
    return antwort({ ok: false, error: String(e) });
  } finally { try { lock.releaseLock(); } catch (e) {} }
}

// Nur die drei bekannten Angaben übernehmen, als Text für die fünfte Spalte
function infos(m) {
  if (!m || typeof m !== 'object') return '';
  var o = {};
  if (/^[zktg]$/.test(m.h)) o.h = m.h;
  if (/^\d{4}-\d\d-\d\d$/.test(m.d)) o.d = m.d;
  if (typeof m.w === 'number' && m.w >= 0 && m.w < 1e9) o.w = Math.round(m.w);
  return JSON.stringify(o);
}

function antwort(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
