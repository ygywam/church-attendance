import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Insert renderTable and submitAttendance right before function updateGroupSelect
code_to_insert = '''
    function getMeetingsForGroup(grp) {
      if (!globalData || !globalData.config) return ["주일예배"]; // fallback
      const c = globalData.config;
      if (grp === "주일학교") return c.kids;
      if (grp === "중고등부") return c.youth;
      if (grp === "청년부") return c.young;
      // otherwise assume adult
      return c.adult;
    }

    function renderTable() {
      const container = document.getElementById("tableContainer");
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

      // Determine which meetings to show columns for
      let targetMeetings = [];
      if (grp !== "전체 보기" && grp !== "") {
        targetMeetings = getMeetingsForGroup(grp);
      } else {
        // For 전체 보기, just show a generic "출석" or all possible meetings.
        // Let's just show 주일 1부, 주일 2부, 주일 오후, 소그룹 모임 as default
        targetMeetings = getMeetingsForGroup("adult");
      }
      
      document.getElementById("targetMeetingsInfo").innerHTML = "체크 항목: " + targetMeetings.join(", ");
      
      let html = '<div style="overflow-x: auto;"><table style="width:100%; border-collapse: collapse; min-width: 400px;">';
      html += '<thead><tr style="background:#f8fafc;">';
      html += '<th style="border:1px solid #e2e8f0; padding:10px; font-weight:bold; color:#475569;">이름</th>';
      targetMeetings.forEach(mtg => {
        html += `<th style="border:1px solid #e2e8f0; padding:10px; font-weight:bold; color:#475569;">${mtg}</th>`;
      });
      html += '</tr></thead><tbody>';
      
      const dateVal = document.getElementById("attDate").value;
      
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
      
      let targetMeetings = [];
      if (grp !== "전체 보기" && grp !== "") {
        targetMeetings = getMeetingsForGroup(grp);
      } else {
        targetMeetings = getMeetingsForGroup("adult");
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
          fetchData(); // Refresh UI to reflect new attendance properly
        })
        .withFailureHandler(function(err) {
          alert("오류: " + err.message);
          document.getElementById("saveBtn").disabled = false;
          document.getElementById("saveBtn").innerText = "출석 저장하기";
        })
        .saveAttendanceFull(dateVal, grp, targetMeetings, attendedData);
    }

'''

text = text.replace('function updateGroupSelect', code_to_insert + '    function updateGroupSelect')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
