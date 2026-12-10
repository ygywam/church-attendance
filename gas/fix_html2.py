import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

login_ui = '''</head>
<body>
  <div id="login-container" class="container section active" style="max-width: 400px; margin: 100px auto; padding: 30px;">
    <h2 style="text-align:center; color:var(--color-primary); margin-bottom:20px;">온정교회 관리자 로그인</h2>
    <div style="margin-bottom:15px;">
      <label style="display:block; margin-bottom:5px; color:var(--color-text);">아이디</label>
      <input type="text" id="loginId" style="width:100%; padding:10px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box;">
    </div>
    <div style="margin-bottom:25px;">
      <label style="display:block; margin-bottom:5px; color:var(--color-text);">비밀번호</label>
      <input type="password" id="loginPw" style="width:100%; padding:10px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box;" onkeypress="if(event.keyCode===13) doLogin()">
    </div>
    <button id="loginBtn" onclick="doLogin()" style="width:100%; padding:12px; font-size:18px; border-radius:8px;">로그인</button>
    <div id="loginError" style="color:red; text-align:center; margin-top:15px; font-size:14px;"></div>
  </div>

  <div id="app-container" style="display:none;">'''

if 'id="login-container"' not in html:
    html = re.sub(r'</head>\s*<body>', login_ui, html)
    
    old_header_pattern = r'<div id="header">.*?<h2>온정교회 출석부</h2>.*?</div>'
    new_header = '''<div id="header" style="display:flex; justify-content:space-between; align-items:center;">
    <h2 style="margin:0;">온정교회 출석부</h2>
    <button onclick="doLogout()" style="padding: 6px 12px; font-size: 14px; width:auto; border-radius: 5px; background: #ef4444; color:white; border:none; cursor:pointer;">로그아웃</button>
  </div>'''
    html = re.sub(old_header_pattern, new_header, html, flags=re.DOTALL)

    html = re.sub(r'<!-- 외부 라이브러리 -->', '</div>\n\n  <!-- 외부 라이브러리 -->', html)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
