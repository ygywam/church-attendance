import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Update Attendance Check UI
att_ui_old = '''    <div class="flex-row">
      <div class="flex-col">
        <label>날짜</label>
        <input type="date" id="attDate" onchange="fetchData()">
      </div>
      <div class="flex-col">
        <label>소속(그룹) 보기</label>
        <select id="grpSelect" onchange="renderTable()"></select>
      </div>
    </div>
    
    <div id="targetMeetingsInfo" style="text-align:center; color:#666; margin-bottom:10px; font-size:14px;"></div>
    
    <div id="tableContainer">
      <p style="text-align: center;">데이터를 불러오는 중입니다... ⏳</p>
    </div>
    <button id="saveBtn" onclick="submitAttendance()" disabled="">출석 저장하기</button>'''

att_ui_new = '''    <div class="flex-row" style="margin-bottom:10px;">
      <div class="flex-col">
        <label>날짜</label>
        <input type="date" id="attDate" onchange="fetchData()">
      </div>
      <div class="flex-col">
        <label>소속(그룹) 보기</label>
        <select id="grpSelect" onchange="renderTable()"></select>
      </div>
      <div class="flex-col">
        <label>정렬 옵션</label>
        <select id="attSort" onchange="renderTable()" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px;">
          <option value="출석 유무순">출석 유무순 (미출석자 상단)</option>
          <option value="이름순">이름순</option>
          <option value="가족ID순">가족ID 가족끼리(기본)</option>
        </select>
      </div>
    </div>
    
    <div id="targetMeetingsInfo" style="text-align:center; color:#666; margin-bottom:10px; font-size:14px;"></div>
    
    <div style="background:#f1f5f9; padding:15px; border-radius:8px; margin-bottom:15px; text-align:center;">
      <label style="font-weight:bold; color:var(--color-primary); cursor:pointer;">
        <input type="checkbox" id="attLock" onchange="toggleSaveBtn()" style="transform:scale(1.3); margin-right:8px;"> 
        안전 잠금 장치 해제 (체크해야 저장 가능)
      </label>
    </div>
    
    <div id="tableContainer">
      <p style="text-align: center;">데이터를 불러오는 중입니다... ⏳</p>
    </div>
    <button id="saveBtn" onclick="submitAttendance()" disabled="" style="opacity:0.5; margin-top:15px;">🔒 출석 저장하기</button>'''

text = text.replace(att_ui_old, att_ui_new)

# 2. Update renderTable() to include sorting
render_table_old = '''      if (targetMeetings.length === 0) {
        container.innerHTML = "<p style='text-align:center; margin-top:20px; color:#64748b;'>해당 날짜에는 설정된 예배 모임이 없습니다.</p>";
        document.getElementById("targetMeetingsInfo").innerHTML = "";
        return;
      }
      
      document.getElementById("targetMeetingsInfo").innerHTML = "체크 모임: " + targetMeetings.join(", ");
      
      let html = '<div style="overflow-x: auto;"><table style="width:100%; border-collapse: collapse; min-width: 400px;">';'''

render_table_new = '''      if (targetMeetings.length === 0) {
        container.innerHTML = "<p style='text-align:center; margin-top:20px; color:#64748b;'>해당 날짜에는 설정된 예배 모임이 없습니다.</p>";
        document.getElementById("targetMeetingsInfo").innerHTML = "";
        return;
      }
      
      document.getElementById("targetMeetingsInfo").innerHTML = "체크 모임: " + targetMeetings.join(", ");
      
      // Calculate attendance for sorting
      filtered.forEach(m => {
        const name = m["이름"] || m["name"];
        m._attCount = 0;
        targetMeetings.forEach(mtg => {
          if (globalData.attendance.find(a => a["이름"] === name && a["모임명"] === mtg)) {
            m._attCount++;
          }
        });
      });
      
      const sortOpt = document.getElementById("attSort").value;
      if (sortOpt === "이름순") {
        filtered.sort((a,b) => (a["이름"]||"").localeCompare(b["이름"]||""));
      } else if (sortOpt === "출석 유무순") {
        filtered.sort((a,b) => a._attCount - b._attCount || (a["이름"]||"").localeCompare(b["이름"]||""));
      } else if (sortOpt === "가족ID순") {
        filtered.sort((a,b) => {
          let fa = parseInt(a["가족ID"])||99999;
          let fb = parseInt(b["가족ID"])||99999;
          return fa - fb || (a["이름"]||"").localeCompare(b["이름"]||"");
        });
      }
      
      let html = '<div style="overflow-x: auto;"><table style="width:100%; border-collapse: collapse; min-width: 400px;">';'''

text = text.replace(render_table_old, render_table_new)

# Add toggleSaveBtn script
toggle_save_script = '''
    function toggleSaveBtn() {
      const lock = document.getElementById("attLock").checked;
      const btn = document.getElementById("saveBtn");
      if (lock) {
        btn.disabled = false;
        btn.style.opacity = "1";
        btn.innerText = "💾 출석 저장하기";
      } else {
        btn.disabled = true;
        btn.style.opacity = "0.5";
        btn.innerText = "🔒 출석 저장하기";
      }
    }
'''
text = text.replace('function renderTable() {', toggle_save_script + '\n    function renderTable() {')


