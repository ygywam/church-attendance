import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Update Notice frontend to show date
notice_js_old = '''        .withSuccessHandler(function(res) {
          document.getElementById("noticeDisplay").innerText = res;
          document.getElementById("noticeInput").value = res;
        })'''
notice_js_new = '''        .withSuccessHandler(function(res) {
          let dateStr = res.date ? `[${res.date}] ` : "";
          document.getElementById("noticeDisplay").innerText = dateStr + res.content;
          document.getElementById("noticeInput").value = res.content;
        })'''
text = text.replace(notice_js_old, notice_js_new)

# 2. Add background image to #main-content
# Currently body has background color. The user wants the background inside the app to have the same photo but faint.
# The login background is: background: linear-gradient(rgba(37,99,235,0.85), rgba(29,78,216,0.9)), url('https://images.unsplash.com/photo-1438032005730-c779502fac39?q=80&w=2070&auto=format&fit=crop');
# We can add this to #main-content with a very high opacity overlay (like rgba(255,255,255,0.95))
css_main_content = '''
#main-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}
'''
css_main_content_new = '''
#main-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: linear-gradient(rgba(248, 250, 252, 0.92), rgba(248, 250, 252, 0.95)), url('https://images.unsplash.com/photo-1438032005730-c779502fac39?q=80&w=2070&auto=format&fit=crop');
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
}
'''
text = text.replace(css_main_content, css_main_content_new)
text = text.replace('background-color: var(--color-bg);', 'background-color: transparent;')

# 3. Add `명단 관리` menu
menu_old = '''          <div class="tab-item" onclick="switchTab('report', this)">📋 사역 보고</div>
          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>'''
menu_new = '''          <div class="tab-item" onclick="switchTab('report', this)">📋 사역 보고</div>
          <div class="tab-item" onclick="switchTab('members', this)">👥 명단 관리</div>
          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>'''
text = text.replace(menu_old, menu_new)

