import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Rename sidebar tab
text = text.replace('id="tab-attendance" class="sidebar-item active"', 'id="tab-attendance" class="sidebar-item"')
text = text.replace('id="tab-birthday" class="sidebar-item"', 'id="tab-home" class="sidebar-item active"')
text = text.replace('🎂 생일 관리', '🏠 홈')

# Move the tab-home div up if possible, but let's just leave it where it is and rename it, then it's technically fine, 
# or we can rearrange it using string manipulation.
# Let's search for the sidebar items
sidebar_match = re.search(r'<div class="sidebar-menu">.*?</div>', text, flags=re.DOTALL)
if sidebar_match:
    sidebar = sidebar_match.group(0)
    home_tab = re.search(r'<div id="tab-home".*?</div>', sidebar, flags=re.DOTALL).group(0)
    sidebar = sidebar.replace(home_tab, '')
    sidebar = sidebar.replace('<div class="sidebar-menu">', '<div class="sidebar-menu">\n      ' + home_tab)
    text = text.replace(sidebar_match.group(0), sidebar)

# 2. Rename sec-birthday to sec-home, make it active
text = text.replace('id="sec-attendance" class="container section active"', 'id="sec-attendance" class="container section"')
text = text.replace('id="sec-birthday" class="container section"', 'id="sec-home" class="container section active"')

# 3. Add Notice section inside sec-home, above the birthday calendar
notice_html = '''
    <div style="background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); margin-bottom: 30px;">
      <h2 style="margin-bottom: 15px; color: var(--color-primary); display: flex; justify-content: space-between; align-items: center;">
        <span>📢 목사님 공지사항</span>
        <button id="editNoticeBtn" onclick="editNotice()" style="display:none; font-size:12px; padding:5px 10px; background:#e2e8f0; color:#475569; border:none; border-radius:4px; cursor:pointer;">수정하기</button>
      </h2>
      <div id="noticeDisplay" style="white-space: pre-wrap; font-size: 16px; line-height: 1.6; color: #333;">공지사항을 불러오는 중입니다...</div>
      <div id="noticeEditArea" style="display:none; margin-top:10px;">
        <textarea id="noticeInput" style="width:100%; height:150px; padding:10px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box; font-family:inherit; resize:vertical;"></textarea>
        <div style="text-align:right; margin-top:10px;">
          <button onclick="cancelEditNotice()" style="padding:8px 15px; background:#f1f5f9; color:#475569; border:none; border-radius:6px; cursor:pointer; margin-right:10px;">취소</button>
          <button onclick="saveNoticeBtn()" style="padding:8px 15px; background:var(--color-primary); color:white; border:none; border-radius:6px; cursor:pointer;">저장</button>
        </div>
      </div>
    </div>
'''
text = text.replace('<h2>🎂 이달의 생일자</h2>', notice_html + '\n    <h2>🎂 이달의 생일자</h2>')

# 4. Add JS for Notice
js_code = '''
    function fetchNotice() {
      google.script.run
        .withSuccessHandler(function(res) {
          document.getElementById("noticeDisplay").innerText = res;
          document.getElementById("noticeInput").value = res;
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
'''
if 'function fetchNotice' not in text:
    text = text.replace('function showApp() {', js_code + '\n    function showApp() {')

# 5. Call fetchNotice() and show/hide admin button
admin_code = '''
      fetchNotice();
      if (currentUser && currentUser.role === 'admin') {
        const btn = document.getElementById("editNoticeBtn");
        if(btn) btn.style.display = "block";
      } else {
        const btn = document.getElementById("editNoticeBtn");
        if(btn) btn.style.display = "none";
      }
'''
if 'fetchNotice();' not in text:
    text = text.replace('fetchData();', 'fetchData();\n' + admin_code)
    
# Wait, also make showTab update the active tab content
# Need to make sure `showTab` defaults to 'sec-home' on startup
text = text.replace("showTab('sec-attendance',", "showTab('sec-home',")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
