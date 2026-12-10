
    
    


    function initFadeAnimations() {
      document.querySelectorAll('.fade-card').forEach((c, index) => {
        c.classList.remove('visible');
        c.style.animation = 'none'; // reset any stuck animation state
        // force reflow
        void c.offsetWidth;
        
        // Add a small stagger delay based on index
        setTimeout(() => {
          c.style.animation = ''; // remove inline animation none
          c.classList.add('visible');
        }, 50 + (index * 150));
      });
    }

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

    
    function updatePrayerMembers() {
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
    }

    
    // ====== Report Tab ======
    
    // ====== Members Tab ======
    function renderMembersTab() {
      if (!globalData || !globalData.members || !currentUser) return;
      
      let target = [];
      let myGroups = currentUser.groups || [];
      if (typeof myGroups === 'string') myGroups = myGroups.split(',').map(s=>s.trim());
      
      let baseTarget = [];
      if (currentUser.role === 'admin' || currentUser.role === 'viewer') {
        baseTarget = globalData.members;
      } else {
        baseTarget = globalData.members.filter(m => myGroups.includes(m["소그룹"]));
      }
      
      const selGrp = document.getElementById("grpSelectMembers").value;
      if (selGrp && selGrp !== "전체 보기") {
        target = baseTarget.filter(m => m["소그룹"] === selGrp);
      } else {
        target = baseTarget;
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
                <button onclick="editReport(${r.rowIdx}, '${r.date}', \`${r.content.replace(/`/g, '\`')}\`)" style="padding:4px 8px; background:#64748b; color:white; border:none; border-radius:4px; font-size:12px; cursor:pointer;">수정</button>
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

    function switchTab(tabId, el) {
      if (tabId === 'stats' && document.getElementById('statStartDate').value === '') {
        initStatsTab();
      }

      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      document.querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
      document.getElementById('sec-' + tabId).classList.add('active');
      
      if (tabId === 'manual' || tabId === 'devlog') {
        initFadeAnimations();
      }
      el.classList.add('active');
      
      if (tabId === 'members') renderMembersTab();
      if (tabId === 'report') renderReportTab();
      if (tabId === 'home' && globalData) {
        renderBirthdays();
          renderPrayerTab();
          renderReportTab();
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
          renderPrayerTab();
          renderReportTab();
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
                  group: m["소그룹"] || "",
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
              group: m["소그룹"] || "",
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

    
    function fetchNotice() {
      google.script.run
        .withSuccessHandler(function(res) {
          let dateStr = res.date ? `[${res.date}] ` : "";
          document.getElementById("noticeDisplay").innerText = dateStr + res.content;
          document.getElementById("noticeInput").value = res.content;
        })
        .getNotice();
    }
    
    function editNotice() {
      document.getElementById("noticeDisplay").style.display = "none";
      document.getElementById("noticeEditArea").style.display = "block";
      document.getElementById("editNoticeBtn").style.display = "none";
    }
    
    function cancelEditNotice() {
      document.getElementById("noticeDisplay").style.display = "block";
      document.getElementById("noticeEditArea").style.display = "none";
      document.getElementById("editNoticeBtn").style.display = "block";
    }
    
    function saveNoticeBtn() {
      const text = document.getElementById("noticeInput").value;
      google.script.run
        .withSuccessHandler(function(res) {
          alert(res.message);
          document.getElementById("noticeDisplay").innerText = text;
          cancelEditNotice();
        })
        .saveNotice(text);
    }

    function showApp() {
      // Apply login background to main content
      const bgElem = document.querySelector('.login-left-bg');
      if (bgElem) {
        const bgImg = window.getComputedStyle(bgElem).backgroundImage;
        if (bgImg && bgImg !== 'none') {
          document.getElementById('main-content').style.backgroundImage = 'linear-gradient(rgba(248, 250, 252, 0.92), rgba(248, 250, 252, 0.95)), ' + bgImg;
        }
      }
      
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
            document.getElementById("prayerDate").value = `${y}-${m}-${d}`;
      document.getElementById("repUserDate").value = `${y}-${m}-${d}`;
      const firstDay = `${y}-${m}-01`;
      document.getElementById("repAdminStart").value = firstDay;
      document.getElementById("repAdminEnd").value = `${y}-${m}-${d}`;

      fetchData();

      fetchNotice();
      if (currentUser && currentUser.role === 'admin') {
        const btn = document.getElementById("editNoticeBtn");
        if(btn) btn.style.display = "block";
      } else {
        const btn = document.getElementById("editNoticeBtn");
        if(btn) btn.style.display = "none";
      }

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
          renderBirthdays();
          renderPrayerTab();
          renderReportTab();
          document.getElementById("saveBtn").disabled = false;
        })
        .withFailureHandler(function(err) {
          document.getElementById("tableContainer").innerHTML = "<p style='color:red;'>오류: " + err.message + "</p>";
        })
        .getInitData(dateVal);
    }
    
    
    function getMeetingsForGroup(grp, dayOfWeek) {
      if (!globalData || !globalData.config) return []; 
      const c = globalData.config;
      
      if (dayOfWeek === 3) return c.wednesday || ["수요예배"];
      if (dayOfWeek === 5) return c.friday || ["금요철야"];
      if (dayOfWeek === 0) {
        if (grp === "주일학교") return c.kids;
        if (grp === "중고등부") return c.youth;
        if (grp === "청년부") return c.young;
        return c.adult;
      }
      return [];
    }

    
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

    function renderTable() {
      const container = document.getElementById("tableContainer");
      const dateVal = document.getElementById("attDate").value;
      if (!globalData || !globalData.members) {
        container.innerHTML = "<p>데이터가 없습니다.</p>";
        return;
      }
      const grp = document.getElementById("grpSelect").value;
      
      let filtered = globalData.members;
      if (grp !== "전체 보기" && grp !== "") {
        filtered = filtered.filter(m => m["소그룹"] === grp);
      }
      
      if (filtered.length === 0) {
        container.innerHTML = "<p>해당 소그룹에 명단이 없습니다.</p>";
        document.getElementById("targetMeetingsInfo").innerHTML = "";
        return;
      }


      const dayOfWeek = new Date(dateVal).getDay();

      // Determine which meetings to show columns for
      let targetMeetings = [];
      if (grp !== "전체 보기" && grp !== "") {
        targetMeetings = getMeetingsForGroup(grp, dayOfWeek);
      } else {
        targetMeetings = getMeetingsForGroup("adult", dayOfWeek);
      }
      
      if (targetMeetings.length === 0) {
        container.innerHTML = "<p style='text-align:center; margin-top:20px; color:#64748b;'>해당 날짜에는 예정된 예배 모임이 없습니다.</p>";
        document.getElementById("targetMeetingsInfo").innerHTML = "";
        return;
      }
      
      document.getElementById("targetMeetingsInfo").innerHTML = "체크 항목: " + targetMeetings.join(", ");
      
      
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
      
      const sortOpt = document.getElementById("attSort");
      if (sortOpt && sortOpt.value) {
        const sv = sortOpt.value;
        if (sv === "이름순") {
          filtered.sort((a,b) => (a["이름"]||"").localeCompare(b["이름"]||""));
        } else if (sv === "출석 유무순") {
          filtered.sort((a,b) => a._attCount - b._attCount || (a["이름"]||"").localeCompare(b["이름"]||""));
        } else if (sv === "가족ID순") {
          filtered.sort((a,b) => {
            let fa = parseInt(a["가족ID"])||99999;
            let fb = parseInt(b["가족ID"])||99999;
            return fa - fb || (a["이름"]||"").localeCompare(b["이름"]||"");
          });
        }
      }
      
let html = '<div style="overflow-x: auto;"><table style="width:100%; border-collapse: collapse; min-width: 400px;">';
      html += '<thead><tr style="background:#f8fafc;">';
      html += '<th style="border:1px solid #e2e8f0; padding:10px; font-weight:bold; color:#475569;">이름</th>';
      targetMeetings.forEach(mtg => {
        html += `<th style="border:1px solid #e2e8f0; padding:10px; font-weight:bold; color:#475569;">${mtg}</th>`;
      });
      html += '</tr></thead><tbody>';
      
      
      
      filtered.forEach(m => {
        const name = m["이름"] || m["name"];
        const personGroup = m["소그룹"] || "";
        
        html += `<tr>`;
        html += `<td style="border:1px solid #e2e8f0; padding:10px; text-align:center; font-weight:bold; color:#1e293b;">${name}</td>`;
        
        targetMeetings.forEach(mtg => {
          // Check if attended this specific meeting today
          const att = globalData.attendance.find(a => a["이름"] === name && a["모임명"] === mtg);
          const isAtt = att ? "checked" : "";
          html += `<td style="border:1px solid #e2e8f0; padding:10px; text-align:center;">
              <input type="checkbox" class="att-chk" data-name="${name}" data-group="${personGroup}" data-meeting="${mtg}" ${isAtt} style="transform: scale(1.5); cursor:pointer;">
            </td>`;
        });
        
        html += `</tr>`;
      });
      html += '</tbody></table></div>';
      container.innerHTML = html;
    }

    function submitAttendance() {
      const dateVal = document.getElementById("attDate").value;
      const grp = document.getElementById("grpSelect").value;
      
      const dayOfWeek = new Date(dateVal).getDay();
      let targetMeetings = [];
      if (grp !== "전체 보기" && grp !== "") {
        targetMeetings = getMeetingsForGroup(grp, dayOfWeek);
      } else {
        targetMeetings = getMeetingsForGroup("adult", dayOfWeek);
      }
      
      const chks = document.querySelectorAll(".att-chk");
      let attendedData = [];
      chks.forEach(chk => {
        if (chk.checked) {
          attendedData.push({
            name: chk.getAttribute("data-name"),
            group: chk.getAttribute("data-group"),
            meeting: chk.getAttribute("data-meeting")
          });
        }
      });
      
      document.getElementById("saveBtn").disabled = true;
      document.getElementById("saveBtn").innerText = "저장 중... 🔄";
      
      google.script.run
        .withSuccessHandler(function(res) {
          alert("출석이 저장되었습니다.");
          document.getElementById("saveBtn").disabled = false;
          document.getElementById("saveBtn").innerText = "출석 저장하기";
          fetchData();

      fetchNotice();
      if (currentUser && currentUser.role === 'admin') {
        const btn = document.getElementById("editNoticeBtn");
        if(btn) btn.style.display = "block";
      } else {
        const btn = document.getElementById("editNoticeBtn");
        if(btn) btn.style.display = "none";
      }
 // Refresh UI to reflect new attendance properly
        })
        .withFailureHandler(function(err) {
          alert("오류: " + err.message);
          document.getElementById("saveBtn").disabled = false;
          document.getElementById("saveBtn").innerText = "출석 저장하기";
        })
        .saveAttendanceFull(dateVal, grp, targetMeetings, attendedData);
    }

    function updateGroupSelect() {
      try {
        if (!globalData || !globalData.groups) return;
        
        const selects = [
          document.getElementById('grpSelect'),
          document.getElementById('grpSelectStats'),
          document.getElementById('grpSelectMembers')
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
      
      container.innerHTML = `
        <h3 style="font-size:18px; color:var(--color-primary); margin-bottom:15px;">📅 일자별 출석 인원 (모임별)</h3>
        <div style="position:relative; width:100%; height:40vh; margin-bottom: 40px;">
          <canvas id="dailyChart"></canvas>
        </div>
        <h3 style="font-size:18px; color:var(--color-primary); margin-bottom:15px;">👤 개인별 총 출석 횟수 (모임별)</h3>
        <div style="position:relative; width:100%; height:40vh; margin-bottom: 20px;">
          <canvas id="personChart"></canvas>
        </div>
      `;
      
      let dailyTotal = {};
      let personTotal = {};
      let meetingTypes = new Set();
      
      data.forEach(row => {
        let dateStr = row["날짜문자열"];
        let name = row["이름"] || "";
        let group = row["소그룹"] || "";
        let meeting = row["모임명"] || "기타";
        let displayName = `${name}(${group})`;
        
        meetingTypes.add(meeting);
        
        if(!dailyTotal[dateStr]) dailyTotal[dateStr] = {};
        if(!dailyTotal[dateStr][meeting]) dailyTotal[dateStr][meeting] = 0;
        dailyTotal[dateStr][meeting]++;
        
        if(!personTotal[displayName]) personTotal[displayName] = {};
        if(!personTotal[displayName][meeting]) personTotal[displayName][meeting] = 0;
        personTotal[displayName][meeting]++;
      });
      
      let meetingsArr = Array.from(meetingTypes).sort();
      let datesArr = Object.keys(dailyTotal).sort();
      let namesArr = Object.keys(personTotal).sort();
      
      // Color palette for different meetings
      const colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#14B8A6'];
      
      // --- Daily Chart (Stacked Bar) ---
      let dailyDatasets = meetingsArr.map((mtg, i) => {
        return {
          label: mtg,
          data: datesArr.map(d => dailyTotal[d][mtg] || 0),
          backgroundColor: colors[i % colors.length],
          stack: 'Stack 0',
        };
      });
      
      // Add a line dataset for the total
      let dailyTotalLine = {
          type: 'line',
          label: '총 출석 인원',
          data: datesArr.map(d => meetingsArr.reduce((sum, mtg) => sum + (dailyTotal[d][mtg] || 0), 0)),
          borderColor: '#1e293b',
          backgroundColor: 'transparent',
          borderWidth: 2,
          tension: 0.3,
          pointBackgroundColor: '#1e293b',
          pointRadius: 4,
          pointHoverRadius: 6
      };
      dailyDatasets.push(dailyTotalLine);
      
      if(dailyChartInst) dailyChartInst.destroy();
      const ctxDaily = document.getElementById("dailyChart").getContext("2d");
      dailyChartInst = new Chart(ctxDaily, {
        type: 'bar',
        data: {
          labels: datesArr,
          datasets: dailyDatasets
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: { mode: 'index', intersect: false },
          plugins: { tooltip: { enabled: true }, legend: { position: 'top' } },
          scales: {
            x: { stacked: true },
            y: { stacked: true, beginAtZero: true, ticks: { stepSize: 1 } }
          }
        }
      });
      
      // --- Person Chart (Stacked Bar) ---
      let personDatasets = meetingsArr.map((mtg, i) => {
        return {
          label: mtg,
          data: namesArr.map(n => personTotal[n][mtg] || 0),
          backgroundColor: colors[i % colors.length],
          stack: 'Stack 0',
        };
      });
      
      // Add a line dataset for person total
      let personTotalLine = {
          type: 'line',
          label: '총 출석 횟수',
          data: namesArr.map(n => meetingsArr.reduce((sum, mtg) => sum + (personTotal[n][mtg] || 0), 0)),
          borderColor: '#1e293b',
          backgroundColor: 'transparent',
          borderWidth: 2,
          tension: 0.3,
          pointBackgroundColor: '#1e293b',
          pointRadius: 4,
          pointHoverRadius: 6
      };
      personDatasets.push(personTotalLine);
      
      if(personChartInst) personChartInst.destroy();
      const ctxPerson = document.getElementById("personChart").getContext("2d");
      personChartInst = new Chart(ctxPerson, {
        type: 'bar',
        data: {
          labels: namesArr,
          datasets: personDatasets
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: { mode: 'index', intersect: false },
          plugins: { tooltip: { enabled: true }, legend: { position: 'top' } },
          scales: {
            x: { stacked: true },
            y: { stacked: true, beginAtZero: true, ticks: { stepSize: 1 } }
          }
        }
      });
      
      // Event listener for click (unchanged)
      document.getElementById("personChart").onclick = function(evt) {
        const points = personChartInst.getElementsAtEventForMode(evt, 'nearest', { intersect: true }, true);
        if (points.length) {
          const idx = points[0].index;
          const clickedNameFull = namesArr[idx];
          let nameOnly = clickedNameFull.split('(')[0];
          let personLogs = rawStatsData.filter(r => `${r["이름"]}(${r["소그룹"]})` === clickedNameFull);
          personLogs.sort((a,b) => a["날짜문자열"].localeCompare(b["날짜문자열"]));
          let list = personLogs.map(r => `${r["날짜문자열"]} - ${r["모임명"]}`);
          
          let html = `<div style="padding:15px; background:white; border-radius:8px;">
            <h4 style="margin-bottom:10px; color:var(--color-primary);">${clickedNameFull} 상세 출석 기록</h4>
            <ul style="padding-left:20px; font-size:14px; color:#333; max-height:200px; overflow-y:auto;">
              ${list.map(l => `<li style="margin-bottom:5px;">${l}</li>`).join('')}
            </ul>
          </div>`;
          showToast(html, 5000);
        }
      };
    }
