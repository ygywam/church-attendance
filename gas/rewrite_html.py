import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. Extract CSS
css_match = re.search(r'<style>(.*?)</style>', html, flags=re.DOTALL)
if css_match:
    css = css_match.group(1)
else:
    print("CSS not found")

# Fix sidebar CSS for floating look & fix tab-item flex
css = re.sub(r'\.tab-item\s*\{.*?\}', '.tab-item { padding: 12px 10px; text-align: center; white-space: nowrap; cursor: pointer; color: #94a3b8; font-weight: bold; font-size: 15px; transition: 0.2s; border-bottom: 3px solid transparent; }', css)

pc_css_update = '''
    @media (min-width: 768px) {
      .pc-only { display: block !important; }
      .pc-only-flex { display: flex !important; }
      .mobile-only { display: none !important; }
      
      #layout-wrapper { flex-direction: row; gap: 20px; padding: 20px; max-width: 1200px; margin: 0 auto; }
      
      .sidebar {
        flex-direction: column; width: 220px; min-width: 220px; 
        height: calc(100vh - 40px);
        position: sticky; top: 20px; 
        border-bottom: none; border-right: none;
        display: flex; padding-top: 30px; 
        box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        border-radius: 16px;
      }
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

css = re.sub(r'@media \(min-width: 768px\) \{.*?\}\s*\}', pc_css_update, css, flags=re.DOTALL)

# 2. Extract sections
sec_att = re.search(r'<div id="sec-attendance".*?(?=<div id="sec-birthday")', html, flags=re.DOTALL)
sec_bir = re.search(r'<div id="sec-birthday".*?(?=<div id="sec-stats")', html, flags=re.DOTALL)
sec_stat = re.search(r'<div id="sec-stats".*?(?=<div class="tab-item"|<footer|<div id="toast"|</main>)', html, flags=re.DOTALL)

if not (sec_att and sec_bir and sec_stat):
    print("Sections missing!")
    
sec_att_html = sec_att.group(0).strip() if sec_att else ""
sec_bir_html = sec_bir.group(0).strip() if sec_bir else ""
sec_stat_html = sec_stat.group(0).strip() if sec_stat else ""

# Ensure no duplicate old tab items inside sec_stat
sec_stat_html = re.sub(r'<div class="tab-item".*?</div>', '', sec_stat_html, flags=re.DOTALL)
sec_stat_html = re.sub(r'<!--\s*하단 탭 바\s*-->', '', sec_stat_html, flags=re.DOTALL)

# 3. Extract JS
js_match = re.search(r'<script>\s*let globalData.*?</script>', html, flags=re.DOTALL)
if not js_match:
    print("JS missing!")
js_code = js_match.group(0)

# Build clean HTML
clean_html = f'''<!DOCTYPE html>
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

  <!-- 로그인 화면 -->
  <div id="login-wrapper">
    <div class="login-bg"></div>
    <div class="login-box">
      <h2 id="login-title" style="text-align:center; color:var(--color-primary); margin-bottom:20px; font-family:var(--font-heading); min-height:28px;"></h2>
      
      <div class="auth-tabs">
        <div id="tabLogin" class="auth-tab active" onclick="switchAuth('login')">로그인</div>
        <div id="tabSignup" class="auth-tab" onclick="switchAuth('signup')">회원가입(1회)</div>
      </div>
      
      <!-- 로그인 폼 -->
      <div id="formLogin">
        <label>아이디</label>
        <input type="text" id="loginId" placeholder="이름 입력 (예: 홍길동)" class="auth-input">
        <label>비밀번호</label>
        <input type="password" id="loginPw" placeholder="비밀번호 입력" class="auth-input">
        <button id="loginBtn" class="auth-btn" onclick="doLogin()">로그인</button>
        <div id="loginError" class="auth-error"></div>
      </div>
      
      <!-- 회원가입 폼 -->
      <div id="formSignup" style="display:none;">
        <label>이름 (실명)</label>
        <input type="text" id="regName" placeholder="예: 홍길동" class="auth-input">
        <label>사용할 아이디</label>
        <input type="text" id="regId" placeholder="예: hong123" class="auth-input">
        <label>비밀번호</label>
        <input type="password" id="regPw" placeholder="비밀번호" class="auth-input">
        <label>비밀번호 확인</label>
        <input type="password" id="regPwChk" placeholder="비밀번호 재입력" class="auth-input">
        <button id="signupBtn" class="auth-btn" onclick="doSignup()">가입하기</button>
        <div id="signupError" class="auth-error"></div>
        <p style="font-size:12px; color:#666; margin-top:10px;">* 명단에 등록된 이름이어야 가입 승인(자동)이 이루어집니다.</p>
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
    f.write(clean_html)
