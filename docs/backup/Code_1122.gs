/**
 * 회정교회 출석체크 웹앱 (GAS)
 */

function doGet(e) {
  var htmlTemplate = HtmlService.createTemplateFromFile('index');
  return htmlTemplate.evaluate()
      .setTitle('회정교회 출석부')
      .addMetaTag('viewport', 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no');
}

// 요일 및 그룹에 따른 모임 설정을 반환
function getMeetingConfig() {
  return {
    "adult": ["주일 1부", "주일 2부", "주일 오후", "소그룹 모임"],
    "youth": ["중고등부", "주일 1부", "주일 2부", "주일 오후"],
    "young": ["청년부", "주일 1부", "주일 2부", "주일 오후"],
    "kids": ["주일학교"],
    "wednesday": ["수요예배"],
    "friday": ["금요철야"]
  };
}

/**
 * 앱 초기화 및 날짜 변경 시 호출되어 명단과 해당 날짜의 기존 출석 기록을 가져옵니다.
 */
function normalizeDateStr(val, tz) {
  if (!val) return "";
  if (val instanceof Date) {
    return Utilities.formatDate(val, tz || Session.getScriptTimeZone(), "yyyy-MM-dd");
  }
  var s = String(val).trim();
  s = s.replace(/\.\s*/g, '-').replace(/-$/, '');
  var parts = s.split('-');
  if (parts.length === 3) {
    var y = parts[0];
    var m = parts[1].length === 1 ? '0' + parts[1] : parts[1];
    var d = parts[2].length === 1 ? '0' + parts[2] : parts[2];
    return y + '-' + m + '-' + d;
  }
  return s;
}

function getInitData(dateStr) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var tz = Session.getScriptTimeZone();
  var targetDateStr = normalizeDateStr(dateStr, tz);
  
  // 1. 교인 명단 및 소속(그룹) 리스트 추출
  var memSheet = ss.getSheetByName("members");
  var members = [];
  var groups = [];
  if (memSheet) {
    var mData = memSheet.getDataRange().getValues();
    if (mData.length > 1) {
      var mHeaders = mData[0];
      for (var i = 1; i < mData.length; i++) {
        var obj = {};
        for (var j = 0; j < mHeaders.length; j++) {
          var val = mData[i][j];
          if (val instanceof Date) {
            val = normalizeDateStr(val, tz);
          }
          obj[mHeaders[j]] = val;
        }
        obj["rowIdx"] = i + 1;
        members.push(obj);
        var grp = obj["소그룹"];
        if (grp && groups.indexOf(grp) === -1) groups.push(grp);
      }
    }
  }
  groups.sort();

  // 2. 선택한 날짜의 기존 출석 기록 가져오기 (체크박스 복원을 위함)
  var attSheet = ss.getSheetByName("attendance_log");
  var attendance = [];
  if (attSheet) {
    var aData = attSheet.getDataRange().getValues();
    if (aData.length > 1) {
      var aHeaders = aData[0];
      var dateIdx = aHeaders.indexOf("날짜");
      for (var i = 1; i < aData.length; i++) {
        var rowDate = aData[i][dateIdx];
        var rowDateStr = normalizeDateStr(rowDate, tz);
        if (rowDateStr === targetDateStr) {
          var obj = {};
          for (var j = 0; j < aHeaders.length; j++) {
            var val = aData[i][j];
            if (val instanceof Date) {
              val = normalizeDateStr(val, tz);
            }
            obj[aHeaders[j]] = val;
          }
          attendance.push(obj);
        }
      }
    }
  }

  // 3. 기도 제목 가져오기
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
        var dStr = normalizeDateStr(rDate, tz);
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

  // 4. 사역 보고 가져오기
  var repSheet = ss.getSheetByName("reports");
  var reports = [];
  if (repSheet) {
    var rData = repSheet.getDataRange().getValues();
    if (rData.length > 1) {
      var rHeaders = rData[0];
      var rdIdx = rHeaders.indexOf("날짜");
      var raIdx = rHeaders.indexOf("작성자");
      var rcIdx = rHeaders.indexOf("내용");
      var ransIdx = rHeaders.indexOf("답변");
      
      for (var i = 1; i < rData.length; i++) {
        var row = rData[i];
        var dStr = normalizeDateStr(row[rdIdx], tz);
        reports.push({
          rowIdx: i + 1,
          date: dStr,
          author: String(row[raIdx] || ""),
          content: String(row[rcIdx] || ""),
          reply: ransIdx !== -1 ? String(row[ransIdx] || "") : ""
        });
      }
    }
  }

  // Date 객체 제거를 위해 JSON 직렬화 후 반환 (google.script.run null 버그 완벽 방지)
  return JSON.parse(JSON.stringify({
    members: members,
    prayer: prayer,
    reports: reports,
    groups: groups,
    attendance: attendance,
    config: getMeetingConfig()
  }));
}

