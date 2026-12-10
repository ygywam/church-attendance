import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# Replace all "온정교회" with "회정교회"
html = html.replace("온정교회", "회정교회")

# Get base64 image
with codecs.open('bg_base64.txt', 'r', 'utf-8') as f:
    b64 = f.read().strip()

bg_css = f"""
    #login-wrapper {{
      position: fixed; top: 0; left: 0; width: 100%; height: 100%;
      background: url('data:image/png;base64,{b64}') no-repeat center center;
      background-size: cover; z-index: -1;
    }}
    #login-wrapper::before {{
      content: ''; position: absolute; top: 0; left: 0; width: 100%; height: 100%;
      background: rgba(255,255,255,0.4); backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
    }}
    .login-box, .signup-box {{
      position: relative; max-width: 400px; margin: 10% auto; padding: 30px;
      background: rgba(255, 255, 255, 0.95); border-radius: 12px;
      box-shadow: 0 8px 32px rgba(0,0,0,0.1); z-index: 10;
    }}
    .auth-tabs {{
      display: flex; margin-bottom: 20px; border-bottom: 2px solid #eee;
    }}
    .auth-tab {{
      flex: 1; text-align: center; padding: 10px; cursor: pointer;
      font-weight: bold; color: #999; transition: 0.3s;
    }}
    .auth-tab.active {{
      color: var(--color-primary); border-bottom: 3px solid var(--color-primary);
    }}
"""

if "#login-wrapper" not in html:
    html = html.replace('</style>', bg_css + '</style>')

login_pattern = r'<div id="login-container".*?</div>\s*<div id="app-container" style="display:none;">'

new_login_ui = '''<div id="login-wrapper">
    <div id="login-box" class="login-box">
      <h2 style="text-align:center; color:var(--color-primary); margin-bottom:20px;">회정교회 출석체크</h2>
      
      <div class="auth-tabs">
        <div id="tabLogin" class="auth-tab active" onclick="switchAuth('login')">로그인</div>
        <div id="tabSignup" class="auth-tab" onclick="switchAuth('signup')">회원가입(1회)</div>
      </div>

      <!-- 로그인 화면 -->
      <div id="formLogin">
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

      <!-- 회원가입 화면 -->
      <div id="formSignup" style="display:none;">
        <p style="font-size:13px; color:#666; margin-bottom:15px; text-align:center; word-break:keep-all;">
          * 본인 이름을 넣고 아이디/비밀번호를 설정해 주세요.<br>(등록된 그룹장 명단과 이름이 일치해야 합니다)
        </p>
        <div style="margin-bottom:15px;">
          <label style="display:block; margin-bottom:5px; color:var(--color-text);">이름 (본명)</label>
          <input type="text" id="regName" placeholder="예: 홍길동" style="width:100%; padding:10px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box;">
        </div>
        <div style="margin-bottom:15px;">
          <label style="display:block; margin-bottom:5px; color:var(--color-text);">새 아이디</label>
          <input type="text" id="regId" style="width:100%; padding:10px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box;">
        </div>
        <div style="margin-bottom:15px;">
          <label style="display:block; margin-bottom:5px; color:var(--color-text);">새 비밀번호</label>
          <input type="password" id="regPw" style="width:100%; padding:10px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box;">
        </div>
        <div style="margin-bottom:25px;">
          <label style="display:block; margin-bottom:5px; color:var(--color-text);">비밀번호 확인</label>
          <input type="password" id="regPwChk" style="width:100%; padding:10px; border:1px solid #ccc; border-radius:8px; box-sizing:border-box;">
        </div>
        <button id="signupBtn" onclick="doSignup()" style="width:100%; padding:12px; font-size:18px; border-radius:8px; background:var(--color-accent); color:#fff; border:none; cursor:pointer;">가입하기</button>
        <div id="signupError" style="color:red; text-align:center; margin-top:15px; font-size:14px;"></div>
      </div>

    </div>
  </div>

  <div id="app-container" style="display:none; position:relative; z-index:20; background:var(--color-bg); min-height:100vh;">'''

html = re.sub(login_pattern, new_login_ui, html, flags=re.DOTALL)

# Add Javascript functions
js_add = '''
    function switchAuth(type) {
      if (type === 'login') {
        document.getElementById('formLogin').style.display = 'block';
        document.getElementById('formSignup').style.display = 'none';
        document.getElementById('tabLogin').classList.add('active');
        document.getElementById('tabSignup').classList.remove('active');
        document.getElementById('loginError').innerText = "";
      } else {
        document.getElementById('formLogin').style.display = 'none';
        document.getElementById('formSignup').style.display = 'block';
        document.getElementById('tabLogin').classList.remove('active');
        document.getElementById('tabSignup').classList.add('active');
        document.getElementById('signupError').innerText = "";
      }
    }

    function doSignup() {
      const name = document.getElementById('regName').value.trim();
      const id = document.getElementById('regId').value.trim();
      const pw = document.getElementById('regPw').value.trim();
      const pwChk = document.getElementById('regPwChk').value.trim();
      
      const err = document.getElementById('signupError');
      err.innerText = "";
      
      if(!name || !id || !pw) { err.innerText = "모든 항목을 입력해 주세요."; return; }
      if(pw !== pwChk) { err.innerText = "비밀번호가 일치하지 않습니다."; return; }
      
      const btn = document.getElementById('signupBtn');
      btn.disabled = true; btn.innerText = "처리 중...";

      google.script.run.withSuccessHandler(res => {
        btn.disabled = false; btn.innerText = "가입하기";
        if(res.success) {
          alert(res.message);
          switchAuth('login');
          document.getElementById('loginId').value = id;
          document.getElementById('loginPw').value = "";
        } else {
          err.innerText = res.message;
        }
      }).withFailureHandler(err => {
        btn.disabled = false; btn.innerText = "가입하기";
        document.getElementById('signupError').innerText = "오류: " + err.message;
      }).processSignup(name, id, pw);
    }
'''

if "function switchAuth" not in html:
    html = html.replace('function checkLogin() {', js_add + '\n    function checkLogin() {')

# Fix app vs login display in JS
html = html.replace("document.getElementById('login-container').style.display = 'block';", "document.getElementById('login-wrapper').style.display = 'block';")
html = html.replace("document.getElementById('login-container').style.display = 'none';", "document.getElementById('login-wrapper').style.display = 'none';")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