# 4. Add `sec-members` section
members_section = '''
      <div id="sec-members" class="container section">
        <h2 style="color: var(--color-primary); margin-bottom: 20px;">👥 명단 관리</h2>
        
        <div style="display:flex; gap:20px; margin-bottom:20px;">
          <div class="card" style="flex:1; text-align:center;">
            <p style="font-size:14px; color:#64748b; margin:0;">총 인원</p>
            <p id="memTotalCount" style="font-size:24px; font-weight:bold; color:var(--color-primary); margin:5px 0 0 0;">0명</p>
          </div>
          <div class="card" style="flex:1; text-align:center;">
            <p style="font-size:14px; color:#64748b; margin:0;">새 가족 등록 추천 ID</p>
            <p id="memNextFamId" style="font-size:24px; font-weight:bold; color:#10b981; margin:5px 0 0 0;">1</p>
          </div>
        </div>
        
        <p style="font-size:13px; color:#64748b;">💡 동일한 가족은 '가족ID'를 수동으로 동일하게 입력해 주세요. 기존 가족은 해당 ID를 확인하여 기입하세요.</p>
        
        <div class="card">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:15px;">
            <h3 style="margin:0; font-size:16px; color:#475569;">명단 목록</h3>
            <button onclick="openMemberModal()" style="padding:8px 12px; background:var(--color-primary); color:white; border:none; border-radius:6px; font-size:13px; font-weight:bold; cursor:pointer;">+ 새 인원 추가</button>
          </div>
          
          <div style="overflow-x:auto;">
            <table id="membersTable" style="width:100%; border-collapse:collapse; min-width:600px;">
              <thead>
                <tr style="background:#f1f5f9; border-bottom:2px solid #cbd5e1;">
                  <th style="padding:10px; text-align:left; color:#475569;">이름</th>
                  <th style="padding:10px; text-align:left; color:#475569;">생일</th>
                  <th style="padding:10px; text-align:left; color:#475569;">소그룹</th>
                  <th style="padding:10px; text-align:left; color:#475569;">직분</th>
                  <th style="padding:10px; text-align:center; color:#475569;">가족ID</th>
                  <th style="padding:10px; text-align:center; color:#475569;">관리</th>
                </tr>
              </thead>
              <tbody id="membersTbody"></tbody>
            </table>
          </div>
        </div>
      </div>
      
      <!-- Member Edit Modal -->
      <div id="memberModal" style="display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.5); z-index:2000; align-items:center; justify-content:center;">
        <div class="card" style="width:90%; max-width:400px; max-height:90vh; overflow-y:auto; position:relative;">
          <h3 id="memModalTitle" style="margin-top:0; color:var(--color-primary);">인원 추가</h3>
          
          <input type="hidden" id="memRowIdx">
          
          <div style="margin-bottom:10px;">
            <label style="display:block; font-size:13px; color:#64748b; margin-bottom:5px;">이름 *</label>
            <input type="text" id="memName" style="width:100%; padding:10px; border:1px solid #cbd5e1; border-radius:6px; box-sizing:border-box;">
          </div>
          <div style="margin-bottom:10px;">
            <label style="display:block; font-size:13px; color:#64748b; margin-bottom:5px;">생일 (예: 980515 또는 0515)</label>
            <input type="text" id="memBirth" style="width:100%; padding:10px; border:1px solid #cbd5e1; border-radius:6px; box-sizing:border-box;">
          </div>
          <div style="display:flex; gap:10px; margin-bottom:10px;">
            <div style="flex:1;">
              <label style="display:block; font-size:13px; color:#64748b; margin-bottom:5px;">소그룹</label>
              <input type="text" id="memGroup" style="width:100%; padding:10px; border:1px solid #cbd5e1; border-radius:6px; box-sizing:border-box;">
            </div>
            <div style="flex:1;">
              <label style="display:block; font-size:13px; color:#64748b; margin-bottom:5px;">가족ID</label>
              <input type="number" id="memFamId" style="width:100%; padding:10px; border:1px solid #cbd5e1; border-radius:6px; box-sizing:border-box;">
            </div>
          </div>
          <div style="display:flex; gap:10px; margin-bottom:10px;">
            <div style="flex:1;">
              <label style="display:block; font-size:13px; color:#64748b; margin-bottom:5px;">직분</label>
              <input type="text" id="memRole" style="width:100%; padding:10px; border:1px solid #cbd5e1; border-radius:6px; box-sizing:border-box;">
            </div>
            <div style="flex:1;">
              <label style="display:block; font-size:13px; color:#64748b; margin-bottom:5px;">성별</label>
              <select id="memGender" style="width:100%; padding:10px; border:1px solid #cbd5e1; border-radius:6px; box-sizing:border-box;">
                <option value="">선택</option>
                <option value="남">남</option>
                <option value="여">여</option>
              </select>
            </div>
          </div>
          <div style="margin-bottom:10px;">
            <label style="display:block; font-size:13px; color:#64748b; margin-bottom:5px;">전화번호</label>
            <input type="text" id="memPhone" style="width:100%; padding:10px; border:1px solid #cbd5e1; border-radius:6px; box-sizing:border-box;">
          </div>
          
          <div style="display:flex; gap:10px; margin-top:20px;">
            <button onclick="saveMemberData()" class="auth-btn" style="flex:1; padding:12px; background:var(--color-primary); color:white; border:none; border-radius:8px; font-weight:bold; cursor:pointer;" id="memSaveBtn">저장</button>
            <button onclick="closeMemberModal()" style="flex:1; padding:12px; background:#94a3b8; color:white; border:none; border-radius:8px; font-weight:bold; cursor:pointer;">취소</button>
          </div>
        </div>
      </div>
'''
text = text.replace('<div id="sec-report"', members_section + '\n      <div id="sec-report"')

