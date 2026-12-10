import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. Login Box Width & Layout (Make it wider to prevent wrapping)
html = html.replace('.login-box { display: flex; width: 900px;', '.login-box { display: flex; width: 1000px; max-width: 95vw;')
html = html.replace('.login-left { flex: 1.0;', '.login-left { flex: 1.2;')
html = html.replace('.login-right { flex: 1.2;', '.login-right { flex: 1.0;')

# Replace SVG cross with generic church icon (or just text emoji)
old_svg = '''<svg width="60" height="60" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" style="margin-bottom:15px; filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));">
  <path d="M20 20 L50 10 L80 20 L80 80 L50 90 L20 80 Z" fill="#ffffff" opacity="0.9" />
  <path d="M50 10 L50 90" stroke="#2563eb" stroke-width="4" />
  <path d="M35 45 L65 45" stroke="#2563eb" stroke-width="4" />
  <path d="M50 25 L50 75" stroke="#2563eb" stroke-width="4" />
</svg>'''
new_icon = '<div style="font-size:50px; margin-bottom:10px; text-shadow: 2px 2px 4px rgba(0,0,0,0.3);">⛪</div>'
html = html.replace(old_svg, new_icon)

# Fix Alignment of Evangelism text
old_text_align = '''<div class="login-left-content" style="text-align:center;">'''
new_text_align = '''<div class="login-left-content" style="text-align:center; display:flex; flex-direction:column; justify-content:center; align-items:center;">'''
html = html.replace(old_text_align, new_text_align)

old_p = '<p style="margin-top:20px; font-size:18px; font-weight:700; color:white; line-height:1.6; text-shadow: 1px 1px 3px rgba(0,0,0,0.3);">예수 그리스도를 만남이 곧,<br>축복의 시작입니다!!</p>'
new_p = '<p style="margin-top:20px; font-size:18px; font-weight:700; color:white; line-height:1.6; text-shadow: 1px 1px 3px rgba(0,0,0,0.3); text-align:left;">예수 그리스도를 만남이 곧,<br>축복의 시작입니다!!</p>'
html = html.replace(old_p, new_p)

# Mobile login box overflowing (needs max-height or scroll)
mobile_css = '''
    @media (max-width: 768px) {
      .login-box { flex-direction: column; width: 90%; max-height: 90vh; overflow-y: auto; }
      .login-left { padding: 40px 20px; }
      .login-right { padding: 30px 20px; }
    }
'''
if 'max-height: 90vh' not in html:
    html = html.replace('@media (max-width: 768px) {', mobile_css + '\n    @media (max-width: 768px) {')

# Login footer
login_footer = '''<div id="login-footer" style="position:absolute; bottom:20px; width:100%; text-align:center; color:#94a3b8; font-size:13px; z-index:10;">
  만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#94a3b8; text-decoration:none;">이용약관</a> &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#94a3b8; text-decoration:none;">개인정보 처리방침</a>
</div>'''
if 'login-footer' not in html:
    html = html.replace('</div> <!-- End login-right -->', '</div> <!-- End login-right -->\n      </div>' + login_footer)
    html = html.replace('</div> <!-- End login-right -->\n      </div>', '</div> <!-- End login-right -->\n      ')

# Main footer sticky bottom
html = html.replace('margin-top:auto; z-index:100;', 'margin-top:auto; z-index:100; position: sticky; bottom: 0;')

# Lunar birthday indicator
html = html.replace('b.name', 'b.name + (b.isLunar ? " [음]" : "")')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
