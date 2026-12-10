import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

correct_fetchData = '''function fetchData() {
      const dateVal = document.getElementById("attDate").value;
      if(!dateVal) return;
      document.getElementById("loading").style.display = "block";
      document.getElementById("loading").innerText = "데이터를 불러오는 중입니다...";
      document.getElementById("tableContainer").innerHTML = "";
      
      google.script.run.withSuccessHandler(res => {
        document.getElementById("loading").style.display = "none";
        if(res && res.members) {
          globalData = res;
          console.log("globalData loaded:", globalData);
          updateGroupSelect();
          renderTable();
        } else {
          document.getElementById("loading").innerText = "데이터 오류 발생";
          document.getElementById("loading").style.display = "block";
        }
      }).withFailureHandler(err => {
        document.getElementById("loading").innerText = "오류: " + err.message;
        document.getElementById("loading").style.display = "block";
      }).getInitData(dateVal);
    }'''

html = re.sub(r'function fetchData\(\) \{.*?(?=function renderTable)', correct_fetchData + '\n    \n    ', html, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