# 5. Add members JS logic
members_js = '''
    // ====== Members Tab ======
    function renderMembersTab() {
      if (!globalData || !globalData.members || !currentUser) return;
      
      let target = [];
      let myGroups = currentUser.groups || [];
      if (currentUser.role === 'admin' || currentUser.role === 'viewer') {
        target = globalData.members;
      } else {
        target = globalData.members.filter(m => myGroups.includes(m["소그룹"]));
      }
      
      // Calculate Stats
      let maxFamId = 0;
      globalData.members.forEach(m => {
        let fId = parseInt(m["가족ID"]);
        if (!isNaN(fId) && fId > maxFamId) maxFamId = fId;
      });
      
      document.getElementById("memTotalCount").innerText = target.length + "명";
      document.getElementById("memNextFamId").innerText = (maxFamId + 1);
      
      // Render Table
      // Sort by Name for simplicity
      target.sort((a, b) => (a["이름"] || "").localeCompare(b["이름"] || ""));
      
      const tbody = document.getElementById("membersTbody");
      let html = "";
      target.forEach(m => {
        // Prepare stringified JSON for edit
        const safeData = JSON.stringify(m).replace(/'/g, "&#39;").replace(/"/g, "&quot;");
        html += `
          <tr style="border-bottom:1px solid #e2e8f0;">
            <td style="padding:10px;">${m["이름"] || ""}</td>
            <td style="padding:10px;">${m["생일"] || ""}</td>
            <td style="padding:10px;">${m["소그룹"] || ""}</td>
            <td style="padding:10px;">${m["직분"] || ""}</td>
            <td style="padding:10px; text-align:center;">${m["가족ID"] || ""}</td>
            <td style="padding:10px; text-align:center;">
              <button onclick="editMember(${m.rowIdx}, '${safeData}')" style="padding:4px 8px; background:#64748b; color:white; border:none; border-radius:4px; font-size:12px; cursor:pointer; margin-right:5px;">수정</button>
              <button onclick="deleteMember(${m.rowIdx})" style="padding:4px 8px; background:#ef4444; color:white; border:none; border-radius:4px; font-size:12px; cursor:pointer;">삭제</button>
            </td>
          </tr>
        `;
      });
      tbody.innerHTML = html;
    }

    function openMemberModal() {
      document.getElementById("memModalTitle").innerText = "새 인원 추가";
      document.getElementById("memRowIdx").value = "";
      document.getElementById("memName").value = "";
      document.getElementById("memBirth").value = "";
      document.getElementById("memGroup").value = "";
      document.getElementById("memFamId").value = "";
      document.getElementById("memRole").value = "";
      document.getElementById("memGender").value = "";
      document.getElementById("memPhone").value = "";
      
      document.getElementById("memberModal").style.display = "flex";
    }

    function editMember(rowIdx, jsonStr) {
      const data = JSON.parse(jsonStr.replace(/&quot;/g, '"').replace(/&#39;/g, "'"));
      document.getElementById("memModalTitle").innerText = "인원 수정";
      document.getElementById("memRowIdx").value = rowIdx;
      document.getElementById("memName").value = data["이름"] || "";
      document.getElementById("memBirth").value = data["생일"] || "";
      document.getElementById("memGroup").value = data["소그룹"] || "";
      document.getElementById("memFamId").value = data["가족ID"] || "";
      document.getElementById("memRole").value = data["직분"] || "";
      document.getElementById("memGender").value = data["성별"] || "";
      document.getElementById("memPhone").value = data["전화번호"] || "";
      
      document.getElementById("memberModal").style.display = "flex";
    }

    function closeMemberModal() {
      document.getElementById("memberModal").style.display = "none";
    }

    function saveMemberData() {
      const rowIdx = document.getElementById("memRowIdx").value;
      const payload = {
        rowIdx: rowIdx ? parseInt(rowIdx) : null,
        name: document.getElementById("memName").value.trim(),
        birth: document.getElementById("memBirth").value.trim(),
        group: document.getElementById("memGroup").value.trim(),
        famId: document.getElementById("memFamId").value.trim(),
        role: document.getElementById("memRole").value.trim(),
        gender: document.getElementById("memGender").value.trim(),
        phone: document.getElementById("memPhone").value.trim()
      };
      
      if (!payload.name) {
        alert("이름을 입력해주세요.");
        return;
      }
      
      document.getElementById("memSaveBtn").innerText = "저장 중...";
      document.getElementById("memSaveBtn").disabled = true;
      
      google.script.run
        .withSuccessHandler(res => {
          alert("저장되었습니다.");
          closeMemberModal();
          document.getElementById("memSaveBtn").innerText = "저장";
          document.getElementById("memSaveBtn").disabled = false;
          fetchData(); // Reload all data
        })
        .withFailureHandler(err => {
          alert("오류: " + err.message);
          document.getElementById("memSaveBtn").innerText = "저장";
          document.getElementById("memSaveBtn").disabled = false;
        })
        .submitMember(payload);
    }

    function deleteMember(rowIdx) {
      if(!confirm("정말 이 인원을 삭제하시겠습니까? 데이터가 영구적으로 지워집니다.")) return;
      google.script.run
        .withSuccessHandler(res => {
          alert("삭제되었습니다.");
          fetchData();
        })
        .withFailureHandler(err => alert("오류: " + err.message))
        .deleteMember(rowIdx);
    }
    // ====== /Members Tab ======
'''
text = text.replace('function renderReportTab() {', members_js + '\n    function renderReportTab() {')

text = text.replace('if (tabId === \'report\') renderReportTab();', 'if (tabId === \'members\') renderMembersTab();\n      if (tabId === \'report\') renderReportTab();')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
