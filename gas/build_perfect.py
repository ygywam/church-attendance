import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. Extract base64 image
img_match = re.search(r'data:image/png;base64,[A-Za-z0-9+/=]+', html)
img_b64 = img_match.group(0) if img_match else ''

# 2. Extract Javascript block (first occurrence)
js_match = re.search(r'<script>\s*let globalData.*?</script>', html, flags=re.DOTALL)
if not js_match:
    print("Failed to find JS!")
    exit(1)
js_code = js_match.group(0)

# Add typing effect to JS
js_typing = '''
    const textToType = "회정교회 출석체크 시스템";
    let typeIdx = 0;
    let typeTimer = null;
    
    function typeEffect() {
      if (typeIdx < textToType.length) {
        document.getElementById('login-title').innerHTML += textToType.charAt(typeIdx);
        typeIdx++;
        typeTimer = setTimeout(typeEffect, 100);
      }
    }
'''
if 'function typeEffect' not in js_code:
    js_code = js_code.replace('function switchAuth(type) {', js_typing + '\n    function switchAuth(type) {')

# Fix checkLogin to start typing effect
check_login_fix = '''document.getElementById('login-wrapper').style.display = 'block';
        document.getElementById('app-container').style.display = 'none';
        
        clearTimeout(typeTimer);
        document.getElementById('login-title').innerHTML = "";
        typeIdx = 0;
        typeEffect();'''
js_code = re.sub(r"document\.getElementById\('login-wrapper'\)\.style\.display = 'block';\s*document\.getElementById\('app-container'\)\.style\.display = 'none';", check_login_fix, js_code)

# Fix doLogout to start typing effect
if 'typeEffect();' not in js_code.split('function doLogout()')[1][:500]:
    do_logout_fix = '''document.getElementById('app-container').style.display = 'none';
      document.getElementById('login-wrapper').style.display = 'block';
      document.getElementById('loginId').value = "";
      document.getElementById('loginPw').value = "";
      
      clearTimeout(typeTimer);
      document.getElementById('login-title').innerHTML = "";
      typeIdx = 0;
      typeEffect();'''
    js_code = re.sub(r"document\.getElementById\('app-container'\)\.style\.display = 'none';\s*document\.getElementById\('login-wrapper'\)\.style\.display = 'block';\s*document\.getElementById\('loginId'\)\.value = \"\";\s*document\.getElementById\('loginPw'\)\.value = \"\";", do_logout_fix, js_code)

# Fix JS switchAuth for the split layout styling (which uses flex and borders on #tabLogin, #tabSignup)
js_switch = '''
    function switchAuth(type) {
      if (type === 'login') {
        document.getElementById('formLogin').style.display = 'block';
        document.getElementById('formSignup').style.display = 'none';
        document.getElementById('tabLogin').style.color = 'var(--color-primary)';
        document.getElementById('tabLogin').style.borderBottom = '2px solid var(--color-primary)';
        document.getElementById('tabSignup').style.color = '#94a3b8';
        document.getElementById('tabSignup').style.borderBottom = 'none';
        document.getElementById('loginError').innerText = "";
      } else {
        document.getElementById('formLogin').style.display = 'none';
        document.getElementById('formSignup').style.display = 'block';
        document.getElementById('tabLogin').style.color = '#94a3b8';
        document.getElementById('tabLogin').style.borderBottom = 'none';
        document.getElementById('tabSignup').style.color = 'var(--color-primary)';
        document.getElementById('tabSignup').style.borderBottom = '2px solid var(--color-primary)';
        document.getElementById('signupError').innerText = "";
      }
    }
'''
js_code = re.sub(r'function switchAuth\(type\) \{.*?\}', js_switch.strip(), js_code, flags=re.DOTALL)

