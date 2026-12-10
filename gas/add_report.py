import codecs
import re

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    gs_text = f.read()

report_fetch_code = '''
  // Fetch Reports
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
        var dStr = (row[rdIdx] instanceof Date) ? Utilities.formatDate(row[rdIdx], Session.getScriptTimeZone(), "yyyy-MM-dd") : String(row[rdIdx]);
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

  return {
'''
gs_text = gs_text.replace('  return {\n    members: members,\n    prayer: prayer,', report_fetch_code + '    members: members,\n    prayer: prayer,\n    reports: reports,')

report_api_code = '''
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
'''
gs_text += '\n' + report_api_code

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(gs_text)

# ----------------- index.html -----------------
with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. Add menu
menu_old = '''          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
        </div>'''
menu_new = '''          <div class="tab-item" onclick="switchTab('report', this)">📋 사역 보고</div>
          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
        </div>'''
html = html.replace(menu_old, menu_new)

# 2. Add sec-report
report_section = '''
      <div id="sec-report" class="container section">
        <h2 style="color: var(--color-primary); margin-bottom: 20px;">📋 사역 보고</h2>
        <div id="reportAdminView" style="display:none;">
          <div class="card">
            <h3 style="margin-bottom:15px; font-size:16px; color:#475569;">👑 관리자 모드: 보고서 확인 및 피드백</h3>
            <div style="display:flex; gap:10px; margin-bottom:15px; align-items:center;">
              <input type="date" id="repAdminStart" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px;">
              <span>~</span>
              <input type="date" id="repAdminEnd" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px;">
              <button onclick="renderReportTab()" class="auth-btn" style="padding:10px 15px; background:var(--color-primary); color:white; border:none; border-radius:8px; cursor:pointer;">조회</button>
            </div>
            <div id="reportAdminList" style="display:flex; flex-direction:column; gap:15px;"></div>
          </div>
        </div>
        
        <div id="reportUserView" style="display:none;">
          <div class="card">
            <h3 style="margin-bottom:15px; font-size:16px; color:#475569;">✏️ 새 사역보고 작성</h3>
            <div style="display:flex; gap:10px; margin-bottom:10px;">
              <input type="date" id="repUserDate" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; width:150px;">
            </div>
            <textarea id="repUserContent" placeholder="이번 주 모임 내용이나 특이사항을 기록해주세요." style="width:100%; height:120px; padding:10px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box; margin-bottom:10px; resize:vertical;"></textarea>
            <input type="hidden" id="repUserEditRow" value="">
            <div style="display:flex; gap:10px;">
              <button onclick="saveReport()" class="auth-btn" style="flex:1; padding:12px; background:var(--color-primary); color:white; border:none; border-radius:8px; font-weight:bold; cursor:pointer;" id="repUserSaveBtn">제출하기</button>
              <button onclick="cancelEditReport()" class="auth-btn" style="display:none; flex:1; padding:12px; background:#ef4444; color:white; border:none; border-radius:8px; font-weight:bold; cursor:pointer;" id="repUserCancelBtn">수정 취소</button>
            </div>
          </div>
          
          <div class="card" style="margin-top:20px;">
            <h3 style="margin-bottom:15px; font-size:16px; color:#475569;">📖 내 보고 내역</h3>
            <div id="reportUserList" style="display:flex; flex-direction:column; gap:15px;"></div>
          </div>
        </div>
      </div>
'''
html = html.replace('<div id="sec-prayer"', report_section + '\n      <div id="sec-prayer"')

