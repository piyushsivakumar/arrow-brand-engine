/**
 * Review requests. Paste into a Google Sheet (Extensions > Apps Script), set REVIEW_LINK
 * in Project Settings > Script properties, then run setup() once and approve the permissions.
 * Sheet tab "Jobs": Job date | Client name | Email | Done (tick) | Asked on | Reminded on | Reviewed (tick) | Opt out (tick)
 * Every client is asked, never only the happy ones, and nothing is offered in return.
 */
var TAB = 'Jobs';
var BUSINESS = 'Arrow Janitor Service'; // change for another business
var REMIND_AFTER_DAYS = 4, ASK_AGAIN_AFTER_DAYS = 90, DAILY_LIMIT = 20;

function setup() {
  var ss = SpreadsheetApp.getActive();
  var sh = ss.getSheetByName(TAB) || ss.insertSheet(TAB);
  sh.getRange(1, 1, 1, 8).setValues([['Job date', 'Client name', 'Email', 'Done', 'Asked on', 'Reminded on', 'Reviewed', 'Opt out']]).setFontWeight('bold');
  sh.setFrozenRows(1);
  ['D2:D500', 'G2:H500'].forEach(function (a) { sh.getRange(a).insertCheckboxes(); });
  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('sendRequests').timeBased().everyDays(1).atHour(16).create();
}

function sendRequests() {
  var link = PropertiesService.getScriptProperties().getProperty('REVIEW_LINK');
  if (!link) throw new Error('Set the REVIEW_LINK script property first.');
  var sh = SpreadsheetApp.getActive().getSheetByName(TAB);
  var rows = sh.getDataRange().getValues(), now = new Date(), sent = 0, DAY = 86400000;
  var lastAsked = {};
  rows.slice(1).forEach(function (r) {
    var e = String(r[2]).trim().toLowerCase();
    if (r[4] && (!lastAsked[e] || r[4] > lastAsked[e])) lastAsked[e] = r[4];
  });
  var optedOut = {};
  rows.slice(1).forEach(function (r) { if (r[7] === true) optedOut[String(r[2]).trim().toLowerCase()] = true; });
  for (var i = 1; i < rows.length && sent < DAILY_LIMIT; i++) {
    var r = rows[i], email = String(r[2]).trim(), key = email.toLowerCase(), name = String(r[1]).split(' ')[0] || 'there';
    if (r[3] !== true || !email || optedOut[key] || r[6] === true) continue;
    var first = !r[4] && (!lastAsked[key] || now - lastAsked[key] > ASK_AGAIN_AFTER_DAYS * DAY);
    var remind = r[4] && !r[5] && now - r[4] >= REMIND_AFTER_DAYS * DAY;
    if (!first && !remind) continue;
    var body = 'Hi ' + name + ',\n\n' +
      (first ? 'Thank you for having us clean. Would you leave us an honest Google review? It takes about a minute:\n'
             : 'A quick reminder, only once. If you have a minute, here is the review link:\n') +
      link + '\n\nThank you,\n' + BUSINESS + '\n\nReply "no more" and we will not ask again.';
    GmailApp.sendEmail(email, first ? 'How did we do?' : 'Reminder: how did we do?', body, { name: BUSINESS });
    sh.getRange(i + 1, first ? 5 : 6).setValue(now);
    lastAsked[key] = now;
    sent++;
  }
}
