const document = {}; const window = {}; const google = {script:{run:{withSuccessHandler:()=>google.script.run, withFailureHandler:()=>google.script.run, getInitData:()=>{}, processLogin:()=>{}, processSignup:()=>{}, getStatsData:()=>{}}}};

    let globalData = null; // {members, groups, attendance, config}
    let currentTargetMeetings = [];
    
    // 생일자 달력용 변수
    let bdayYear = new Date().getFullYear();
    let bdayMonth = new Date().getMonth() + 1; // 1~12
    
    function showToast(msg) {
      const t = document.getElementById("toast");
      t.innerText = msg; t.className = "show";
      setTimeout(() => t.className = "", 3000);
    }

    function switchTab(tabId, el) {
      if (tabId === 'stats' && document.getElementById('statStartDate').value === '') {
        initStatsTab();
      }

      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      document.querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
      document.getElementById('sec-' + tabId).classList.add('active');
      el.classList.add('active');
      
      if (tabId === 'birthday' && globalData) {
        renderBirthdays();
      }
    }

    // 날짜에서 숫자만 추출하는 헬퍼 ("05월 15일" -> [5, 15], "980515" -> [1998, 5, 15] 등)
    function extractDateNumbers(str) {
      if(!str) return [];
      let nums = [];
      let currentNum = "";
      for (let i = 0; i < str.length; i++) {
        const char = str[i];
        if (char >= '0' && char <= '9') {
          currentNum += char;
        } else {
          if (currentNum) { nums.push(parseInt(currentNum, 10)); currentNum = ""; }
        }
      }
      if (currentNum) nums.push(parseInt(currentNum, 10));
      return nums;
    }

    function changeBdayMonth(delta) {
      bdayMonth += delta;
      if (bdayMonth < 1) { bdayMonth = 12; bdayYear--; }
      else if (bdayMonth > 12) { bdayMonth = 1; bdayYear++; }
      renderBirthdays();
    }

    function renderBirthdays() {
      if (!globalData || !globalData.members) return;
      document.getElementById("bdayMonthTitle").innerText = `${bdayYear}년 ${bdayMonth}월`;
      
      
      const calendarConverter = new KoreanLunarCalendar();
      let monthBdays = []; // { dateNum, name, group, isLunar, displayDate }
      
      // 시트 컬럼 중 음력/양력 구분 컬럼 찾기
      let lunarCol = "";
      if (globalData.members.length > 0) {
        const keys = Object.keys(globalData.members[0]);
        // 헤더에 "음" 이 포함된 열을 찾습니다. (예: "음/양", "음양", "음")
        lunarCol = keys.find(k => String(k).indexOf("음") !== -1);
      }

      globalData.members.forEach(m => {
        let rawBirth = m["생일"] || m["birth"] || "";
        if (!rawBirth) return;
        
        let bMonth = 0, bDay = 0;
        
        // GAS가 구글 시트의 날짜를 JS Date 객체로 가져온 경우
        if (rawBirth instanceof Date) {
          bMonth = rawBirth.getMonth() + 1;
          bDay = rawBirth.getDate();
        } else {
          let birthStr = String(rawBirth);
          let parts = extractDateNumbers(birthStr);
          if (parts.length >= 3) { bMonth = parts[1]; bDay = parts[2]; }
          else if (parts.length === 2) { bMonth = parts[0]; bDay = parts[1]; }
          else if (parts.length === 1 && String(parts[0]).length >= 4) {
            let s = String(parts[0]);
            if(s.length === 4) { bMonth = parseInt(s.substring(0,2)); bDay = parseInt(s.substring(2,4)); }
            else if(s.length === 6) { bMonth = parseInt(s.substring(2,4)); bDay = parseInt(s.substring(4,6)); }
            else if(s.length === 8) { bMonth = parseInt(s.substring(4,6)); bDay = parseInt(s.substring(6,8)); }
          }
        }
        if (bMonth === 0 || bDay === 0) return;
        
        let isLunar = false;
        if (lunarCol) {
          let val = String(m[lunarCol]).trim();
          if (val !== "") isLunar = true;
        }

        if (isLunar) {
          const checkYears = [bdayYear - 1, bdayYear, bdayYear + 1];
          for (let y of checkYears) {
            try {
              calendarConverter.setLunarDate(y, bMonth, bDay, false);
              let solarDate = calendarConverter.getSolarCalendar();
              if (solarDate.year === bdayYear && solarDate.month === bdayMonth) {
                monthBdays.push({
                  dateNum: solarDate.day,
                  name: m["이름"] || m["name"] || "이름없음",
                  group: m["담당소그룹"] || "",
                  isLunar: true
                });
                break;
              }
            } catch(e) {}
          }
        } else {
          if (bMonth === bdayMonth) {
            monthBdays.push({
              dateNum: bDay,
              name: m["이름"] || m["name"] || "이름없음",
              group: m["담당소그룹"] || "",
              isLunar: false
            });
          }
        }
      });
      
      // 달력 UI 그리기
      const container = document.getElementById("bdayContainer");
      
      const weeks = ["일", "월", "화", "수", "목", "금", "토"];
      let html = '<div style="display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; text-align: center; margin-top: 10px; font-family: inherit;">';
      
      // 요일 헤더
      weeks.forEach((w, i) => {
        let color = (i === 0) ? "red" : (i === 6) ? "blue" : "#333";
        html += `<div style="font-weight: bold; padding: 5px; color: ${color}; background: #EAF0FF; font-size: 14px;">${w}</div>`;
      });
      
      // 달력의 1일 시작 위치 파악
      const firstDay = new Date(bdayYear, bdayMonth - 1, 1).getDay();
      const lastDate = new Date(bdayYear, bdayMonth, 0).getDate();
      
      // 1일 이전의 빈 칸
      for (let i = 0; i < firstDay; i++) {
        html += `<div style="background: transparent;"></div>`;
      }
      
      // 날짜 그리기
      const today = new Date();
      for (let day = 1; day <= lastDate; day++) {
        let isToday = (day === today.getDate() && bdayMonth === today.getMonth()+1 && bdayYear === today.getFullYear());
        let bgStyle = isToday ? "background-color: #fff3cd; border: 2px solid #ffeeba;" : "background-color: #fff; border: 1px solid #EAF0FF;";
        
        let dayHtml = `<div style="padding: 3px; min-height: 60px; text-align: left; border-radius: 4px; ${bgStyle}">
                        <div style="font-weight: bold; font-size: 14px; margin-bottom: 2px; color: #333;">${day}</div>`;
                        
        // 해당 날짜 생일자 찾아서 추가
        const daysBdays = monthBdays.filter(b => b.dateNum === day);
        daysBdays.forEach(b => {
          let badge = b.isLunar ? `<span style="background-color: var(--color-accent); color: white; padding: 1px 3px; border-radius: 3px; font-size: 9px; margin-left: 2px;">음</span>` : "";
          let shortGroup = b.group ? b.group : "";
          dayHtml += `<div style="font-size: 10px; margin-bottom: 1px; line-height: 1.1; word-break: break-all; color: #172554;">
                        ${b.name + (b.isLunar ? " [음]" : "")}<span style="color:#666;">(${shortGroup})</span>${badge}
                      </div>`;
        });
        
        dayHtml += `</div>`;
        html += dayHtml;
      }
      
      // 남은 빈 칸 채우기
      const totalCells = firstDay + lastDate;
      const remainingCells = (7 - (totalCells % 7)) % 7;
      for (let i = 0; i < remainingCells; i++) {
        html += `<div style="background: transparent;"></div>`;
      }
      
      html += '</div>';
      container.innerHTML = html;
    }

    // 출석 로직들 (이전 코드와 동일)
    let currentUser = null;

    window.onload = function() { checkLogin(); };

