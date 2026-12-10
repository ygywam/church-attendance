import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Swap menu order
sidebar_old = '''          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
          <div class="tab-item" onclick="switchTab('prayer', this)">🙏 기도제목</div>'''
sidebar_new = '''          <div class="tab-item" onclick="switchTab('prayer', this)">🙏 기도제목</div>
          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>'''
text = text.replace(sidebar_old, sidebar_new)

# 2. Modify prayer UI to add Group Select
prayer_ui_old = '''          <div style="display:flex; gap:10px; margin-bottom:10px;">
            <input type="date" id="prayerDate" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; width:150px;">
            <select id="prayerMember" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; flex:1;">
              <option value="">대상자 선택 (소속 그룹원)</option>
            </select>
          </div>'''
prayer_ui_new = '''          <div style="display:flex; gap:10px; margin-bottom:10px;">
            <input type="date" id="prayerDate" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; width:140px;">
            <select id="prayerGroup" onchange="updatePrayerMembers()" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; width:140px;">
              <option value="">그룹 선택</option>
            </select>
            <select id="prayerMember" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; flex:1;">
              <option value="">대상자 선택</option>
            </select>
          </div>'''
text = text.replace(prayer_ui_old, prayer_ui_new)

# 3. Replace renderPrayerTab and savePrayer
render_prayer_old = re.search(r'function renderPrayerTab\(\) \{.*?function savePrayer\(\) \{.*?\.submitPrayer\(payload\);\s*\}', text, flags=re.DOTALL).group(0)

render_prayer_new = '''function updatePrayerMembers() {
      if (!globalData || !globalData.members) return;
      const gSel = document.getElementById("prayerGroup").value;
      const mSel = document.getElementById("prayerMember");
      
      mSel.innerHTML = '<option value="">대상자 선택</option>';
      if (!gSel) return;
      
      const filtered = globalData.members.filter(m => m["소그룹"] === gSel);
      filtered.forEach(m => {
        const opt = document.createElement("option");
        opt.value = m["이름"];
        opt.innerText = m["이름"];
        mSel.appendChild(opt);
      });
      
      renderPrayerList();
    }

    function renderPrayerList() {
      if (!globalData || !globalData.prayer) return;
      const list = document.getElementById("prayerList");
      const gSel = document.getElementById("prayerGroup").value;
      
      let myGroups = currentUser.groups || [];
      
      let myPrayers = [];
      if (gSel) {
        myPrayers = globalData.prayer.filter(p => p["소그룹"] === gSel);
      } else {
        if (currentUser.role === 'admin') {
          myPrayers = globalData.prayer;
        } else {
          myPrayers = globalData.prayer.filter(p => myGroups.includes(p["소그룹"]));
        }
      }
      
      if (myPrayers.length === 0) {
        list.innerHTML = '<p style="text-align:center; color:#64748b; font-size:14px;">등록된 기도제목이 없습니다.</p>';
        return;
      }
      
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

    function renderPrayerTab() {
      if (!globalData || !globalData.prayer || !globalData.members || !currentUser) return;
      
      const gSel = document.getElementById("prayerGroup");
      const currentG = gSel.value;
      
      gSel.innerHTML = '<option value="">그룹 선택</option>';
      let myGroups = currentUser.groups || [];
      if (currentUser.role === 'admin') {
        // Admin gets all groups
        const allG = new Set(globalData.members.map(m => m["소그룹"]).filter(g => g));
        myGroups = Array.from(allG);
      }
      
      myGroups.forEach(g => {
        const opt = document.createElement("option");
        opt.value = g;
        opt.innerText = g;
        gSel.appendChild(opt);
      });
      
      if (currentG && myGroups.includes(currentG)) {
        gSel.value = currentG;
      } else if (myGroups.length > 0) {
        gSel.value = myGroups[0];
      }
      
      updatePrayerMembers();
    }

    function savePrayer() {
      const dateVal = document.getElementById("prayerDate").value;
      const groupVal = document.getElementById("prayerGroup").value;
      const memberName = document.getElementById("prayerMember").value;
      const content = document.getElementById("prayerContent").value.trim();
      
      if (!dateVal || !groupVal || !memberName || !content) {
        alert("날짜, 그룹, 대상자, 기도제목을 모두 입력해주세요.");
        return;
      }
      
      const btn = document.querySelector("#sec-prayer button");
      btn.disabled = true; btn.innerText = "저장 중...";
      
      const payload = {
        date: dateVal,
        name: memberName,
        group: groupVal,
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
    }'''

text = text.replace(render_prayer_old, render_prayer_new)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
