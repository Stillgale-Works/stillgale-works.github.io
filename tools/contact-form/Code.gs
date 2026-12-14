/**
 * Stillgale Works contact form relay (Google Apps Script web app).
 *
 * Receives the website's contact form as a JSON POST and mails it to the
 * Stillgale Works inbox. Nothing is stored: the message exists only as that mail.
 *
 * Deploy: Deploy > New deployment > Web app, "Execute as: Me",
 * "Who has access: Anyone". Put the /exec URL into site.json (contact_endpoint).
 * After changing this file: Deploy > Manage deployments > edit > New version,
 * so the URL stays the same.
 */

var INBOX = 'stillgaleworks@gmail.com';
var TOPICS = ['General', 'Support', 'Press', 'Partnership'];
var MAX_PER_HOUR = 20;      // across all senders; Gmail allows about 100 mails a day
var MIN_SECONDS = 3;        // a person needs longer than this to fill the form

function doPost(e) {
  try {
    var data = JSON.parse((e && e.postData && e.postData.contents) || '{}');

    // Spam traps: a hidden field people never fill, and a form sent too fast.
    // Both answer "ok" so a bot learns nothing.
    if (clean_(data.website, 200) || Number(data.elapsed) < MIN_SECONDS) {
      return reply_({ ok: true });
    }

    var name = clean_(data.name, 100);
    var email = clean_(data.email, 200);
    var topic = TOPICS.indexOf(data.topic) >= 0 ? data.topic : 'General';
    var message = String(data.message || '').replace(/\r\n?/g, '\n').trim().slice(0, 5000);

    if (!name || !message || !/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}$/.test(email)) {
      return reply_({ ok: false, error: 'invalid' });
    }
    if (!underLimit_()) {
      return reply_({ ok: false, error: 'busy' });
    }

    MailApp.sendEmail({
      to: INBOX,
      replyTo: email,
      name: 'Stillgale Works website',
      subject: '[Website] ' + topic + ': ' + name,
      body: 'Topic: ' + topic + '\nName: ' + name + '\nEmail: ' + email + '\n\n' + message +
        '\n\n--\nSent through the contact form on the Stillgale Works website.'
    });
    return reply_({ ok: true });
  } catch (error) {
    return reply_({ ok: false, error: 'server' });
  }
}

function doGet() {
  return reply_({ ok: true, service: 'Stillgale Works contact form' });
}

/** One line of plain text: no line breaks (mail header safety), trimmed, capped. */
function clean_(value, max) {
  return String(value || '').replace(/[\r\n\t]+/g, ' ').trim().slice(0, max);
}

function underLimit_() {
  var lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    var cache = CacheService.getScriptCache();
    var key = 'sent-' + Utilities.formatDate(new Date(), 'UTC', 'yyyyMMddHH');
    var count = Number(cache.get(key) || 0);
    if (count >= MAX_PER_HOUR) return false;
    cache.put(key, String(count + 1), 3700);
    return true;
  } finally {
    lock.releaseLock();
  }
}

function reply_(body) {
  return ContentService.createTextOutput(JSON.stringify(body))
    .setMimeType(ContentService.MimeType.JSON);
}