# 3. Update Manual and Add Dev Log
manual_old = '''      <div id="sec-manual" class="container section">
        <h2 style="color: var(--color-primary); margin-bottom: 20px;">📖 회정교회 출석체크 시스템 사용설명서</h2>
        
        <div class="card" style="margin-bottom:15px;">
          <h3 style="margin:0 0 10px 0; font-size:16px; color:#475569;">📌 1. 출석체크 하는 법</h3>
          <ul style="margin:0; padding-left:20px; font-size:14px; color:#333; line-height:1.6;">
            <li><strong>[📝 출석체크]</strong> 메뉴를 선택합니다.</li>
            <li>상단 <strong>'정렬'</strong> 옵션에서 <strong>'출석유무순'</strong>을 선택하면 미출석자가 위로 올라와 확인하기 편합니다.</li>
            <li>출석을 완료하려면 반드시 상단의 <strong>[안전 잠금 장치 해제]</strong> 체크박스를 선택해야 <strong>[저장]</strong> 버튼이 활성화됩니다.</li>
          </ul>
        </div>
        
        <div class="card" style="margin-bottom:15px;">
          <h3 style="margin:0 0 10px 0; font-size:16px; color:#475569;">📊 2. 통계 및 보고</h3>
          <ul style="margin:0; padding-left:20px; font-size:14px; color:#333; line-height:1.6;">
            <li><strong>[📊 통계 대시보드]</strong>에서 원하는 기간의 출석 현황을 한눈에 확인할 수 있습니다.</li>
            <li><strong>[📋 사역 보고]</strong>에서 이번 주 모임 내용이나 특이사항을 기록하여 목회자에게 제출합니다.</li>
          </ul>
        </div>

        <div class="card">
          <h3 style="margin:0 0 10px 0; font-size:16px; color:#475569;">🙏 3. 기도 제목 관리</h3>
          <ul style="margin:0; padding-left:20px; font-size:14px; color:#333; line-height:1.6;">
            <li><strong>[🙏 기도 제목]</strong>에서 각 멤버별 기도 제목을 기록하고 조회할 수 있습니다.</li>
            <li>소그룹장의 경우 본인이 담당하는 그룹원의 기도 제목만 관리합니다.</li>
          </ul>
        </div>
      </div>'''

