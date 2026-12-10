import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

new_render_stats = '''function renderStats(data, grp) {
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
    }'''

text = re.sub(r'function renderStats\(data, grp\) \{.*?\}\s*(?=</script>)', new_render_stats + '\n', text, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