# 3. Add report JS logic
report_js = '''
    // ====== Report Tab ======
    function renderReportTab() {
      if (!globalData || !globalData.reports || !currentUser) return;
      
      const adminView = document.getElementById("reportAdminView");
      const userView = document.getElementById("reportUserView");
      
      if (currentUser.role === 'admin') {
        adminView.style.display = "block";
        userView.style.display = "none";
        renderReportAdmin();
      } else {
        adminView.style.display = "none";
        userView.style.display = "block";
        renderReportUser();
      }
    }

    function renderReportAdmin() {
      const list = document.getElementById("reportAdminList");
      let startD = document.getElementById("repAdminStart").value;
      let endD = document.getElementById("repAdminEnd").value;
      
      let reps = globalData.reports;
      if (startD && endD) {
        reps = reps.filter(r => r.date >= startD && r.date <= endD);
      }
      reps.sort((a,b) => new Date(b.date) - new Date(a.date));
      
      if(reps.length === 0) {
        list.innerHTML = "<p style='color:#64748b; font-size:14px;'>조회된 보고서가 없습니다.</p>";
        return;
      }
      
      let html = "";
      reps.forEach(r => {
        html += `
          <div style="padding:15px; border:1px solid #e2e8f0; border-radius:8px; background:#f8fafc;">
            <div style="display:flex; justify-content:space-between; margin-bottom:10px; border-bottom:1px solid #cbd5e1; padding-bottom:5px;">
              <span style="font-weight:bold; color:var(--color-primary);">${r.date} | 작성: ${r.author}</span>
            </div>
            <div style="font-size:14px; color:#333; white-space:pre-wrap; margin-bottom:15px;">${r.content}</div>
            
            <div style="background:#eef2ff; padding:10px; border-radius:6px; border:1px dashed #cbd5e1;">
              <p style="margin:0 0 5px 0; font-size:13px; font-weight:bold; color:#4338ca;">목회자 피드백 남기기</p>
              <textarea id="repReply_${r.rowIdx}" style="width:100%; height:60px; padding:8px; border:1px solid #cbd5e1; border-radius:6px; box-sizing:border-box; margin-bottom:5px;">${r.reply}</textarea>
              <div style="display:flex; justify-content:flex-end; gap:5px;">
                <button onclick="saveReply(${r.rowIdx})" style="padding:6px 12px; background:#4338ca; color:white; border:none; border-radius:6px; cursor:pointer; font-size:12px;">피드백 저장</button>
                <button onclick="deleteReport(${r.rowIdx})" style="padding:6px 12px; background:#ef4444; color:white; border:none; border-radius:6px; cursor:pointer; font-size:12px;">보고서 삭제</button>
              </div>
            </div>
          </div>
        `;
      });
      list.innerHTML = html;
    }

    function renderReportUser() {
      const list = document.getElementById("reportUserList");
      let reps = globalData.reports.filter(r => r.author === currentUser.name);
      reps.sort((a,b) => new Date(b.date) - new Date(a.date));
      
      if(reps.length === 0) {
        list.innerHTML = "<p style='color:#64748b; font-size:14px;'>제출한 보고서가 없습니다.</p>";
        return;
      }
      
      let html = "";
      reps.forEach(r => {
        html += `
          <div style="padding:15px; border:1px solid #e2e8f0; border-radius:8px; background:#f8fafc;">
            <div style="display:flex; justify-content:space-between; margin-bottom:10px;">
              <span style="font-weight:bold; color:var(--color-primary);">${r.date} 제출</span>
              <div style="display:flex; gap:5px;">
                <button onclick="editReport(${r.rowIdx}, '${r.date}', \`${r.content.replace(/`/g, '\\`')}\`)" style="padding:4px 8px; background:#64748b; color:white; border:none; border-radius:4px; font-size:12px; cursor:pointer;">수정</button>
                <button onclick="deleteReport(${r.rowIdx})" style="padding:4px 8px; background:#ef4444; color:white; border:none; border-radius:4px; font-size:12px; cursor:pointer;">삭제</button>
              </div>
            </div>
            <div style="font-size:14px; color:#333; white-space:pre-wrap;">${r.content}</div>
        `;
        
        if (r.reply) {
          html += `
            <div style="margin-top:15px; background:#eef2ff; padding:10px; border-radius:6px; border-left:4px solid #4338ca;">
              <p style="margin:0 0 5px 0; font-size:13px; font-weight:bold; color:#4338ca;">목회자 피드백</p>
              <div style="font-size:13px; color:#333; white-space:pre-wrap;">${r.reply}</div>
            </div>
          `;
        }
        
        html += `</div>`;
      });
      list.innerHTML = html;
    }

    function saveReport() {
      const dateVal = document.getElementById("repUserDate").value;
      const content = document.getElementById("repUserContent").value.trim();
      const rowIdx = document.getElementById("repUserEditRow").value;
      
      if (!dateVal || !content) {
        alert("날짜와 내용을 입력해주세요.");
        return;
      }
      
      const payload = {
        rowIdx: rowIdx ? parseInt(rowIdx) : null,
        date: dateVal,
        author: currentUser.name,
        content: content
      };
      
      document.getElementById("repUserSaveBtn").innerText = "처리 중...";
      google.script.run
        .withSuccessHandler(res => {
          alert("보고서가 저장되었습니다.");
          document.getElementById("repUserContent").value = "";
          document.getElementById("repUserEditRow").value = "";
          document.getElementById("repUserSaveBtn").innerText = "제출하기";
          document.getElementById("repUserCancelBtn").style.display = "none";
          fetchData();
        })
        .withFailureHandler(err => {
          alert("오류: " + err.message);
          document.getElementById("repUserSaveBtn").innerText = "제출하기";
        })
        .submitReport(payload);
    }
    
    function editReport(rowIdx, date, content) {
      document.getElementById("repUserDate").value = date;
      document.getElementById("repUserContent").value = content;
      document.getElementById("repUserEditRow").value = rowIdx;
      document.getElementById("repUserSaveBtn").innerText = "수정 완료";
      document.getElementById("repUserCancelBtn").style.display = "block";
      window.scrollTo(0, 0);
    }
    
    function cancelEditReport() {
      document.getElementById("repUserContent").value = "";
      document.getElementById("repUserEditRow").value = "";
      document.getElementById("repUserSaveBtn").innerText = "제출하기";
      document.getElementById("repUserCancelBtn").style.display = "none";
    }

    function deleteReport(rowIdx) {
      if(!confirm("정말 이 보고서를 삭제하시겠습니까?")) return;
      google.script.run
        .withSuccessHandler(res => {
          alert("삭제되었습니다.");
          fetchData();
        })
        .withFailureHandler(err => alert("오류: " + err.message))
        .deleteReport(rowIdx);
    }

    function saveReply(rowIdx) {
      const replyText = document.getElementById(`repReply_${rowIdx}`).value;
      google.script.run
        .withSuccessHandler(res => {
          alert("피드백이 저장되었습니다.");
          fetchData();
        })
        .withFailureHandler(err => alert("오류: " + err.message))
        .submitReportReply({rowIdx: rowIdx, reply: replyText});
    }
    // ====== /Report Tab ======
'''
html = html.replace('function switchTab', report_js + '\n    function switchTab')

# 4. Add renderReportTab to fetchData & switchTab
html = html.replace('renderPrayerTab();', 'renderPrayerTab();\n          renderReportTab();')
html = html.replace('if (tabId === \'home\' && globalData)', 'if (tabId === \'report\') renderReportTab();\n      if (tabId === \'home\' && globalData)')

# 5. Initialize dates on showApp
init_dates = '''      document.getElementById("prayerDate").value = `${y}-${m}-${d}`;
      document.getElementById("repUserDate").value = `${y}-${m}-${d}`;
      const firstDay = `${y}-${m}-01`;
      document.getElementById("repAdminStart").value = firstDay;
      document.getElementById("repAdminEnd").value = `${y}-${m}-${d}`;
'''
html = html.replace('document.getElementById("prayerDate").value = `${y}-${m}-${d}`;', init_dates)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
