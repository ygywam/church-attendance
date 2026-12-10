import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Replace alert( with showToast(
text = text.replace('alert(', 'showToast(')

# 2. Update switchTab
if "el.classList.add('active');" in text:
    text = text.replace("el.classList.add('active');", "if (el) el.classList.add('active');")
    print("SWITCH TAB UPDATED")
else:
    print("SWITCH TAB NOT FOUND")

# 3. Inject mobile nav
header_tag = '</header>'
mobile_nav_html = '''
    <nav id="mobile-nav" class="mobile-only" style="display:flex; overflow-x:auto; background:white; border-bottom:1px solid #e2e8f0; padding:10px 5px; justify-content:space-around; align-items:center;">
      <div onclick="switchTab('home', null); showToast('홈 메뉴입니다.');" style="font-size:22px; cursor:pointer; padding:5px;">🏠</div>
      <div onclick="switchTab('attendance', null); showToast('출석 체크 메뉴입니다.');" style="font-size:22px; cursor:pointer; padding:5px;">🗓️</div>
      <div onclick="switchTab('prayer', null); showToast('기도 제목 메뉴입니다.');" style="font-size:22px; cursor:pointer; padding:5px;">🙏</div>
      <div onclick="switchTab('report', null); showToast('사역 보고 메뉴입니다.');" style="font-size:22px; cursor:pointer; padding:5px;">📋</div>
      <div onclick="switchTab('members', null); showToast('명단 관리 메뉴입니다.');" style="font-size:22px; cursor:pointer; padding:5px;">👥</div>
      <div onclick="switchTab('stats', null); showToast('통계 대시보드 메뉴입니다.');" style="font-size:22px; cursor:pointer; padding:5px;">📊</div>
      <div onclick="switchTab('manual', null); showToast('사용설명서 메뉴입니다.');" style="font-size:22px; cursor:pointer; padding:5px;">📖</div>
      <div onclick="switchTab('devlog', null); showToast('개발 로그 메뉴입니다.');" style="font-size:22px; cursor:pointer; padding:5px;">⚙️</div>
    </nav>
'''

idx = text.find(header_tag)
if idx != -1:
    # check if already added
    if 'id="mobile-nav"' not in text:
        text = text[:idx+len(header_tag)] + mobile_nav_html + text[idx+len(header_tag):]
        print("MOBILE NAV ADDED")
    else:
        print("MOBILE NAV ALREADY EXISTS")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
