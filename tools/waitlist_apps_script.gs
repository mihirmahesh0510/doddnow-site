/**
 * Dodd waitlist backend: Google Apps Script web app bound to a Google Sheet.
 *
 * Setup (about 3 minutes, $0):
 *   1. Create a Google Sheet (e.g. "Dodd waitlist").
 *   2. Extensions > Apps Script. Replace Code.gs with this file. Save.
 *   3. Pick `setup` in the function dropdown and click Run. Approve the
 *      permissions prompt (Sheets + send email as you). This adds the header row.
 *   4. Deploy > New deployment > type "Web app".
 *        Execute as: Me      Who has access: Anyone
 *      Click Deploy and copy the Web app URL (ends in /exec).
 *   5. Put that URL into the site: python3 -I tools/patch_waitlist.py index.html index.html <URL>
 *
 * After editing this script later, use Deploy > Manage deployments > edit >
 * Version: New version, so the /exec URL stays the same.
 */

const SHEET_NAME = 'Waitlist';
const NOTIFY_TO = 'mihir@doddnow.com';   // set to '' to turn off signup emails
const ROLES = ['Independent investor', 'Buy-side professional', 'Other'];
const HEADERS = ['timestamp', 'email', 'role', 'referrer', 'page', 'user_agent', 'client_ts'];
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

function setup() {
  sheet_();
  if (NOTIFY_TO) MailApp.getRemainingDailyQuota(); // triggers the email permission prompt
}

function doGet() {
  return json_({ ok: true, service: 'dodd-waitlist' });
}

function doPost(e) {
  let d;
  try {
    d = JSON.parse((e && e.postData && e.postData.contents) || '{}');
  } catch (err) {
    return json_({ ok: false, error: 'bad_json' });
  }

  // Honeypot: real visitors never see this field. Pretend success, store nothing.
  if (d.hp) return json_({ ok: true });

  const email = String(d.email || '').trim().toLowerCase().slice(0, 254);
  if (!EMAIL_RE.test(email)) return json_({ ok: false, error: 'bad_email' });
  const role = ROLES.indexOf(d.role) >= 0 ? d.role : 'Other';

  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);
    const sh = sheet_();
    const n = sh.getLastRow() - 1;
    if (n > 0) {
      const seen = sh.getRange(2, 2, n, 1).getValues().some(r => String(r[0]).replace(/^'/, '').toLowerCase() === email);
      if (seen) return json_({ ok: true, duplicate: true });
    }
    sh.appendRow([
      new Date(),
      cell_(email),
      role,
      cell_(d.referrer),
      cell_(d.page),
      cell_(d.ua),
      cell_(d.ts),
    ]);
  } catch (err) {
    return json_({ ok: false, error: 'store_failed' });
  } finally {
    lock.releaseLock();
  }

  if (NOTIFY_TO) {
    try {
      MailApp.sendEmail(NOTIFY_TO, 'Dodd waitlist: ' + email + ' (' + role + ')',
        'New beta signup\n\nEmail: ' + email + '\nRole: ' + role +
        '\nReferrer: ' + (d.referrer || '-') + '\nPage: ' + (d.page || '-') +
        '\n\nSheet: ' + SpreadsheetApp.getActiveSpreadsheet().getUrl());
    } catch (err) {
      // The row is saved; a mail quota hiccup should not fail the signup.
    }
  }
  return json_({ ok: true });
}

function sheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEADERS);
    sh.setFrozenRows(1);
  }
  return sh;
}

// Trim, cap length, and block spreadsheet formula injection (=, +, -, @).
function cell_(v) {
  const s = String(v == null ? '' : v).slice(0, 500);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
