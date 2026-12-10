import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    content = f.read()

# 1. Add Chart.js to head
if "chart.js" not in content:
    content = content.replace('</head>', '  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>\n</head>')

# 2. Add custom toast CSS and month-btn CSS
css_addition = '''
    .month-btn {
      padding: 6px 10px; margin-right: 5px; font-size: 14px;
      border: 1px solid var(--color-primary); background: #fff; color: var(--color-primary);
      border-radius: 20px; cursor: pointer; white-space: nowrap;
    }
    .month-btn:hover { background: var(--color-surface); }
    .month-list-scroll {
      display: flex; overflow-x: auto; padding-bottom: 10px; margin-bottom: 15px;
    }
    .month-list-scroll::-webkit-scrollbar { height: 6px; }
    .month-list-scroll::-webkit-scrollbar-thumb { background: #ccc; border-radius: 3px; }
    
    #detailToast {
      visibility: hidden; min-width: 250px; max-width: 90%; background-color: rgba(50,50,50,0.95); 
      color: #fff; text-align: left; border-radius: 12px; padding: 15px; 
      position: fixed; z-index: 9999; left: 50%; bottom: 80px; transform: translateX(-50%); 
      font-size: 14px; line-height: 1.5; box-shadow: 0 4px 12px rgba(0,0,0,0.3);
      opacity: 0; transition: opacity 0.3s, bottom 0.3s;
      max-height: 50vh; overflow-y: auto;
    }
    #detailToast.show { visibility: visible; opacity: 1; bottom: 100px; }
    #detailToast h4 { margin: 0 0 10px 0; color: var(--color-accent); font-family: var(--font-heading); }
    #detailToast ul { margin: 0; padding-left: 20px; }
    #detailToast li { margin-bottom: 5px; }
    #detailToast .close-toast { 
      position: absolute; top: 10px; right: 15px; color: #fff; 
      font-weight: bold; cursor: pointer; font-size: 18px;
    }
'''
if ".month-btn" not in content:
    content = content.replace('</style>', css_addition + '</style>')

# 3. Add detailToast HTML
if "id=\"detailToast\"" not in content:
    content = content.replace('<div id="toast"></div>', '<div id="toast"></div>\n  <div id="detailToast"><span class="close-toast" onclick="document.getElementById(\'detailToast\').classList.remove(\'show\')">&times;</span><div id="detailToastContent"></div></div>')

# 4. Update the sec-stats HTML
html_regex = r'<div id="sec-stats" class="container section">.*?<button id="searchStatsBtn".*?</button>'
new_sec_stats = '''<div id="sec-stats" class="container section">
    <h2>📊 통계 및 보고</h2>
    
    <div class="month-list-scroll">
      <button class="month-btn" onclick="setMonthFilter(1)">1월</button>
      <button class="month-btn" onclick="setMonthFilter(2)">2월</button>
      <button class="month-btn" onclick="setMonthFilter(3)">3월</button>
      <button class="month-btn" onclick="setMonthFilter(4)">4월</button>
      <button class="month-btn" onclick="setMonthFilter(5)">5월</button>
      <button class="month-btn" onclick="setMonthFilter(6)">6월</button>
      <button class="month-btn" onclick="setMonthFilter(7)">7월</button>
      <button class="month-btn" onclick="setMonthFilter(8)">8월</button>
      <button class="month-btn" onclick="setMonthFilter(9)">9월</button>
      <button class="month-btn" onclick="setMonthFilter(10)">10월</button>
      <button class="month-btn" onclick="setMonthFilter(11)">11월</button>
      <button class="month-btn" onclick="setMonthFilter(12)">12월</button>
    </div>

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
    
    <button id="searchStatsBtn" onclick="fetchStats()">조회하기</button>'''

content = re.sub(html_regex, new_sec_stats, content, flags=re.DOTALL)

