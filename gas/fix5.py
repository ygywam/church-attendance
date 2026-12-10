import codecs

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    content = f.read()

new_func = """

/**
 * 통계용 데이터 가져오기
 */
function getStatsData(startDateStr, endDateStr, grp) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var attSheet = ss.getSheetByName("attendance_log");
  if (!attSheet) return [];
  
  var data = attSheet.getDataRange().getValues();
  if (data.length <= 1) return [];
  
  var headers = data[0];
  var dateIdx = headers.indexOf("날짜");
  var groupIdx = headers.indexOf("소그룹");
  
  var result = [];
  var sDate = new Date(startDateStr);
  var eDate = new Date(endDateStr);
  eDate.setHours(23,59,59);
  
  for (var i = 1; i < data.length; i++) {
    var row = data[i];
    var rowDate = row[dateIdx];
    var d = null;
    
    if (rowDate instanceof Date) {
      d = rowDate;
    } else {
      d = new Date(rowDate);
      if(isNaN(d.getTime())) {
         var parts = String(rowDate).split('-');
         if(parts.length === 3) {
            d = new Date(parts[0], parseInt(parts[1])-1, parts[2]);
         }
      }
    }
    
    if (d && !isNaN(d.getTime()) && d >= sDate && d <= eDate) {
      if (grp === "전체 보기" || row[groupIdx] == grp) {
        var obj = {};
        for (var j = 0; j < headers.length; j++) {
           obj[headers[j]] = row[j];
        }
        var dateStr = "";
        try { 
           dateStr = Utilities.formatDate(d, Session.getScriptTimeZone(), "yyyy-MM-dd"); 
        } catch(e) {
           dateStr = String(rowDate);
        }
        obj["날짜문자열"] = dateStr;
        result.push(obj);
      }
    }
  }
  return result;
}
"""

if "function getStatsData" not in content:
    content += new_func
    with codecs.open('Code.gs', 'w', 'utf-8') as f:
        f.write(content)
