import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# I will replace the ENTIRE login-wrapper to perfectly clean up all duplicates and ensure structure
start_idx = html.find('<div id="login-wrapper">')
end_idx = html.find('<div id="app-container">')

if start_idx != -1 and end_idx != -1:
    clean_login_wrapper = '''<div id="login-wrapper" style="position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: #f8fafc; display: flex; align-items: center; justify-content: center; z-index: 1000; overflow-y: auto;">
    <div class="login-box" style="display: flex; flex-direction: row; width: 1000px; max-width: 95vw; background: white; border-radius: 12px; box-shadow: 0 10px 25px rgba(0,0,0,0.1); overflow: hidden; margin: auto; max-height: 90vh;">
      <div class="login-left" style="flex: 1.2; position: relative; display: flex; flex-direction: column; justify-content: center; align-items: center; overflow: hidden; background: var(--color-primary);">
        <div class="login-left-bg"></div>
        <div class="login-left-content" style="display:flex; flex-direction:column; justify-content:center; align-items:flex-start; padding-left: 40px; box-sizing: border-box; width: 100%; position: relative; z-index: 2;">
          <h2 id="login-title" style="margin-top:10px; font-weight:400; font-size:32px; color:white; text-shadow: 2px 2px 4px rgba(0,0,0,0.3); word-break: keep-all; text-align: left; margin-bottom: 0; display:flex; align-items:center; gap:10px;">
            <span style="font-size:36px;">⛪</span> 회정교회 출석체크 시스템
          </h2>
          <p style="margin-top:15px; font-size:18px; font-weight:700; color:white; line-height:1.6; text-shadow: 1px 1px 3px rgba(0,0,0,0.3); text-align:left; word-break: keep-all; padding-left: 55px;">예수 그리스도를 만남이 곧,<br>축복의 시작입니다!!</p>
        </div>
      </div>
      <div class="login-right" style="flex: 1.0; padding: 40px; display: flex; flex-direction: column; justify-content: center; background: #ffffff;">
        <h3 style="margin-bottom:10px; font-size:24px; color:#1e293b; font-weight:700;">로그인</h3>
        <p style="color:#64748b; margin-bottom: 30px; font-size:14px;">아이디와 비밀번호를 입력해 주세요.</p>
        
        <div class="auth-tabs" style="margin-bottom:25px; border-bottom:1px solid #e2e8f0; display:flex;">
          <div id="tabLogin" class="auth-tab active" onclick="switchAuth('login')" style="flex:1; text-align:center; padding:12px; cursor:pointer; font-weight:bold; color:var(--color-primary); border-bottom:2px solid var(--color-primary);">로그인</div>
          <div id="tabSignup" class="auth-tab" onclick="switchAuth('signup')" style="flex:1; text-align:center; padding:12px; cursor:pointer; color:#94a3b8;">회원가입</div>
        </div>
        
        <div id="formLogin">
          <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">아이디</label>
          <input type="text" id="loginId" placeholder="아이디 입력" class="auth-input" style="width:100%; padding:12px 15px; margin-bottom:15px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
          
          <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">비밀번호</label>
          <input type="password" id="loginPw" placeholder="비밀번호 입력" class="auth-input" style="width:100%; padding:12px 15px; margin-bottom:25px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
          
          <button id="loginBtn" class="auth-btn" onclick="doLogin()" style="width:100%; padding:14px; background:var(--color-primary); color:white; border:none; border-radius:8px; font-weight:bold; font-size:15px; cursor:pointer;">확인하기</button>
          <div id="loginError" class="auth-error" style="color:#ef4444; font-size:13px; margin-top:15px; text-align:center;"></div>
        </div>
        
        <div id="formSignup" style="display:none;">
          <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">이름 (실명)</label>
          <input type="text" id="regName" placeholder="이름 입력" class="auth-input" style="width:100%; padding:10px 15px; margin-bottom:10px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
          <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">사용할 아이디</label>
          <input type="text" id="regId" placeholder="아이디 입력" class="auth-input" style="width:100%; padding:10px 15px; margin-bottom:10px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
          <div style="display:flex; gap:10px; margin-bottom:15px;">
            <div style="flex:1;">
              <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">비밀번호</label>
              <input type="password" id="regPw" class="auth-input" style="width:100%; padding:10px 15px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
            </div>
            <div style="flex:1;">
              <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">비밀번호 확인</label>
              <input type="password" id="regPwChk" class="auth-input" style="width:100%; padding:10px 15px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
            </div>
          </div>
          <button id="signupBtn" class="auth-btn" onclick="doSignup()" style="width:100%; padding:14px; background:var(--color-primary); color:white; border:none; border-radius:8px; font-weight:bold; font-size:15px; cursor:pointer;">가입하기</button>
          <div id="signupError" class="auth-error" style="color:#ef4444; font-size:13px; margin-top:10px; text-align:center;"></div>
        </div>
      </div>
    </div>
    
    <div id="login-footer" style="position: absolute; bottom: 15px; left: 0; width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10;">
      만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none;">이용약관</a> &nbsp;|&nbsp; <a href="#" onclick="alert('준비 중입니다.')" style="color:#64748b; text-decoration:none;">개인정보 처리방침</a>
    </div>
  </div>

  '''
    html = html[:start_idx] + clean_login_wrapper + html[end_idx:]

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