# 5. Update JS logic for stats
js_regex = r'// 통계 관련 기능.*?container\.innerHTML = html;\s*}'
stats_js = '''// 통계 관련 기능
    let dailyChartInst = null;
    let personChartInst = null;
    let rawStatsData = [];

    function formatDateJS(d) {
      const y = d.getFullYear();
      const m = String(d.getMonth()+1).padStart(2, '0');
      const day = String(d.getDate()).padStart(2, '0');
      return `${y}-${m}-${day}`;
    }

    function initStatsTab() {
      const now = new Date();
      // 시작일은 해당 연도 1월 1일 고정
      document.getElementById("statStartDate").value = `${now.getFullYear()}-01-01`;
      document.getElementById("statEndDate").value = formatDateJS(now);
      
      if (globalData && globalData.groups) {
        const sel = document.getElementById("grpSelectStats");
        sel.innerHTML = "<option value='전체 보기'>전체 보기</option>";
        globalData.groups.forEach(g => {
          sel.innerHTML += `<option value='${g}'>${g}</option>`;
        });
      }
    }

    function setMonthFilter(month) {
      const y = new Date().getFullYear();
      const start = new Date(y, month - 1, 1);
      const end = new Date(y, month, 0);
      document.getElementById("statStartDate").value = formatDateJS(start);
      document.getElementById("statEndDate").value = formatDateJS(end);
      fetchStats();
    }

    function showDetailToast(title, list) {
      const t = document.getElementById("detailToast");
      const c = document.getElementById("detailToastContent");
      let html = `<h4>${title}</h4><ul>`;
      list.forEach(item => html += `<li>${item}</li>`);
      html += `</ul>`;
      c.innerHTML = html;
      t.classList.add("show");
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
          rawStatsData = res || [];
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
      
      // 차트 영역 준비
      container.innerHTML = `
        <h3 style="font-size:18px; color:var(--color-primary); margin-bottom:15px;">📅 일자별 출석 인원 (추이)</h3>
        <div style="position:relative; width:100%; height:40vh; margin-bottom: 40px;">
          <canvas id="dailyChart"></canvas>
        </div>
        <h3 style="font-size:18px; color:var(--color-primary); margin-bottom:15px;">👤 개인별 총 출석 횟수</h3>
        <div style="position:relative; width:100%; height:40vh; margin-bottom: 20px;">
          <canvas id="personChart"></canvas>
        </div>
      `;
      
      // 일자별 총합 집계
      let dailyTotal = {};
      let personTotal = {};
      
      data.forEach(row => {
        let dateStr = row["날짜문자열"];
        let name = row["이름"] || "";
        let group = row["소그룹"] || "";
        let meeting = row["모임명"] || "";
        let displayName = `${name}(${group})`;
        
        if(!dailyTotal[dateStr]) dailyTotal[dateStr] = 0;
        dailyTotal[dateStr]++;
        
        if(!personTotal[displayName]) personTotal[displayName] = 0;
        personTotal[displayName]++;
      });
      
      // --- Daily Chart (꺾은선 + 막대 복합형) ---
      let datesArr = Object.keys(dailyTotal).sort();
      let dailyCountsArr = datesArr.map(d => dailyTotal[d]);
      
      if(dailyChartInst) dailyChartInst.destroy();
      const ctxDaily = document.getElementById("dailyChart").getContext("2d");
      dailyChartInst = new Chart(ctxDaily, {
        type: 'line',
        data: {
          labels: datesArr,
          datasets: [
            {
              type: 'line',
              label: '출석 인원 추이',
              data: dailyCountsArr,
              borderColor: '#1D4ED8',
              backgroundColor: 'rgba(29, 78, 216, 0.1)',
              borderWidth: 2,
              tension: 0.3,
              fill: true,
              pointBackgroundColor: '#1D4ED8',
              pointRadius: 4,
              pointHoverRadius: 6
            },
            {
              type: 'bar',
              label: '출석 인원',
              data: dailyCountsArr,
              backgroundColor: 'rgba(56, 189, 248, 0.4)',
              borderRadius: 4
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              mode: 'index',
              intersect: false,
            }
          },
          scales: {
            y: { beginAtZero: true, ticks: { precision: 0 } }
          },
          onClick: (e, activeElements) => {
            if (activeElements.length > 0) {
              const idx = activeElements[0].index;
              const clickedDate = datesArr[idx];
              // 클릭한 날짜의 상세 내역 추출
              let dayLogs = rawStatsData.filter(r => r["날짜문자열"] === clickedDate);
              let list = dayLogs.map(r => `[${r["모임명"]}] ${r["이름"]}(${r["소그룹"]})`);
              showDetailToast(`📅 ${clickedDate} 상세 출석`, list);
            }
          }
        }
      });
      
      // --- Person Chart (막대 + 꺾은선) ---
      let namesArr = Object.keys(personTotal).sort();
      let personCountsArr = namesArr.map(n => personTotal[n]);
      
      if(personChartInst) personChartInst.destroy();
      const ctxPerson = document.getElementById("personChart").getContext("2d");
      personChartInst = new Chart(ctxPerson, {
        type: 'bar',
        data: {
          labels: namesArr.map(n => n.split('(')[0]), // 이름만 라벨로
          datasets: [
            {
              type: 'bar',
              label: '총 출석 횟수',
              data: personCountsArr,
              backgroundColor: 'rgba(29, 78, 216, 0.7)',
              borderRadius: 4
            },
            {
              type: 'line',
              label: '추이 선',
              data: personCountsArr,
              borderColor: '#38BDF8',
              borderWidth: 2,
              fill: false,
              tension: 0.3,
              pointBackgroundColor: '#38BDF8'
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              callbacks: {
                title: (context) => namesArr[context[0].dataIndex] // 전체 이름(소그룹) 표시
              }
            }
          },
          scales: {
            y: { beginAtZero: true, ticks: { precision: 0 } }
          },
          onClick: (e, activeElements) => {
            if (activeElements.length > 0) {
              const idx = activeElements[0].index;
              const clickedNameFull = namesArr[idx];
              let nameOnly = clickedNameFull.split('(')[0];
              // 클릭한 사람의 상세 내역 추출
              let personLogs = rawStatsData.filter(r => `${r["이름"]}(${r["소그룹"]})` === clickedNameFull);
              // 날짜순 정렬
              personLogs.sort((a,b) => a["날짜문자열"].localeCompare(b["날짜문자열"]));
              let list = personLogs.map(r => `${r["날짜문자열"]} - ${r["모임명"]}`);
              showDetailToast(`👤 ${nameOnly}님의 출석 내역`, list);
            }
          }
        }
      });
    }'''

content = re.sub(js_regex, stats_js, content, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(content)
