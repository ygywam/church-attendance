import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

idx1 = text.find('<header id="mobile-header" class="mobile-only">')
idx2 = text.find('</nav>', idx1)

if idx1 != -1 and idx2 != -1:
    new_header = '''<header id="mobile-header" class="mobile-only" style="position: sticky; top: 0; z-index: 1000; display:flex; justify-content:space-between; align-items:center; background:white; padding:10px 15px; border-bottom:1px solid #e2e8f0; width:100%; box-sizing:border-box;">
      <div style="display:flex; flex-direction:column; min-width:max-content;">
        <h2 style="margin:0; font-size:16px; color:var(--color-primary);">회정교회 출석체크</h2>
        <div id="currentUserDisplayMobile" style="font-family:var(--font-accent); font-size:12px; color:#64748b; margin-top:2px;"></div>
      </div>
      
      <div style="display:flex; flex-direction:column; gap:6px; align-items:center; flex:1; margin:0 5px;">
        <div style="display:flex; gap:15px; justify-content:center;">
          <div onclick="switchTab('home', null); showToast('홈 메뉴입니다.');" style="font-size:18px; cursor:pointer;">🏠</div>
          <div onclick="switchTab('attendance', null); showToast('출석 체크 메뉴입니다.');" style="font-size:18px; cursor:pointer;">🗓️</div>
          <div onclick="switchTab('prayer', null); showToast('기도 제목 메뉴입니다.');" style="font-size:18px; cursor:pointer;">🙏</div>
          <div onclick="switchTab('report', null); showToast('사역 보고 메뉴입니다.');" style="font-size:18px; cursor:pointer;">📋</div>
        </div>
        <div style="display:flex; gap:15px; justify-content:center;">
          <div onclick="switchTab('members', null); showToast('명단 관리 메뉴입니다.');" style="font-size:18px; cursor:pointer;">👥</div>
          <div onclick="switchTab('stats', null); showToast('통계 대시보드 메뉴입니다.');" style="font-size:18px; cursor:pointer;">📊</div>
          <div onclick="switchTab('manual', null); showToast('사용설명서 메뉴입니다.');" style="font-size:18px; cursor:pointer;">📖</div>
          <div onclick="switchTab('devlog', null); showToast('개발 로그 메뉴입니다.');" style="font-size:18px; cursor:pointer;">⚙️</div>
        </div>
      </div>

      <button onclick="doLogout()" class="logout-btn" style="padding:6px 10px; font-size:12px; flex-shrink:0; margin:0;">로그아웃</button>
    </header>'''
    
    text = text[:idx1] + new_header + text[idx2+6:]
    print("REPLACED HEADER")
else:
    print("HEADER OR NAV NOT FOUND")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
