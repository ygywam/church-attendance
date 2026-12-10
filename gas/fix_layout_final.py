import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. Restore .login-box CSS and responsive design
css_to_insert = '''
    .login-box {
      display: flex; flex-direction: row; width: 1000px; max-width: 95vw; background: white; border-radius: 12px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.1); overflow: hidden; margin: auto; max-height: 90vh;
    }
    @media (max-width: 768px) {
      .login-box { flex-direction: column; width: 100%; max-width: 400px; overflow-y: auto; }
      .login-left { padding: 30px 20px; flex: auto; }
      .login-right { padding: 30px 20px; flex: auto; }
      #main-footer { width: 100% !important; margin-left: 0 !important; }
      .sidebar { display: none; }
    }
'''
# I will just insert it directly into the style block
html = html.replace('</style>', css_to_insert + '\n  </style>')

# Ensure login-left is flex: 1.2 and right is 1.0
html = re.sub(r'\.login-left\s*\{.*?\}', '.login-left { flex: 1.2; position: relative; display: flex; flex-direction: column; justify-content: center; align-items: center; overflow: hidden; }', html, count=1)
html = re.sub(r'\.login-right\s*\{.*?\}', '.login-right { flex: 1.0; padding: 40px; display: flex; flex-direction: column; justify-content: center; background: #ffffff; }', html, count=1)


# 2. Add Login Footer correctly
login_footer = '''<div id="login-footer" style="position: absolute; bottom: 15px; left: 0; width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10;">
  만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none;">이용약관</a> &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none;">개인정보 처리방침</a>
</div>'''
# Check if it exists and remove it
html = re.sub(r'<div id="login-footer".*?</div>', '', html, flags=re.DOTALL)
html = html.replace('</div> <!-- End login-right -->', '</div> <!-- End login-right -->\n      ' + login_footer)

# 3. Restore Main Footer
main_footer = '''<footer id="main-footer" style="background:#f1f5f9; color:#64748b; padding:15px 20px; font-size:13px; display:flex; flex-direction:row; justify-content:space-between; align-items:center; border-top:1px solid #e2e8f0; width:calc(100% - 220px); margin-left:220px; position:fixed; bottom:0; box-sizing:border-box; z-index:90;">
      <div>만든이 회정교회 안수집사 조용희</div>
      <div class="footer-links">
        <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none; margin:0 10px;">이용약관</a> | 
        <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none; margin:0 10px;">개인정보 처리방침</a>
      </div>
    </footer>'''
# Check if main-footer exists and remove
html = re.sub(r'<footer id="main-footer".*?</footer>', '', html, flags=re.DOTALL)
html = html.replace('<div id="toast">', main_footer + '\n  <div id="toast">')

# 4. "예수 그리스도를 만남이~ 이 전도문구는 좌측정렬로. 지금 자리에서 예수 글자에 맞춰서 좌측 정렬로 해줘."
# Right now:
# <div class="login-left-content" style="text-align: center; display:flex; flex-direction:column; justify-content:center; align-items:center;">
# Let's change it so the text aligns left, but the block is centered.
new_left_content = '''<div class="login-left-content" style="display:flex; flex-direction:column; justify-content:center; align-items:flex-start; padding-left: 40px; box-sizing: border-box; width: 100%;">
          <div style="font-size:40px; margin-bottom:10px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">⛪</div>
          <h2 id="login-title" style="margin-top:10px; font-weight:400; font-size:36px; color:white; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); word-break: keep-all; text-align: left; margin-bottom: 0;">회정교회 출석체크 시스템</h2>
          <p style="margin-top:15px; font-size:18px; font-weight:700; color:white; line-height:1.6; text-shadow: 1px 1px 3px rgba(0,0,0,0.3); text-align:left; word-break: keep-all;">예수 그리스도를 만남이 곧,<br>축복의 시작입니다!!</p>
        </div>'''
html = re.sub(r'<div class="login-left-content".*?</div>', new_left_content, html, flags=re.DOTALL)


# 5. Fix Mobile Sidebar CSS (Hide the PC sidebar on mobile, use mobile header)
html = html.replace('.sidebar { width: 220px;', '@media (min-width: 769px) {\n      .sidebar { width: 220px; background: #ffffff; border-right: 1px solid #e2e8f0; height: 100vh; position: fixed; top: 0; left: 0; display: flex; flex-direction: column; z-index: 100; }\n    }\n    @media (max-width: 768px) {\n      .sidebar { display: none !important; }\n    }\n    /* fallback */\n    .sidebar { width: 220px;')


with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
