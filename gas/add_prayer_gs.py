import codecs
import re

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

# 1. Update getInitData to fetch prayer_log
prayer_fetch_code = '''
  // Fetch Prayer Log
  var prayerSheet = ss.getSheetByName("prayer_log");
  var prayer = [];
  if (prayerSheet) {
    var pData = prayerSheet.getDataRange().getValues();
    if (pData.length > 1) {
      var pHeaders = pData[0];
      var pdIdx = pHeaders.indexOf("날짜");
      var pnIdx = pHeaders.indexOf("이름");
      var pgIdx = pHeaders.indexOf("소그룹");
      var pcIdx = pHeaders.indexOf("내용");
      var paIdx = pHeaders.indexOf("작성자");
      
      for (var i = 1; i < pData.length; i++) {
        var row = pData[i];
        var rDate = row[pdIdx];
        var dStr = (rDate instanceof Date) ? Utilities.formatDate(rDate, Session.getScriptTimeZone(), "yyyy-MM-dd") : String(rDate);
        prayer.push({
          "날짜": dStr,
          "이름": String(row[pnIdx] || ""),
          "소그룹": String(row[pgIdx] || ""),
          "내용": String(row[pcIdx] || ""),
          "작성자": String(row[paIdx] || "")
        });
      }
    }
  }

  return {
'''
text = text.replace('  return {\n    members: members,', prayer_fetch_code + '    members: members,\n    prayer: prayer,')

# 2. Add submitPrayer function
submit_prayer_code = '''
function submitPrayer(payload) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("prayer_log");
  if (!sheet) {
    sheet = ss.insertSheet("prayer_log");
    sheet.appendRow(["날짜", "이름", "소그룹", "내용", "작성자"]);
  }
  
  sheet.appendRow([payload.date, payload.name, payload.group, payload.content, payload.author]);
  return { success: true };
}
'''
text += '\n' + submit_prayer_code

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
