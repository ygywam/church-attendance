import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    content = f.read()

# Fix HTML
html_regex = r'<!-- 통계 화면.*?<div id="sec-stats".*?</div>'

new_stats_html = '''  <!-- 통계 화면 -->
  <div id="sec-stats" class="container section">
    <h2>📊 통계 및 보고</h2>
    
    <div class="flex-row">
      <div class="flex-col">
        <label>시작일</label>
        <input type="date" id="statStartDate">
      </div>
      <div class="flex-col">
        <label>종료일</label>
        <input type="date" id="statEndDate">
      </div>
    </div>
    <div class="flex-row">
      <div class="flex-col">
        <label>소속(그룹) 보기</label>
        <select id="grpSelectStats"></select>
      </div>
    </div>
    
    <button id="searchStatsBtn" onclick="fetchStats()">조회하기</button>
    
    <div id="statsContainer" style="margin-top: 25px;">
      <!-- 통계 결과가 표시됩니다 -->
    </div>
  </div>'''

content = re.sub(html_regex, new_stats_html, content, flags=re.DOTALL)

# Fix corrupted Korean in JS
content = re.sub(r'let dayStr = \[\".*?\].*?;', 'let dayStr = ["일","월","화","수","목","금","토"][dObj.getDay()];', content)

# I can just re-inject the JS clean
# Let's clean the entire JS block for stats just to be perfectly sure.
js_regex = r'// 통계 관련 기능.*?container\.innerHTML = html;\s*}'
stats_js = '''// 통계 관련 기능
    function initStatsTab() {
      const now = new Date();
      const firstDay = new Date(now.getFullYear(), now.getMonth(), 1);
      
      const sY = firstDay.getFullYear();
      const sM = String(firstDay.getMonth()+1).padStart(2, '0');
      const sD = String(firstDay.getDate()).padStart(2, '0');
      document.getElementById("statStartDate").value = `${sY}-${sM}-${sD}`;
      
      const eY = now.getFullYear();
      const eM = String(now.getMonth()+1).padStart(2, '0');
      const eD = String(now.getDate()).padStart(2, '0');
      document.getElementById("statEndDate").value = `${eY}-${eM}-${eD}`;
      
      if (globalData && globalData.groups) {
        const sel = document.getElementById("grpSelectStats");
        sel.innerHTML = "<option value='전체 보기'>전체 보기</option>";
        globalData.groups.forEach(g => {
          sel.innerHTML += `<option value='${g}'>${g}</option>`;
        });
      }
    }

    function fetchStats() {
      const start = document.getElementById("statStartDate").value;
      const end = document.getElementById("statEndDate").value;
      const grp = document.getElementById("grpSelectStats").value;
      
      if(!start || !end) { alert("날짜를 선택해주세요."); return; }
      
      const container = document.getElementById("statsContainer");
      container.innerHTML = "<p style='text-align:center;'>통계 데이터를 불러오는 중입니다... 🔄</p>";
      const btn = document.getElementById("searchStatsBtn");
      btn.disabled = true;
      btn.innerText = "조회 중...";

      google.script.run
        .withSuccessHandler(function(res) {
          btn.disabled = false;
          btn.innerText = "조회하기";
          renderStats(res, grp);
        })
        .withFailureHandler(function(err) {
          btn.disabled = false;
          btn.innerText = "조회하기";
          container.innerHTML = "<p style='color:red;'>오류: " + err.message + "</p>";
        })
        .getStatsData(start, end, grp);
    }

    function renderStats(data, grp) {
      const container = document.getElementById("statsContainer");
      if (!data || data.length === 0) {
        container.innerHTML = "<p style='text-align:center; color:#666;'>해당 기간의 출석 기록이 없습니다.</p>";
        return;
      }
      
      let dailySummary = {};
      let allMeetings = new Set();
      let personSummary = {};
      
      data.forEach(row => {
        let dateStr = row["날짜문자열"];
        let meeting = row["모임명"] || "";
        let name = row["이름"] || "";
        let group = row["소그룹"] || "";
        let displayName = `${name}(${group})`;
        
        allMeetings.add(meeting);
        
        if (!dailySummary[dateStr]) dailySummary[dateStr] = {};
        if (!dailySummary[dateStr][meeting]) dailySummary[dateStr][meeting] = 0;
        dailySummary[dateStr][meeting]++;
        
        if (!personSummary[displayName]) personSummary[displayName] = {};
        if (!personSummary[displayName][meeting]) personSummary[displayName][meeting] = 0;
        personSummary[displayName][meeting]++;
      });
      
      let meetingsArr = Array.from(allMeetings).sort();
      
      let html = `<h3 style="font-size:18px; margin-bottom:10px; color:var(--color-primary); text-align:left;">📅 일자별 출석 인원</h3>`;
      html += `<div style="overflow-x:auto;"><table><thead><tr><th>날짜</th>`;
      meetingsArr.forEach(m => html += `<th>${m}</th>`);
      html += `</tr></thead><tbody>`;
      
      let sortedDates = Object.keys(dailySummary).sort().reverse();
      sortedDates.forEach(d => {
        let dObj = new Date(d);
        let dayStr = ["일","월","화","수","목","금","토"][dObj.getDay()];
        html += `<tr><td><strong>${d}</strong><br><span style="font-size:12px;color:#666;">(${dayStr})</span></td>`;
        meetingsArr.forEach(m => {
          let count = dailySummary[d][m] || 0;
          html += `<td>${count > 0 ? count + '명' : '-'}</td>`;
        });
        html += `</tr>`;
      });
      html += `</tbody></table></div>`;
      
      html += `<h3 style="font-size:18px; margin-top:30px; margin-bottom:10px; color:var(--color-primary); text-align:left;">👤 ${grp} 개인별 출석 횟수</h3>`;
      html += `<div style="overflow-x:auto;"><table><thead><tr><th style="min-width: 80px;">이름</th>`;
      meetingsArr.forEach(m => html += `<th>${m}</th>`);
      html += `</tr></thead><tbody>`;
      
      let sortedNames = Object.keys(personSummary).sort();
      sortedNames.forEach(n => {
        let namePart = n.split('(')[0];
        let groupPart = n.split('(')[1];
        html += `<tr><td style="text-align:left;"><strong>${namePart}</strong><br><span style="font-size:12px;color:#666;">(${groupPart}</span></td>`;
        meetingsArr.forEach(m => {
          let count = personSummary[n][m] || 0;
          html += `<td>${count > 0 ? count : ''}</td>`;
        });
        html += `</tr>`;
      });
      html += `</tbody></table></div>`;
      
      container.innerHTML = html;
    }'''

content = re.sub(js_regex, stats_js, content, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(content)