function saveAttendanceFull(date, grp, targetMeetings, attendedData) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var tz = Session.getScriptTimeZone();
  var sheet = ss.getSheetByName("attendance_log");
  
  if (!sheet) {
    sheet = ss.insertSheet("attendance_log");
    sheet.appendRow(["날짜", "모임명", "이름", "소그룹", "출석여부"]);
  }
  
  var data = sheet.getDataRange().getValues();
  var headers = data[0];
  var dateIdx = headers.indexOf("날짜");
  var meetingIdx = headers.indexOf("모임명");
  var groupIdx = headers.indexOf("소그룹");
  
  var newRows = [headers];
  var targetDateStr = normalizeDateStr(date, tz);
  
  // 1. 덮어쓰기: 기존 데이터 중 [해당 날짜 + 해당 그룹 + 대상 모임명]에 속하는 데이터는 제외(삭제)
  for (var i = 1; i < data.length; i++) {
    var row = data[i];
    var rowDate = row[dateIdx];
    var rowDateStr = normalizeDateStr(rowDate, tz);
    
    var isSameDate = (rowDateStr === targetDateStr);
    var isSameGroup = (grp === "전체 보기" || String(row[groupIdx]).trim() === String(grp).trim());
    var isTargetMeeting = (targetMeetings.indexOf(row[meetingIdx]) !== -1);
    
    if (isSameDate && isSameGroup && isTargetMeeting) {
      continue; // 이 조건에 맞으면 나중에 새로 들어갈 데이터이므로 제외
    }
    
    // 날짜 컬럼을 표준 문자열 형식으로 보존
    var cleanRow = [];
    for (var j = 0; j < row.length; j++) {
      var val = row[j];
      if (j === dateIdx && val instanceof Date) {
        val = normalizeDateStr(val, tz);
      }
      cleanRow.push(val);
    }
    newRows.push(cleanRow);
  }
  
  // 2. 새로 체크된 데이터 배열에 추가
  for (var i = 0; i < attendedData.length; i++) {
    var m = attendedData[i];
    newRows.push([targetDateStr, m.meeting, m.name, m.group, "출석"]);
  }
  
  // 3. 시트 전체를 지우고 새로 구성된 배열로 한 번에 쓰기 (속도 및 중복 방지)
  sheet.clearContents();
  sheet.getRange(1, 1, newRows.length, headers.length).setValues(newRows);
  
  return { success: true, count: attendedData.length };
}


/**
 * 통계용 데이터 가져오기
 */
