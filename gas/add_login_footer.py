import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

login_footer = '''<div style="position:absolute; bottom:20px; width:100%; text-align:center; color:#94a3b8; font-size:13px; z-index:10;">
  만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#94a3b8; text-decoration:none;">이용약관</a> &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#94a3b8; text-decoration:none;">개인정보 처리방침</a>
</div>'''

html = html.replace('</div> <!-- End login-right -->', '</div> <!-- End login-right -->\n      ' + login_footer)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
