import codecs

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

get_notice_old = '''function getNotice() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("notices");
  if (!sheet) return "공지사항이 없습니다.";
  
  var data = sheet.getDataRange().getValues();
  if (data.length <= 1) return "공지사항이 없습니다.";
  
  // Find the latest notice (last row)
  var lastRow = data[data.length - 1];
  // Column B (index 1) is 내용
  return lastRow[1] || "공지사항이 없습니다.";
}'''

get_notice_new = '''function getNotice() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("notices");
  if (!sheet) return { date: "", content: "공지사항이 없습니다." };
  
  var data = sheet.getDataRange().getValues();
  if (data.length <= 1) return { date: "", content: "공지사항이 없습니다." };
  
  var lastRow = data[data.length - 1];
  var dateStr = (lastRow[0] instanceof Date) ? Utilities.formatDate(lastRow[0], Session.getScriptTimeZone(), "yyyy-MM-dd") : String(lastRow[0]);
  return { date: dateStr, content: lastRow[1] || "공지사항이 없습니다." };
}'''

text = text.replace(get_notice_old, get_notice_new)

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