function getStatsData(startDateStr, endDateStr, grp) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var tz = Session.getScriptTimeZone();
  var attSheet = ss.getSheetByName("attendance_log");
  if (!attSheet) return [];
  
  var data = attSheet.getDataRange().getValues();
  if (data.length <= 1) return [];
  
  var headers = data[0];
  var dateIdx = headers.indexOf("날짜");
  var groupIdx = headers.indexOf("소그룹");
  
  var result = [];
  var sNormalized = normalizeDateStr(startDateStr, tz);
  var eNormalized = normalizeDateStr(endDateStr, tz);
  
  for (var i = 1; i < data.length; i++) {
    var row = data[i];
    var rowDate = row[dateIdx];
    var rowDateStr = normalizeDateStr(rowDate, tz);
    
    if (rowDateStr && rowDateStr >= sNormalized && rowDateStr <= eNormalized) {
      if (grp === "전체 보기" || String(row[groupIdx]).trim() === String(grp).trim()) {
        var obj = {};
        for (var j = 0; j < headers.length; j++) {
          var val = row[j];
          if (val instanceof Date) {
            val = normalizeDateStr(val, tz);
          }
          obj[headers[j]] = val;
        }
        obj["날짜문자열"] = rowDateStr;
        result.push(obj);
      }
    }
  }
  return JSON.parse(JSON.stringify(result));
}

function processLogin(username, password) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("users");
  if (!sheet) return { success: false, message: "users 시트가 없습니다." };

  var data = sheet.getDataRange().getValues();
  if (data.length <= 1) return { success: false, message: "등록된 사용자가 없습니다." };

  var headers = data[0];
  var idIdx = headers.indexOf("아이디");
  var pwIdx = headers.indexOf("비밀번호");
  var nameIdx = headers.indexOf("이름");
  var roleIdx = headers.indexOf("역할");
  var groupIdx = headers.indexOf("담당소그룹");

  if (idIdx === -1 || pwIdx === -1) return { success: false, message: "users 시트 형식이 잘못되었습니다. (아이디/비밀번호 열 필요)" };

  for (var i = 1; i < data.length; i++) {
    var row = data[i];
    if (String(row[idIdx]) === String(username) && String(row[pwIdx]) === String(password)) {
      var groupsStr = row[groupIdx] !== undefined ? String(row[groupIdx]) : "";
      var groups = groupsStr.split(",").map(function(s){return s.trim();}).filter(function(s){return s;});
      return {
        success: true,
        user: {
          id: row[idIdx],
          name: row[nameIdx] !== undefined ? row[nameIdx] : "",
          role: row[roleIdx] !== undefined ? row[roleIdx] : "",
          groups: groups
        }
      };
    }
  }
  return { success: false, message: "아이디 또는 비밀번호가 일치하지 않습니다." };
}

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


function getNotice() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("notices");
  if (!sheet) return { date: "", content: "공지사항이 없습니다." };
  
  var data = sheet.getDataRange().getValues();
  if (data.length <= 1) return { date: "", content: "공지사항이 없습니다." };
  
  var lastRow = data[data.length - 1];
  var dateStr = (lastRow[0] instanceof Date) ? Utilities.formatDate(lastRow[0], Session.getScriptTimeZone(), "yyyy-MM-dd") : String(lastRow[0]);
  return { date: dateStr, content: lastRow[1] || "공지사항이 없습니다." };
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


function submitReport(payload) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("reports");
  if (!sheet) {
    sheet = ss.insertSheet("reports");
    sheet.appendRow(["날짜", "작성자", "내용", "답변"]);
  }
  var headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  var dIdx = headers.indexOf("날짜") + 1;
  var cIdx = headers.indexOf("내용") + 1;
  
  if (payload.rowIdx) {
    // Edit existing
    if(dIdx > 0) sheet.getRange(payload.rowIdx, dIdx).setValue(payload.date);
    if(cIdx > 0) sheet.getRange(payload.rowIdx, cIdx).setValue(payload.content);
  } else {
    // Create new
    sheet.appendRow([payload.date, payload.author, payload.content, ""]);
  }
  return { success: true };
}

function deleteReport(rowIdx) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("reports");
  if(sheet && rowIdx > 1) {
    sheet.deleteRow(rowIdx);
    return { success: true };
  }
  return { success: false, message: "Sheet or row not found" };
}

function submitReportReply(payload) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName("reports");
  if (!sheet) return { success: false };
  var headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  var aIdx = headers.indexOf("답변") + 1;
  if(aIdx > 0) {
    sheet.getRange(payload.rowIdx, aIdx).setValue(payload.reply);
    return { success: true };
  }
  return { success: false };
}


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
