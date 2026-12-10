import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

correct_nav = '''<nav class="sidebar">
        <div class="sidebar-brand pc-only">
          <h2>⛪ 회정교회<br>출석체크 시스템</h2>
          <div id="currentUserDisplayPC" style="margin-top:15px; font-family:var(--font-accent); font-size:18px; color:var(--color-primary); background:#f1f5f9; padding:8px 12px; border-radius:8px; text-align:center;"></div>
        </div>
        
        <div class="menu-items">
          <div class="tab-item active" onclick="switchTab('home', this)">🏠 홈</div>
          <div class="tab-item" onclick="switchTab('attendance', this)">📅 출석 체크</div>
          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
        </div>
        
        <div class="sidebar-footer pc-only">
          <button onclick="doLogout()" class="logout-btn">로그아웃</button>
        </div>
      </nav>'''

# Replace from <nav class="sidebar"> up to </nav>
text = re.sub(r'<nav class="sidebar">.*?</nav>', correct_nav, text, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