function switchAuth(type) {
      if (type === 'login') {
        document.getElementById('formLogin').style.display = 'block';
        document.getElementById('formSignup').style.display = 'none';
        document.getElementById('tabLogin').style.color = 'var(--color-primary)';
        document.getElementById('tabLogin').style.borderBottom = '2px solid var(--color-primary)';
        document.getElementById('tabSignup').style.color = '#94a3b8';
        document.getElementById('tabSignup').style.borderBottom = 'none';
        document.getElementById('loginError').innerText = "";
      } else {
        document.getElementById('formLogin').style.display = 'none';
        document.getElementById('formSignup').style.display = 'block';
        document.getElementById('tabLogin').style.color = '#94a3b8';
        document.getElementById('tabLogin').style.borderBottom = 'none';
        document.getElementById('tabSignup').style.color = 'var(--color-primary)';
        document.getElementById('tabSignup').style.borderBottom = '2px solid var(--color-primary)';
        document.getElementById('signupError').innerText = "";
      }
    }

    function doSignup() {
      const name = document.getElementById('regName').value.trim();
      const id = document.getElementById('regId').value.trim();
      const pw = document.getElementById('regPw').value.trim();
      const pwChk = document.getElementById('regPwChk').value.trim();
      
      const err = document.getElementById('signupError');
      err.innerText = "";
      
      if(!name || !id || !pw) { err.innerText = "모든 항목을 입력해 주세요."; return; }
      if(pw !== pwChk) { err.innerText = "비밀번호가 일치하지 않습니다."; return; }
      
      const btn = document.getElementById('signupBtn');
      btn.disabled = true; btn.innerText = "처리 중...";

      google.script.run.withSuccessHandler(res => {
        btn.disabled = false; btn.innerText = "가입하기";
        if(res.success) {
          alert(res.message);
          switchAuth('login');
          document.getElementById('loginId').value = id;
          document.getElementById('loginPw').value = "";
        } else {
          err.innerText = res.message;
        }
      }).withFailureHandler(err => {
        btn.disabled = false; btn.innerText = "가입하기";
        document.getElementById('signupError').innerText = "오류: " + err.message;
      }).processSignup(name, id, pw);
    }

    function checkLogin() {
      let saved = localStorage.getItem('church_user');
      if (saved) {
        currentUser = JSON.parse(saved);
        showApp();
      } else {
        document.getElementById('login-wrapper').style.display = 'block';
        document.getElementById('app-container').style.display = 'none';
        
        
        
        
        
      }
    }

    function doLogin() {
      const id = document.getElementById('loginId').value;
      const pw = document.getElementById('loginPw').value;
      if(!id || !pw) return;
      const btn = document.getElementById('loginBtn');
      btn.disabled = true; btn.innerText = "로그인 중...";
      document.getElementById('loginError').innerText = "";
      
      google.script.run.withSuccessHandler(res => {
        btn.disabled = false; btn.innerText = "로그인";
        if(res.success) {
          localStorage.setItem('church_user', JSON.stringify(res.user));
          currentUser = res.user;
          showApp();
        } else {
          document.getElementById('loginError').innerText = res.message;
        }
      }).withFailureHandler(err => {
        btn.disabled = false; btn.innerText = "로그인";
        document.getElementById('loginError').innerText = "오류: " + err.message;
      }).processLogin(id, pw);
    }

    function doLogout() {
      if(!confirm("로그아웃 하시겠습니까?")) return;
      localStorage.removeItem('church_user');
      currentUser = null;
      document.getElementById('app-container').style.display = 'none';
      document.getElementById('login-wrapper').style.display = 'block';
      document.getElementById('loginId').value = "";
      document.getElementById('loginPw').value = "";
      
      
      
      
      
    }

    function showApp() {
      document.getElementById('login-wrapper').style.display = 'none';
      document.getElementById('app-container').style.display = 'block';
      
      if (currentUser) {
        const welcomeText = (currentUser.name || '알수없음') + "님 환영합니다";
        const pcDisplay = document.getElementById('currentUserDisplayPC');
        const mobDisplay = document.getElementById('currentUserDisplayMobile');
        if(pcDisplay) pcDisplay.innerText = welcomeText;
        if(mobDisplay) mobDisplay.innerText = welcomeText;
      }
      const now = new Date();
      const y = now.getFullYear();
      const m = String(now.getMonth()+1).padStart(2, '0');
      const d = String(now.getDate()).padStart(2, '0');
      document.getElementById("attDate").value = `${y}-${m}-${d}`;
      fetchData();
    }

    function getKoreanDayInfo(dateObj) {
      const days = ["일", "월", "화", "수", "목", "금", "토"];
      return { idx: dateObj.getDay(), name: days[dateObj.getDay()] };
    }

    function fetchData() {
      const dateVal = document.getElementById("attDate").value;
      if(!dateVal) return;
      document.getElementById("tableContainer").innerHTML = "<p style='text-align: center;'>데이터를 불러오는 중입니다... 🔄</p>";
      document.getElementById("saveBtn").disabled = true;
      google.script.run
        .withSuccessHandler(function(res) {
          globalData = res;
          updateGroupSelect();
          renderTable();
          document.getElementById("saveBtn").disabled = false;
        })
        .withFailureHandler(function(err) {
          document.getElementById("tableContainer").innerHTML = "<p style='color:red;'>오류: " + err.message + "</p>";
        })
        .getInitData(dateVal);
    }
    
    function updateGroupSelect() {
      try {
        if (!globalData || !globalData.groups) return;
        
        const selects = [
          document.getElementById('grpSelect'),
          document.getElementById('grpSelectStats')
        ];
        
        let allowedGroups = [];
        let userGrps = (currentUser && currentUser.groups) ? currentUser.groups : [];
        if (typeof userGrps === 'string') userGrps = userGrps.split(',').map(s=>s.trim());
        
        if (!currentUser || currentUser.role === 'admin' || currentUser.role === 'viewer') {
          allowedGroups = ['전체 보기'].concat(globalData.groups || []);
        } else if (userGrps && userGrps.length > 0) {
          allowedGroups = (globalData.groups || []).filter(g => userGrps.includes(g));
        } else {
          allowedGroups = ['전체 보기']; // Fallback
        }
        
        selects.forEach(sel => {
          if (!sel) return;
          const currentVal = sel.value;
          sel.innerHTML = '';
          allowedGroups.forEach(g => {
            sel.innerHTML += `<option value="${g}">${g}</option>`;
          });
          if (allowedGroups.includes(currentVal)) {
            sel.value = currentVal;
          } else if (allowedGroups.length > 0) {
            sel.value = allowedGroups[0];
          }
        });
      } catch(e) {
        console.error("updateGroupSelect error:", e);
      }
    }

    // 통계 관련 기능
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
        sel.innerHTML = "";
        let allowedGroups = [];
        if (currentUser && (currentUser.role === 'admin' || currentUser.role === 'viewer')) {
          sel.innerHTML = "<option value='전체 보기'>전체 보기</option>";
          allowedGroups = globalData.groups || [];
        } else if (currentUser && currentUser.groups) {
          allowedGroups = (globalData.groups || []).filter(g => currentUser.groups.includes(g));
        }
        allowedGroups.forEach(g => {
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
        let group = row["담당소그룹"] || "";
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
              let list = dayLogs.map(r => `[${r["모임명"]}] ${r["이름"]}(${r["담당소그룹"]})`);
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
              let personLogs = rawStatsData.filter(r => `${r["이름"]}(${r["담당소그룹"]})` === clickedNameFull);
              // 날짜순 정렬
              personLogs.sort((a,b) => a["날짜문자열"].localeCompare(b["날짜문자열"]));
              let list = personLogs.map(r => `${r["날짜문자열"]} - ${r["모임명"]}`);
              showDetailToast(`👤 ${nameOnly}님의 출석 내역`, list);
            }
          }
        }
      });
    }

