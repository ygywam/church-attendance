import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Add .card to CSS if missing
if '.card {' not in text:
    css_card = '''
.card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 6px rgba(0,0,0,0.1);
  padding: 20px;
}
'''
    text = text.replace('</style>', css_card + '</style>')

# 2. Add renderTable sorting logic properly
render_logic_old = '''      if (targetMeetings.length === 0) {
        container.innerHTML = "<p style='text-align:center; margin-top:20px; color:#64748b;'>해당 날짜에는 설정된 예배 모임이 없습니다.</p>";
        document.getElementById("targetMeetingsInfo").innerHTML = "";
        return;
      }
      
      document.getElementById("targetMeetingsInfo").innerHTML = "체크 모임: " + targetMeetings.join(", ");
      
      let html = '<div style="overflow-x: auto;"><table style="width:100%; border-collapse: collapse; min-width: 400px;">';'''

render_logic_new = '''      if (targetMeetings.length === 0) {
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
      
      let html = '<div style="overflow-x: auto;"><table style="width:100%; border-collapse: collapse; min-width: 400px;">';'''
text = text.replace(render_logic_old, render_logic_new)


with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