# 3. Extract CSS (base)
css_match = re.search(r'<style>(.*?)</style>', html, flags=re.DOTALL)
css = css_match.group(1) if css_match else ''
# Remove old layout/login css and tab-bar css
css = re.sub(r'/\* 하단 메뉴 탭바 \*/.*?\}', '', css, flags=re.DOTALL)
css = re.sub(r'\.tab-bar\s*\{.*?\}', '', css, flags=re.DOTALL)
css = re.sub(r'\.tab-item\s*\{.*?\}', '', css, flags=re.DOTALL)
css = re.sub(r'\.tab-item\.active\s*\{.*?\}', '', css, flags=re.DOTALL)
css = re.sub(r'#login-wrapper\s*\{.*?(?=\/\*|\Z)', '', css, flags=re.DOTALL) # risky, we will just manually append the new CSS

css_additions = '''
    /* 로그인 레이아웃 (PC/모바일 반응형 스플릿 뷰) */
    #login-wrapper {
      position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
      background: #f8fafc; display: flex; align-items: center; justify-content: center; z-index: 1000;
    }
    .login-box {
      background: white; width: 900px; max-width: 95%; height: 600px; max-height: 90vh;
      border-radius: 20px; box-shadow: 0 20px 40px rgba(0,0,0,0.1);
      display: flex; overflow: hidden; flex-direction: column;
    }
    .login-left {
      flex: 1; background: var(--color-primary); color: white;
      display: flex; flex-direction: column; justify-content: center; padding: 40px;
      position: relative;
    }
    .login-left-bg {
      position: absolute; top:0; left:0; width:100%; height:100%;
      background-image: url('BASE64_PLACEHOLDER'); background-size: cover; background-position: center;
      opacity: 0.2; mix-blend-mode: overlay;
    }
    .login-left-content { position: relative; z-index: 2; }
    .badge { background: #38bdf8; color: #0f172a; padding: 6px 12px; border-radius: 20px; font-weight: 800; font-size: 12px; letter-spacing: 1px; }
    #login-title { font-size: 28px; min-height: 80px; }
    .login-right { flex: 1.2; padding: 40px; display: flex; flex-direction: column; justify-content: center; background: #ffffff; }
    
    @media (min-width: 768px) {
      .login-box { flex-direction: row; }
      #login-title { font-size: 36px; min-height: 100px; }
      
      /* App 내부 배경 블러 처리 */
      body {
        background-image: url('BASE64_PLACEHOLDER');
        background-size: cover; background-position: center; background-attachment: fixed;
      }
      body::before {
        content: ''; position: fixed; top:0; left:0; width:100vw; height:100vh;
        background: rgba(248, 250, 252, 0.85); backdrop-filter: blur(10px); z-index: -1;
      }
    }

    /* 새 앱 레이아웃 스타일 */
    #app-container {
      display: none; 
      min-height: 100vh;
      flex-direction: column;
      position: relative;
      z-index: 20;
    }
    
    .pc-only { display: none !important; }
    .mobile-only { display: flex; }
    
    .logout-btn { padding: 6px 12px; font-size: 14px; width:auto; border-radius: 5px; background: #ef4444; color:white; border:none; cursor:pointer; font-weight:bold; }
    
    #mobile-header {
      justify-content: space-between; align-items: center;
      padding: 15px 20px; background: white; border-bottom: 1px solid #ddd;
      position: sticky; top: 0; z-index: 100; box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    #mobile-header h2 { margin: 0; font-size: 18px; color: var(--color-primary); font-family: var(--font-heading); }
    
    #layout-wrapper { display: flex; flex-direction: column; flex: 1; }
    
    .sidebar { background: white; border-bottom: 1px solid #ddd; position: sticky; top: 62px; z-index: 90; }
    .sidebar-brand h2 { font-size: 20px; color: var(--color-primary); font-family: var(--font-heading); margin:0; line-height:1.4; word-break:keep-all; }
    
    .menu-items { display: flex; flex-direction: row; overflow-x: auto; width:100%; }
    .menu-items::-webkit-scrollbar { height: 0px; }
    
    .tab-item { flex: 1; padding: 12px 5px; text-align: center; white-space: nowrap; cursor: pointer; color: #94a3b8; font-weight: bold; font-size: 15px; transition: 0.2s; border-bottom: 3px solid transparent; }
    .tab-item.active { color: var(--color-primary); border-bottom: 3px solid var(--color-primary); }
    
    #main-content { flex: 1; padding-bottom: 40px; }
    
    #main-footer {
      background: #f1f5f9; color: #64748b; padding: 20px; font-size: 13px;
      display: flex; flex-direction: column; align-items: center; gap: 10px;
      text-align: center; border-top: 1px solid #e2e8f0; margin-top: auto;
    }
    .footer-links a { color: #64748b; text-decoration: none; margin: 0 10px; }
    .footer-links a:hover { color: var(--color-primary); }
    
    @media (min-width: 768px) {
      .pc-only { display: block !important; }
      .pc-only-flex { display: flex !important; }
      .mobile-only { display: none !important; }
      
      #layout-wrapper { flex-direction: row; gap: 20px; padding: 20px; margin: 0; width: 100%; box-sizing: border-box; }
      
      .sidebar {
        flex-direction: column; width: 220px; min-width: 220px; 
        height: calc(100vh - 40px);
        position: sticky; top: 20px; 
        border-bottom: none; border-right: none;
        display: flex; padding-top: 30px; 
        box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        border-radius: 16px;
      }
      .sidebar-brand { padding: 0 20px 30px; text-align: left; }
      
      .menu-items { flex-direction: column; overflow-x: visible; flex: 1; gap: 5px; padding: 0 10px; }
      .tab-item { 
        text-align: left; padding: 12px 20px; border-bottom: none; border-left: none; font-size: 16px; 
        border-radius: 10px; flex: none; margin-bottom: 5px;
      }
      .tab-item.active { border-bottom: none; border-left: none; background: var(--color-primary); color: white; }
      
      #main-content {
        background: white; border-radius: 16px; box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        display: flex; flex-direction: column;
      }
      
      .sidebar-footer { padding: 20px; margin-top: auto; border-top: 1px solid #eee; }
      .sidebar-footer .logout-btn { width: 100%; padding: 10px; }
      
      #main-footer { flex-direction: row; justify-content: space-between; border-radius: 0 0 16px 16px; border-top: 1px solid #eee; }
    }
'''

