import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

new_left_content = '''<div class="login-left-content" style="display:flex; flex-direction:column; justify-content:center; align-items:flex-start; padding-left: 40px; box-sizing: border-box; width: 100%;">
          <h2 id="login-title" style="margin-top:10px; font-weight:400; font-size:32px; color:white; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); word-break: keep-all; text-align: left; margin-bottom: 0; display:flex; align-items:center; gap:10px;">
            <span style="font-size:36px;">⛪</span> 회정교회 출석체크 시스템
          </h2>
          <p style="margin-top:15px; font-size:18px; font-weight:700; color:white; line-height:1.6; text-shadow: 1px 1px 3px rgba(0,0,0,0.3); text-align:left; word-break: keep-all; padding-left: 55px;">예수 그리스도를 만남이 곧,<br>축복의 시작입니다!!</p>
        </div>'''
html = re.sub(r'<div class="login-left-content".*?</div>', new_left_content, html, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
