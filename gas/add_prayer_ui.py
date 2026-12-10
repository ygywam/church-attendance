import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Add Prayer tab to sidebar
sidebar_html = '''<div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>'''
new_sidebar_html = sidebar_html + '''\n          <div class="tab-item" onclick="switchTab('prayer', this)">🙏 기도제목</div>'''
text = text.replace(sidebar_html, new_sidebar_html)

# 2. Add sec-prayer section
prayer_section = '''
      <div id="sec-prayer" class="container section">
        <h2 style="color: var(--color-primary); margin-bottom: 20px;">🙏 소그룹 기도제목</h2>
        <div class="card">
          <h3 style="margin-bottom:15px; font-size:16px; color:#475569;">✏️ 기도제목 작성</h3>
          <div style="display:flex; gap:10px; margin-bottom:10px;">
            <input type="date" id="prayerDate" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; width:150px;">
            <select id="prayerMember" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; flex:1;">
              <option value="">대상자 선택 (소속 그룹원)</option>
            </select>
          </div>
          <textarea id="prayerContent" placeholder="기도제목을 입력하세요..." style="width:100%; height:100px; padding:10px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box; margin-bottom:10px; resize:vertical;"></textarea>
          <button onclick="savePrayer()" class="auth-btn" style="width:100%; padding:12px; background:var(--color-primary); color:white; border:none; border-radius:8px; font-weight:bold; font-size:15px; cursor:pointer;">저장하기</button>
        </div>
        
        <div class="card" style="margin-top:20px;">
          <h3 style="margin-bottom:15px; font-size:16px; color:#475569;">📖 우리 그룹 기도제목</h3>
          <div id="prayerList" style="display:flex; flex-direction:column; gap:10px;">
            <p style="text-align:center; color:#64748b; font-size:14px;">데이터를 불러오는 중입니다...</p>
          </div>
        </div>
      </div>
'''
text = text.replace('<!-- 메인 콘텐츠 영역 -->', '<!-- 메인 콘텐츠 영역 -->\n' + prayer_section)

# 3. Add globalData.prayer to fetchData in Code.gs later.
# For now, let's add UI logic for Prayer
prayer_js = '''
    function renderPrayerTab() {
      if (!globalData || !globalData.prayer || !globalData.members) return;
      
      // Update Member Select
      const select = document.getElementById("prayerMember");
      const currentVal = select.value;
      select.innerHTML = '<option value="">대상자 선택 (소속 그룹원)</option>';
      let myGroupMembers = [];
      if (currentUser.role === 'admin') {
        myGroupMembers = globalData.members;
      } else {
        const myGroups = currentUser.group.split(',').map(g => g.trim());
        myGroupMembers = globalData.members.filter(m => myGroups.includes(m["소그룹"]));
      }
      
      myGroupMembers.forEach(m => {
        const opt = document.createElement("option");
        opt.value = m["이름"];
        opt.innerText = `${m["이름"]} (${m["소그룹"]})`;
        select.appendChild(opt);
      });
      select.value = currentVal;
      
      // Update Prayer List
      const list = document.getElementById("prayerList");
      let myPrayers = [];
      if (currentUser.role === 'admin') {
        myPrayers = globalData.prayer;
      } else {
        const myGroups = currentUser.group.split(',').map(g => g.trim());
        myPrayers = globalData.prayer.filter(p => myGroups.includes(p["소그룹"]));
      }
      
      if (myPrayers.length === 0) {
        list.innerHTML = '<p style="text-align:center; color:#64748b; font-size:14px;">등록된 기도제목이 없습니다.</p>';
        return;
      }
      
      // Sort by date desc
      myPrayers.sort((a, b) => new Date(b["날짜"]) - new Date(a["날짜"]));
      
      list.innerHTML = "";
      myPrayers.forEach(p => {
        list.innerHTML += `
          <div style="padding:15px; border:1px solid #e2e8f0; border-radius:8px; background:#f8fafc;">
            <div style="display:flex; justify-content:space-between; margin-bottom:5px;">
              <span style="font-weight:bold; color:var(--color-primary);">${p["이름"]} <span style="font-size:12px; color:#64748b; font-weight:normal;">(${p["소그룹"]})</span></span>
              <span style="font-size:12px; color:#94a3b8;">${p["날짜"]} (작성: ${p["작성자"]})</span>
            </div>
            <div style="font-size:14px; color:#333; white-space:pre-wrap;">${p["내용"]}</div>
          </div>
        `;
      });
    }

    function savePrayer() {
      const dateVal = document.getElementById("prayerDate").value;
      const memberName = document.getElementById("prayerMember").value;
      const content = document.getElementById("prayerContent").value.trim();
      
      if (!dateVal || !memberName || !content) {
        alert("날짜, 대상자, 기도제목을 모두 입력해주세요.");
        return;
      }
      
      const memberInfo = globalData.members.find(m => m["이름"] === memberName);
      const group = memberInfo ? memberInfo["소그룹"] : "";
      
      const btn = document.querySelector("#sec-prayer button");
      btn.disabled = true; btn.innerText = "저장 중...";
      
      const payload = {
        date: dateVal,
        name: memberName,
        group: group,
        content: content,
        author: currentUser.name
      };
      
      google.script.run
        .withSuccessHandler(function(res) {
          alert("기도제목이 저장되었습니다.");
          document.getElementById("prayerContent").value = "";
          btn.disabled = false; btn.innerText = "저장하기";
          fetchData(); // Refresh data
        })
        .withFailureHandler(function(err) {
          alert("오류: " + err.message);
          btn.disabled = false; btn.innerText = "저장하기";
        })
        .submitPrayer(payload);
    }
'''

# Add prayer js
text = text.replace('function switchTab', prayer_js + '\n    function switchTab')

# Add renderPrayerTab to fetchData success handler
text = text.replace('renderBirthdays();', 'renderBirthdays();\n          renderPrayerTab();')

# Init prayerDate to today on showApp
text = text.replace('document.getElementById("attDate").value = `${y}-${m}-${d}`;', 'document.getElementById("attDate").value = `${y}-${m}-${d}`;\n      document.getElementById("prayerDate").value = `${y}-${m}-${d}`;')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