if img_b64:
    css_additions = css_additions.replace('BASE64_PLACEHOLDER', img_b64)

css = css + css_additions

# Add font import if not present
if '@import url' not in css:
    css = "@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap');\n" + css
    css = css.replace('--font-body: sans-serif;', "--font-body: 'Noto Sans KR', sans-serif;")
    css = css.replace('--font-heading: sans-serif;', "--font-heading: 'Noto Sans KR', sans-serif;")

# 4. Extract sections precisely!
sec_att_match = re.search(r'<div id="sec-attendance".*?(?=<div id="sec-birthday")', html, flags=re.DOTALL)
sec_bir_match = re.search(r'<div id="sec-birthday".*?(?=<div id="sec-stats")', html, flags=re.DOTALL)
sec_stat_match = re.search(r'<div id="sec-stats".*?(?=<div class="tab-bar"|<footer|<div id="toast"|</main>|<script)', html, flags=re.DOTALL)

sec_att_html = sec_att_match.group(0).strip() if sec_att_match else ""
sec_bir_html = sec_bir_match.group(0).strip() if sec_bir_match else ""
sec_stat_html = sec_stat_match.group(0).strip() if sec_stat_match else ""

# Remove duplicate old tab items inside sec_stat just in case
sec_stat_html = re.sub(r'<div class="tab-item".*?</div>', '', sec_stat_html, flags=re.DOTALL)