manual_new = '''      <div id="sec-manual" class="container section">
        <h2 style="color: var(--color-primary); margin-bottom: 30px; text-align:center; font-size:24px;">📖 시스템 사용설명서</h2>
        
        <div class="fade-card card" style="margin-bottom:20px; padding:30px; border-left:6px solid #3b82f6;">
          <h3 style="margin:0 0 15px 0; font-size:20px; color:#1e293b;">📝 1. 출석체크 하는 법</h3>
          <p style="font-size:15px; color:#475569; line-height:1.8; margin-bottom:10px;">
            매주 주일과 정해진 모임 날짜에 <b>[📝 출석체크]</b> 탭에서 그룹원들의 출석을 체크해 주세요.
          </p>
          <ul style="margin:0; padding-left:20px; font-size:15px; color:#333; line-height:1.8;">
            <li>상단 <strong>'정렬 옵션'</strong>에서 <strong>'출석 유무순'</strong>을 선택하면 미출석자가 맨 위로 올라와 매우 편리합니다!</li>
            <li>데이터 보존을 위해 <b>[안전 잠금 장치 해제]</b>를 체크해야만 <b>[저장]</b> 버튼이 활성화됩니다.</li>
          </ul>
        </div>
        
        <div class="fade-card card" style="margin-bottom:20px; padding:30px; border-left:6px solid #10b981;">
          <h3 style="margin:0 0 15px 0; font-size:20px; color:#1e293b;">📊 2. 통계 확인 & 사역 보고</h3>
          <p style="font-size:15px; color:#475569; line-height:1.8; margin-bottom:10px;">
            출석 통계를 한눈에 보고, 매주 사역을 목회자에게 보고합니다.
          </p>
          <ul style="margin:0; padding-left:20px; font-size:15px; color:#333; line-height:1.8;">
            <li><b>[📊 통계 대시보드]</b> 탭에서 원하는 기간과 소그룹을 선택하여 총 출석 횟수와 일자별 통계를 그래프로 볼 수 있습니다.</li>
            <li><b>[📋 사역 보고]</b> 탭에서 새 보고서를 작성하여 제출하면, 관리자(목회자)가 피드백을 남길 수 있습니다.</li>
          </ul>
        </div>

        <div class="fade-card card" style="margin-bottom:20px; padding:30px; border-left:6px solid #8b5cf6;">
          <h3 style="margin:0 0 15px 0; font-size:20px; color:#1e293b;">🙏 3. 기도 제목 & 명단 관리</h3>
          <p style="font-size:15px; color:#475569; line-height:1.8; margin-bottom:10px;">
            그룹원들의 기도 제목과 기본 인적사항을 관리합니다.
          </p>
          <ul style="margin:0; padding-left:20px; font-size:15px; color:#333; line-height:1.8;">
            <li><b>[🙏 기도 제목]</b> 탭에서 특정 멤버를 선택하고 기도 제목을 누적 기록할 수 있습니다. (최신순 정렬)</li>
            <li><b>[👥 명단 관리]</b> 탭에서 새로 들어온 그룹원을 <b>추가</b>하거나 기존 그룹원의 정보를 <b>수정</b>할 수 있습니다. 가족의 경우 <b>가족ID</b>를 동일하게 부여해 주세요.</li>
          </ul>
        </div>
      </div>
      
      <div id="sec-devlog" class="container section">
        <h2 style="color: var(--color-primary); margin-bottom: 30px; text-align:center; font-size:24px;">⚙️ 개발 로그 (업데이트 내역)</h2>
        
        <div class="fade-card card" style="margin-bottom:20px; padding:30px; background:linear-gradient(to right, #f8fafc, #eff6ff);">
          <h3 style="margin:0 0 10px 0; font-size:18px; color:#2563eb;">v4.0 (2026.10.06) - Google Apps Script 완벽 이전! 🎉</h3>
          <p style="font-size:15px; color:#333; line-height:1.8; margin:0;">
            - 기존 Streamlit 기반 파이썬 앱에서 가볍고 빠른 <b>웹(HTML/JS) 기반</b>으로 전면 재작성<br>
            - 구글 스프레드시트와 직접 연동되어 별도의 DB 서버 없이 안전하게 동작<br>
            - 반응형 웹 디자인 적용으로 모바일 접근성 극대화<br>
            - 무한 로딩 버그 픽스 및 로그인 UI 상하좌우 정중앙 배치 완료<br>
            - 카드 뉴스 형태의 인터랙티브 UI 및 희미한 교회 배경 이미지(워터마크) 적용
          </p>
        </div>
        
        <div class="fade-card card" style="margin-bottom:20px; padding:30px;">
          <h3 style="margin:0 0 10px 0; font-size:18px; color:#475569;">v3.7 - 버그 수정 및 안정화</h3>
          <p style="font-size:15px; color:#333; line-height:1.8; margin:0;">
            - 사역 보고 작성 중 새로고침 시 데이터 증발 버그 픽스<br>
            - 안전 잠금 장치 체크박스 기능 안정화
          </p>
        </div>
        
        <div class="fade-card card" style="margin-bottom:20px; padding:30px;">
          <h3 style="margin:0 0 10px 0; font-size:18px; color:#475569;">v3.0 - 대규모 기능 추가</h3>
          <p style="font-size:15px; color:#333; line-height:1.8; margin:0;">
            - 사역 보고 기능 및 목회자 피드백 기능 추가<br>
            - 기도 제목 누적 관리 시스템 도입<br>
            - 통계 대시보드 그래프 연동
          </p>
        </div>
      </div>
'''
text = text.replace(manual_old, manual_new)

# Add Devlog Tab to Menu
menu_old = '''          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
          <div class="tab-item" onclick="switchTab('manual', this)">📖 사용설명서</div>
        </div>'''
menu_new = '''          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
          <div class="tab-item" onclick="switchTab('manual', this)">📖 사용설명서</div>
          <div class="tab-item" onclick="switchTab('devlog', this)">⚙️ 개발 로그</div>
        </div>'''
text = text.replace(menu_old, menu_new)


# CSS for Fade animation
css_fade = '''
    .fade-card {
      opacity: 0;
      transform: translateY(30px);
      transition: opacity 0.6s ease-out, transform 0.6s ease-out;
    }
    .fade-card.visible {
      opacity: 1;
      transform: translateY(0);
    }
'''
text = text.replace('</style>', css_fade + '\n  </style>')

# JS for Intersection Observer
js_observer = '''
    const observer = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if(e.isIntersecting) {
          e.target.classList.add('visible');
        }
      });
    }, { threshold: 0.1 });
    
    function triggerFadeAnimations() {
      document.querySelectorAll('.fade-card').forEach(c => {
        c.classList.remove('visible'); // Reset for re-trigger
        setTimeout(() => observer.observe(c), 50);
      });
    }
'''
text = text.replace('let globalData = null;', js_observer + '\n    let globalData = null;')

switch_tab_old = '''      document.getElementById('sec-' + tabId).style.display = 'block';'''
switch_tab_new = '''      document.getElementById('sec-' + tabId).style.display = 'block';
      if(tabId === 'manual' || tabId === 'devlog') {
        triggerFadeAnimations();
      }'''
text = text.replace(switch_tab_old, switch_tab_new)

# Disable saveBtn check on save completion
submit_success = '''alert("출석 저장이 완료되었습니다!");'''
submit_success_new = '''alert("출석 저장이 완료되었습니다!");
          document.getElementById("attLock").checked = false;
          toggleSaveBtn();'''
text = text.replace(submit_success, submit_success_new)


with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
