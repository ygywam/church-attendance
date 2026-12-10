import codecs

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    code_gs = f.read()

signup_func = """
/**
 * 회원가입 처리 함수
 */
function processSignup(name, id, pw) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("users");
  if (!sheet) return { success: false, message: "users 시트가 없습니다." };

  var data = sheet.getDataRange().getValues();
  if (data.length <= 1) return { success: false, message: "users 시트에 데이터가 없습니다." };

  var headers = data[0];
  var idIdx = headers.indexOf("아이디");
  var pwIdx = headers.indexOf("비밀번호");
  var nameIdx = headers.indexOf("이름");

  if (nameIdx === -1 || idIdx === -1 || pwIdx === -1) {
    return { success: false, message: "users 시트 형식이 잘못되었습니다." };
  }

  // Check if ID already exists
  for (var i = 1; i < data.length; i++) {
    if (String(data[i][idIdx]) === String(id)) {
      return { success: false, message: "이미 사용 중인 아이디입니다." };
    }
  }

  // Find the user by name and check if ID is empty
  for (var i = 1; i < data.length; i++) {
    var row = data[i];
    if (String(row[nameIdx]) === String(name)) {
      var existingId = String(row[idIdx] || "").trim();
      if (existingId !== "") {
        return { success: false, message: "해당 이름은 이미 가입되어 있습니다. 비밀번호 초기화는 관리자에게 문의하세요." };
      }
      
      // Update the row (Row numbers in Google Sheets are 1-indexed, data[i] is at row i+1)
      sheet.getRange(i + 1, idIdx + 1).setValue(id);
      sheet.getRange(i + 1, pwIdx + 1).setValue(pw);
      
      return { success: true, message: "회원가입이 완료되었습니다! 이제 로그인해 주세요." };
    }
  }

  return { success: false, message: "'" + name + "' 님은 users 시트 명단에 없습니다. 관리자에게 문의하세요." };
}
"""

if "function processSignup" not in code_gs:
    code_gs += signup_func
    with codecs.open('Code.gs', 'w', 'utf-8') as f:
        f.write(code_gs)