# 5. Build full HTML
final_html = f'''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>회정교회 출석체크</title>
  <style>
{css}
  </style>
</head>
<body>

  <!-- 스플릿 형태 로그인 화면 -->
  <div id="login-wrapper">
    <div class="login-box">
      <div class="login-left">
        <div class="login-left-bg"></div>
        <div class="login-left-content">
          <span class="badge">CHURCH SERVICE</span>
          <h2 id="login-title" style="margin-top:20px; font-weight:700; line-height:1.4;"></h2>
          <p style="margin-top:10px; font-size:14px; opacity:0.8;">학생의 선택과 기록을<br>더 안전하고 편리하게</p>
        </div>
      </div>
      <div class="login-right">
        <h3 style="margin-bottom:10px; font-size:24px; color:#1e293b; font-weight:700;">로그인</h3>
        <p style="color:#64748b; margin-bottom: 30px; font-size:14px;">본인의 이름과 정보를 입력해 주세요.</p>
        
        <div class="auth-tabs" style="margin-bottom:25px; border-bottom:1px solid #e2e8f0; display:flex;">
          <div id="tabLogin" class="auth-tab active" onclick="switchAuth('login')" style="flex:1; text-align:center; padding:12px; cursor:pointer; font-weight:bold; color:var(--color-primary); border-bottom:2px solid var(--color-primary);">로그인</div>
          <div id="tabSignup" class="auth-tab" onclick="switchAuth('signup')" style="flex:1; text-align:center; padding:12px; cursor:pointer; color:#94a3b8;">회원가입(1회)</div>
        </div>
        
        <!-- 로그인 폼 -->
        <div id="formLogin">
          <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">아이디</label>
          <input type="text" id="loginId" placeholder="예: hong123" class="auth-input" style="width:100%; padding:12px 15px; margin-bottom:15px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
          
          <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">비밀번호</label>
          <input type="password" id="loginPw" placeholder="비밀번호 입력" class="auth-input" style="width:100%; padding:12px 15px; margin-bottom:25px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
          
          <button id="loginBtn" class="auth-btn" onclick="doLogin()" style="width:100%; padding:14px; background:var(--color-primary); color:white; border:none; border-radius:8px; font-weight:bold; font-size:15px; cursor:pointer;">확인하기</button>
          <div id="loginError" class="auth-error" style="color:#ef4444; font-size:13px; margin-top:15px; text-align:center;"></div>
        </div>
        
        <!-- 회원가입 폼 -->
        <div id="formSignup" style="display:none;">
          <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">이름 (실명)</label>
          <input type="text" id="regName" placeholder="예: 홍길동" class="auth-input" style="width:100%; padding:10px 15px; margin-bottom:10px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
          <label style="display:block; font-size:12px; font-weight:bold; margin-bottom:5px; color:#475569;">사용할 아이디</label>
          <input type="text" id="regId" placeholder="예: hong123" class="auth-input" style="width:100%; padding:10px 15px; margin-bottom:10px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box;">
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
  </div>

  <div id="app-container">
    <!-- Mobile Header -->
    <header id="mobile-header" class="mobile-only">
      <h2>회정교회 출석체크</h2>
      <button onclick="doLogout()" class="logout-btn">로그아웃</button>
    </header>

    <div id="layout-wrapper">
      <!-- Sidebar / Topbar -->
      <nav class="sidebar">
        <div class="sidebar-brand pc-only">
          <h2>회정교회<br>출석체크 시스템</h2>
        </div>
        
        <div class="menu-items">
          <div class="tab-item active" onclick="switchTab('attendance', this)">📅 출석 체크</div>
          <div class="tab-item" onclick="switchTab('birthday', this)">🎂 생일 관리</div>
          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
        </div>
        
        <div class="sidebar-footer pc-only">
          <button onclick="doLogout()" class="logout-btn">로그아웃</button>
        </div>
      </nav>
      
      <main id="main-content">
{sec_att_html}
{sec_bir_html}
{sec_stat_html}
        <footer id="main-footer">
          <div>만든이 회정교회 안수집사 조용희</div>
          <div class="footer-links">
            <a href="#" onclick="alert('준비 중입니다.')">이용약관</a> | 
            <a href="#" onclick="alert('준비 중입니다.')">개인정보 처리방침</a>
          </div>
        </footer>
      </main>
    </div>

  </div>

  <div id="toast"></div>
  <div id="detailToast"><span class="close-toast" onclick="document.getElementById('detailToast').classList.remove('show')">&times;</span><div id="detailToastContent"></div></div>

  <!-- 외부 라이브러리 -->
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/korean-lunar-calendar/dist/korean-lunar-calendar.min.js"></script>

{js_code}

</body>
</html>
'''

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(final_html)
