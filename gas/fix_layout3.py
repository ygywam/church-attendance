import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

app_container_pattern = r'<div id="app-container">.*?<div id="toast">'

new_css = '''
    /* 새 레이아웃 스타일 */
    #app-container {
      display: none; 
      min-height: 100vh;
      flex-direction: column;
      background: var(--color-bg);
      position: relative;
      z-index: 20;
    }
    
    .pc-only { display: none !important; }
    .mobile-only { display: flex; }
    
    .logout-btn { padding: 6px 12px; font-size: 14px; width:auto; border-radius: 5px; background: #ef4444; color:white; border:none; cursor:pointer; }
    
    #mobile-header {
      justify-content: space-between; align-items: center;
      padding: 15px 20px; background: white; border-bottom: 1px solid #ddd;
      position: sticky; top: 0; z-index: 100; box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    #mobile-header h2 { margin: 0; font-size: 18px; color: var(--color-primary); font-family: var(--font-heading); }
    
    #layout-wrapper { display: flex; flex-direction: column; flex: 1; }
    
    .sidebar { background: white; border-bottom: 1px solid #ddd; position: sticky; top: 62px; z-index: 90; }
    .sidebar-brand { padding: 0 20px 30px; text-align: left; }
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
      
      #layout-wrapper { flex-direction: row; }
      
      .sidebar {
        flex-direction: column; width: 200px; min-width: 200px; height: 100vh;
        position: sticky; top: 0; border-bottom: none; border-right: 1px solid #ddd;
        display: flex; padding-top: 30px; box-shadow: 2px 0 10px rgba(0,0,0,0.03);
      }
      .menu-items { flex-direction: column; overflow-x: visible; flex: 1; }
      .tab-item { text-align: left; padding: 15px 25px; border-bottom: none; border-left: 4px solid transparent; font-size: 16px; }
      .tab-item.active { border-bottom: none; border-left: 4px solid var(--color-primary); background: var(--color-surface); }
      
      .sidebar-footer { padding: 20px; margin-top: auto; border-top: 1px solid #eee; }
      .sidebar-footer .logout-btn { width: 100%; padding: 10px; }
      
      #main-footer { flex-direction: row; justify-content: space-between; }
    }
'''

start_idx = html.find('<div id="sec-attendance"')
end_idx = html.find('</main>')

if start_idx != -1 and end_idx != -1:
    sections_html = html[start_idx:end_idx].strip()
    
    # ensure no duplicate sec-stats
    if sections_html.count('<div id="sec-stats"') > 1:
        first_stats = sections_html.find('<div id="sec-stats"')
        second_stats = sections_html.find('<div id="sec-stats"', first_stats + 1)
        sections_html = sections_html[:second_stats]
else:
    print("Could not find sections.")
    exit(1)

new_app_layout = f'''<div id="app-container">
  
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
        <div class="tab-item active" onclick="switchTab('attendance', this)">출석</div>
        <div class="tab-item" onclick="switchTab('birthday', this)">생일</div>
        <div class="tab-item" onclick="switchTab('stats', this)">통계</div>
      </div>
      
      <div class="sidebar-footer pc-only">
        <button onclick="doLogout()" class="logout-btn">로그아웃</button>
      </div>
    </nav>
    
    <main id="main-content">
{sections_html}
    </main>
  </div>

  <footer id="main-footer">
    <div>만든이 회정교회 안수집사 조용희</div>
    <div class="footer-links">
      <a href="#" onclick="alert('준비 중입니다.')">이용약관</a> | 
      <a href="#" onclick="alert('준비 중입니다.')">개인정보 처리방침</a>
    </div>
  </footer>

  <div id="toast">'''

html = re.sub(app_container_pattern, new_app_layout, html, flags=re.DOTALL)

# Add typing effect logic to JS and HTML
login_h2_pattern = r'<h2 style="text-align:center; color:var\(--color-primary\); margin-bottom:20px;">회정교회 출석체크</h2>'
new_login_h2 = '<h2 id="login-title" style="text-align:center; color:var(--color-primary); margin-bottom:20px; font-family:var(--font-heading); min-height:28px;"></h2>'
html = re.sub(login_h2_pattern, new_login_h2, html)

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

if "const textToType" not in html:
    html = html.replace('function switchAuth(type) {', js_typing + '\n    function switchAuth(type) {')

check_login_pattern = r'document\.getElementById\(\'login-wrapper\'\)\.style\.display = \'block\';\s*document\.getElementById\(\'app-container\'\)\.style\.display = \'none\';'
new_check_login = '''document.getElementById('login-wrapper').style.display = 'block';
        document.getElementById('app-container').style.display = 'none';
        
        // Typing effect reset and start
        clearTimeout(typeTimer);
        document.getElementById('login-title').innerHTML = "";
        typeIdx = 0;
        typeEffect();'''

html = re.sub(check_login_pattern, new_check_login, html, count=1)

# Ensure CSS block replacement goes well
css_replace_pattern = r'/\* 새 레이아웃 스타일 \*/.*?@media \(min-width: 768px\) \{.*?\}\s*\}'
if re.search(css_replace_pattern, html, flags=re.DOTALL):
    html = re.sub(css_replace_pattern, new_css, html, flags=re.DOTALL)
else:
    html = html.replace('</style>', new_css + '\n  </style>')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
