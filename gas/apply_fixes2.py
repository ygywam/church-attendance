import codecs
import re
import json

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. Fix CSS for login-wrapper and login-box (centering and mobile)
# login-wrapper should use flex center
wrapper_css = '''    #login-wrapper {
      position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
      background: #f8fafc; display: flex; align-items: center; justify-content: center; z-index: 1000;
      overflow-y: auto; /* for mobile */
    }'''
html = re.sub(r'#login-wrapper \{.*?\}', wrapper_css, html, flags=re.DOTALL)

# login-box width and mobile
box_css = '''    .login-box {
      display: flex; width: 900px; max-width: 95vw; background: white; border-radius: 12px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.1); overflow: hidden; margin: auto;
    }
    @media (max-width: 768px) {
      .login-box { flex-direction: column; width: 100%; max-width: 400px; height: auto; }
      .login-left { padding: 30px 20px; }
      .login-right { padding: 30px 20px; }
      .sidebar { position: fixed; }
      #main-content { margin-left: 0; }
    }'''
html = re.sub(r'\.login-box \{.*?\}', '', html, flags=re.DOTALL)
html = html.replace('@media (max-width: 768px) {', box_css + '\n    @media (max-width: 768px) {')

# 2. Fix the login-left content (align left, simple church emoji)
left_content = '''        <div class="login-left-content" style="text-align: left; padding: 0 40px; width: 100%; box-sizing: border-box;">
          <div style="font-size:40px; margin-bottom:10px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">⛪</div>
          <h2 id="login-title" style="margin-top:10px; font-weight:400; font-size:32px; color:white; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); word-break: keep-all;">회정교회 출석체크 시스템</h2>
          <p style="margin-top:15px; font-size:16px; font-weight:700; color:white; line-height:1.6; text-shadow: 1px 1px 3px rgba(0,0,0,0.3); word-break: keep-all;">예수 그리스도를 만남이 곧,<br>축복의 시작입니다!!</p>
        </div>'''
html = re.sub(r'<div class="login-left-content".*?</div>', left_content, html, flags=re.DOTALL)

# 3. Footer issues
# Ensure login footer is visible at the very bottom of the wrapper
login_footer = '''<div id="login-footer" style="position: absolute; bottom: 15px; left: 0; width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10;">
  만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none;">이용약관</a> &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none;">개인정보 처리방침</a>
</div>'''
# Check if it already exists, remove it first
html = re.sub(r'<div id="login-footer".*?</div>', '', html, flags=re.DOTALL)
# Inject before the end of login-wrapper
html = html.replace('</div> <!-- End login-wrapper -->', login_footer + '\n  </div> <!-- End login-wrapper -->')
# Wait, if `End login-wrapper` comment doesn't exist?
# The structure is: `<div id="login-wrapper"> ... <div class="login-right">...</div> </div>`
html = re.sub(r'</div>\s*<div id="layout-wrapper">', login_footer + '\n  </div>\n    <div id="layout-wrapper">', html)

# 4. Sidebar logout button scrolling issue
# Make sidebar flex column with auto height, and push logout to bottom
sidebar_css = '''    .sidebar { width: 220px; background: #ffffff; border-right: 1px solid #e2e8f0; height: 100vh; position: fixed; top: 0; left: 0; display: flex; flex-direction: column; z-index: 100; }
    .sidebar-menu { flex: 1; overflow-y: auto; padding-bottom: 20px; }
    .sidebar-bottom { padding: 20px; border-top: 1px solid #e2e8f0; }'''
html = re.sub(r'\.sidebar \{.*?\}', sidebar_css, html, flags=re.DOTALL)

# Change sidebar HTML to use sidebar-bottom
html = html.replace('<div style="padding: 20px; border-top: 1px solid #e2e8f0;">\n          <button onclick="doLogout()" class="logout-btn">로그아웃</button>\n        </div>', '<div class="sidebar-bottom">\n          <button onclick="doLogout()" class="logout-btn">로그아웃</button>\n        </div>')

# 5. Fix fetchData / globalData group loading bug
# If globalData is null after fetchData, it's because getInitData() in GS returned null or threw an error.
# Let's inspect fetchData and add console logs to understand why groups are empty.
fetch_data_replacement = '''function fetchData() {
      const dateVal = document.getElementById("attDate").value;
      if(!dateVal) return;
      document.getElementById("loading").style.display = "block";
      document.getElementById("attTable").style.display = "none";
      
      google.script.run.withSuccessHandler(res => {
        document.getElementById("loading").style.display = "none";
        document.getElementById("attTable").style.display = "table";
        if(res && res.members) {
          globalData = res;
          console.log("globalData loaded:", globalData);
          updateGroupSelect();
          renderTable();
        } else {
          document.getElementById("loading").innerText = "데이터 오류 발생";
        }
      }).withFailureHandler(err => {
        document.getElementById("loading").innerText = "오류: " + err.message;
      }).getInitData(dateVal);
    }'''
html = re.sub(r'function fetchData\(\) \{.*?(?=function renderTable)', fetch_data_replacement + '\n    \n    ', html, flags=re.DOTALL)


# 6. Make main footer sticky and proper
html = re.sub(r'<footer id="main-footer".*?</footer>', '', html, flags=re.DOTALL)
main_footer = '''<footer id="main-footer" style="background:#f1f5f9; color:#64748b; padding:15px 20px; font-size:13px; display:flex; flex-direction:row; justify-content:space-between; align-items:center; border-top:1px solid #e2e8f0; width:calc(100% - 220px); margin-left:220px; position:fixed; bottom:0; box-sizing:border-box; z-index:90;">
      <div>만든이 회정교회 안수집사 조용희</div>
      <div class="footer-links">
        <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none; margin:0 10px;">이용약관</a> | 
        <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none; margin:0 10px;">개인정보 처리방침</a>
      </div>
    </footer>
    <style>@media(max-width:768px){ #main-footer{width:100% !important; margin-left:0 !important;} }</style>'''
html = re.sub(r'</main>\s*</div>\s*<div id="toast">', '</main>\n    </div>\n    ' + main_footer + '\n    <div id="toast">', html)

# 7. Add Lunar birthday indicator
html = re.sub(r'b\.name', 'b.name + (b.isLunar ? " [음]" : "")', html)
# We already did this, so it might be applied twice if we aren't careful.
# Let's clean it up:
html = html.replace('b.name + (b.isLunar ? " [음]" : "") + (b.isLunar ? " [음]" : "")', 'b.name + (b.isLunar ? " [음]" : "")')


with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
