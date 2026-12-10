import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. Update CSS
css_update = '''
    /* 새 레이아웃 스타일 */
    #app-container {
      display: none; 
      min-height: 100vh;
      flex-direction: column;
      background: var(--color-bg);
      position: relative;
      z-index: 20;
    }
    
    #main-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #ffffff;
      padding: 15px 20px;
      box-shadow: 0 2px 10px rgba(0,0,0,0.05);
      position: sticky;
      top: 0;
      z-index: 100;
    }
    
    #main-header h2 { margin: 0; font-size: 20px; color: var(--color-primary); font-family: var(--font-heading); }
    
    #layout-wrapper {
      display: flex;
      flex-direction: column;
      flex: 1;
    }
    
    .sidebar {
      background: #ffffff;
      display: flex;
      flex-direction: row;
      overflow-x: auto;
      border-bottom: 1px solid #ddd;
      position: sticky;
      top: 60px;
      z-index: 90;
    }
    
    .sidebar::-webkit-scrollbar { height: 0px; }
    
    .sidebar .tab-item {
      flex: 1;
      text-align: center;
      padding: 15px 10px;
      white-space: nowrap;
      cursor: pointer;
      color: #94a3b8;
      font-weight: bold;
      font-size: 16px;
      transition: 0.2s;
    }
    
    .sidebar .tab-item.active {
      color: var(--color-primary);
      border-bottom: 3px solid var(--color-primary);
    }
    
    #main-content {
      flex: 1;
      padding-bottom: 40px;
    }
    
    #main-footer {
      background: #f1f5f9;
      color: #64748b;
      padding: 20px;
      font-size: 13px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 10px;
      text-align: center;
      border-top: 1px solid #e2e8f0;
      margin-top: auto;
    }
    
    .footer-links a {
      color: #64748b; text-decoration: none; margin: 0 10px;
    }
    .footer-links a:hover { color: var(--color-primary); }
    
    @media (min-width: 768px) {
      #layout-wrapper {
        flex-direction: row;
      }
      .sidebar {
        flex-direction: column;
        width: 220px;
        min-width: 220px;
        height: calc(100vh - 61px);
        border-bottom: none;
        border-right: 1px solid #ddd;
        justify-content: flex-start;
      }
      .sidebar .tab-item {
        text-align: left;
        padding: 20px 25px;
        border-bottom: none;
        border-left: 4px solid transparent;
        font-size: 18px;
      }
      .sidebar .tab-item.active {
        border-bottom: none;
        border-left: 4px solid var(--color-primary);
        background: var(--color-surface);
      }
      #main-footer {
        flex-direction: row;
        justify-content: space-between;
      }
    }
'''

# Remove old tab-bar css
html = re.sub(r'/\* 하단 메뉴 탭바.*?\*/\s*\.tab-bar \{.*?\s*\}\s*\.tab-item \{.*?\s*\}\s*\.tab-item\.active \{.*?\}', '', html, flags=re.DOTALL)
html = html.replace('</style>', css_update + '\n  </style>')

# 2. Extract sections
sec_attendance = re.search(r'<div id="sec-attendance" class="container section active">.*?<!-- 생일 화면 -->', html, flags=re.DOTALL).group(0).replace('<!-- 생일 화면 -->', '')
sec_birthday = re.search(r'<div id="sec-birthday" class="container section">.*?<!-- 통계 화면 -->', html, flags=re.DOTALL).group(0).replace('<!-- 통계 화면 -->', '')
sec_stats = re.search(r'<div id="sec-stats" class="container section">.*?<!-- 하단 탭 바 -->', html, flags=re.DOTALL).group(0).replace('<!-- 하단 탭 바 -->', '')

# Remove everything inside #app-container before <div id="toast">
old_content_pattern = r'<div id="app-container" style=".*?">.*?<div id="toast">'
new_app_layout = f'''<div id="app-container">
  <header id="main-header">
    <h2>회정교회 출석체크 시스템</h2>
    <button onclick="doLogout()" style="padding: 6px 12px; font-size: 14px; width:auto; border-radius: 5px; background: #ef4444; color:white; border:none; cursor:pointer;">로그아웃</button>
  </header>

  <div id="layout-wrapper">
    <nav class="sidebar">
      <div class="tab-item active" onclick="switchTab('attendance', this)">📅 출석 체크</div>
      <div class="tab-item" onclick="switchTab('birthday', this)">🎂 생일 관리</div>
      <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
    </nav>
    
    <main id="main-content">
{sec_attendance}
<!-- 생일 화면 -->
{sec_birthday}
<!-- 통계 화면 -->
{sec_stats}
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

html = re.sub(old_content_pattern, new_app_layout, html, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
