import codecs
import re

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

# Replace getNotice and saveNotice
notice_code = '''
function getNotice() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("notices");
  if (!sheet) return "공지사항이 없습니다.";
  
  var data = sheet.getDataRange().getValues();
  if (data.length <= 1) return "공지사항이 없습니다.";
  
  // Find the latest notice (last row)
  var lastRow = data[data.length - 1];
  // Column B (index 1) is 내용
  return lastRow[1] || "공지사항이 없습니다.";
}

function saveNotice(text) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("notices");
  if (!sheet) {
    sheet = ss.insertSheet("notices");
    sheet.appendRow(["날짜", "내용", "작성자"]);
  }
  
  var today = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), "yyyy-MM-dd");
  sheet.appendRow([today, text, "관리자"]);
  
  return { success: true, message: "공지사항이 저장되었습니다." };
}
'''

text = re.sub(r'function getNotice\(\) \{.*?\}\s*function saveNotice\(text\) \{.*?\}', notice_code.strip(), text, flags=re.DOTALL)

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
