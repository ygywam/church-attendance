import codecs

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

members_old = '''      for (var i = 1; i < mData.length; i++) {
        var obj = {};
        for (var j = 0; j < mHeaders.length; j++) obj[mHeaders[j]] = mData[i][j];
        members.push(obj);'''

members_new = '''      for (var i = 1; i < mData.length; i++) {
        var obj = {};
        for (var j = 0; j < mHeaders.length; j++) obj[mHeaders[j]] = mData[i][j];
        obj["rowIdx"] = i + 1;
        members.push(obj);'''

text = text.replace(members_old, members_new)

# Add submitMember and deleteMember
member_api = '''
function submitMember(payload) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("members");
  if (!sheet) return { success: false, message: "members sheet not found" };
  
  var headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  
  var newRow = new Array(headers.length).fill("");
  
  var setVal = function(colName, val) {
    var idx = headers.indexOf(colName);
    if(idx !== -1) newRow[idx] = val;
  };
  
  setVal("이름", payload.name);
  setVal("생일", payload.birth);
  setVal("소그룹", payload.group);
  setVal("가족ID", payload.famId);
  setVal("직분", payload.role);
  setVal("성별", payload.gender);
  setVal("전화번호", payload.phone);
  
  if (payload.rowIdx) {
    sheet.getRange(payload.rowIdx, 1, 1, headers.length).setValues([newRow]);
  } else {
    sheet.appendRow(newRow);
  }
  return { success: true };
}

function deleteMember(rowIdx) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("members");
  if(sheet && rowIdx > 1) {
    sheet.deleteRow(rowIdx);
    return { success: true };
  }
  return { success: false, message: "Sheet or row not found" };
}
'''
text += '\n' + member_api

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
