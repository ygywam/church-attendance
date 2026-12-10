import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Update main-footer
main_footer_old = '''<footer id="main-footer" style="background:#f1f5f9; color:#64748b; padding:15px 20px; font-size:13px; display:flex; flex-direction:row; justify-content:space-between; align-items:center; border-top:1px solid #e2e8f0; width:calc(100% - 220px); margin-left:220px; position:fixed; bottom:0; box-sizing:border-box; z-index:90;">
      <div>만든이 회정교회 안수집사 조용희</div>
      <div class="footer-links">
        <a href="#" onclick="alert('준비중입니다.')" style="color:#64748b; text-decoration:none; margin:0 10px;">이용약관</a> | 
        <a href="#" onclick="alert('준비중입니다.')" style="color:#64748b; text-decoration:none; margin:0 10px;">개인정보 처리방침</a>
      </div>
    </footer>'''

main_footer_new = '''<footer id="main-footer" style="background:#f1f5f9; color:#64748b; padding:15px 20px; font-size:13px; text-align:center; border-top:1px solid #e2e8f0; width:calc(100% - 220px); margin-left:220px; position:fixed; bottom:0; box-sizing:border-box; z-index:90;">
      만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp; 
      <a href="#" onclick="document.getElementById('termsModal').style.display='flex';" style="color:#64748b; text-decoration:none;">이용약관</a> &nbsp;|&nbsp; 
      <a href="#" onclick="document.getElementById('privacyModal').style.display='flex';" style="color:#64748b; text-decoration:none;">개인정보 처리방침</a>
    </footer>'''

if main_footer_old in text:
    text = text.replace(main_footer_old, main_footer_new)
    print("MAIN FOOTER REPLACED")
else:
    # Try finding it using partial match
    idx1 = text.find('<footer id="main-footer"')
    idx2 = text.find('</footer>', idx1)
    if idx1 != -1 and idx2 != -1:
        text = text[:idx1] + main_footer_new + text[idx2+9:]
        print("MAIN FOOTER REPLACED BY INDEX")

# 2. Update login-footer
login_footer_old = '''<div id="login-footer" style="padding: 20px; text-align: center; color: rgb(100, 116, 139); font-size: 11px; flex-shrink: 0; width: 100%; box-sizing: border-box;">
      만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp; <a href="#" onclick="alert('준비중입니다.')" style="color:#64748b; text-decoration:none;">이용약관</a> &nbsp;|&nbsp; <a href="#" onclick="alert('준비중입니다.')" style="color:#64748b; text-decoration:none;">개인정보 처리방침</a>
    </div>'''

login_footer_new = '''<div id="login-footer" style="padding: 20px; text-align: center; color: rgb(100, 116, 139); font-size: 11px; flex-shrink: 0; width: 100%; box-sizing: border-box;">
      만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp; 
      <a href="#" onclick="document.getElementById('termsModal').style.display='flex';" style="color:#64748b; text-decoration:none;">이용약관</a> &nbsp;|&nbsp; 
      <a href="#" onclick="document.getElementById('privacyModal').style.display='flex';" style="color:#64748b; text-decoration:none;">개인정보 처리방침</a>
    </div>'''

if login_footer_old in text:
    text = text.replace(login_footer_old, login_footer_new)
    print("LOGIN FOOTER REPLACED")
else:
    idx1 = text.find('<div id="login-footer"')
    idx2 = text.find('</div>', idx1)
    if idx1 != -1 and idx2 != -1:
        text = text[:idx1] + login_footer_new + text[idx2+6:]
        print("LOGIN FOOTER REPLACED BY INDEX")

# 3. Add Modals before </body>
modals_html = '''
  <!-- 이용약관 모달 -->
  <div id="termsModal" style="display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.5); z-index:3000; align-items:center; justify-content:center;">
    <div class="card" style="width:90%; max-width:500px; max-height:80vh; overflow-y:auto; position:relative; background:white; padding:25px; border-radius:8px;">
      <h3 style="margin-top:0; color:var(--color-primary); font-size:20px;">이용약관</h3>
      <div style="font-size:14px; color:#475569; line-height:1.6; margin-bottom:20px; white-space:pre-wrap;">
제1조 (목적)
본 약관은 회정교회 출석체크 시스템(이하 "시스템")이 제공하는 서비스의 이용조건 및 절차, 이용자와 시스템 간의 권리, 의무, 책임사항을 규정함을 목적으로 합니다.

제2조 (서비스의 제공)
시스템은 교회 구성원(교역자, 소그룹 리더 등)의 효율적인 출석 관리 및 사역 보고, 명단 관리를 지원하기 위해 제공됩니다.

제3조 (이용자의 의무)
1. 이용자는 부여받은 계정(비밀번호 포함)을 철저히 관리해야 합니다.
2. 시스템 내의 모든 정보(교인 명단, 기도제목, 출석 기록 등)는 교회의 사역 목적으로만 사용되어야 하며, 외부로 유출해서는 안 됩니다.
3. 타인의 개인정보를 열람, 훼손, 변경하는 행위를 금지합니다.

제4조 (권리의무의 변동)
본 약관은 시스템 업데이트 및 교회의 정책에 따라 변경될 수 있으며, 변경 사항은 시스템 내 공지사항을 통해 안내됩니다.
      </div>
      <div style="text-align:right;">
        <button onclick="document.getElementById('termsModal').style.display='none';" style="padding:8px 16px; background:#e2e8f0; color:#475569; border:none; border-radius:6px; cursor:pointer; font-weight:bold;">닫기</button>
      </div>
    </div>
  </div>

  <!-- 개인정보처리방침 모달 -->
  <div id="privacyModal" style="display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.5); z-index:3000; align-items:center; justify-content:center;">
    <div class="card" style="width:90%; max-width:500px; max-height:80vh; overflow-y:auto; position:relative; background:white; padding:25px; border-radius:8px;">
      <h3 style="margin-top:0; color:var(--color-primary); font-size:20px;">개인정보 처리방침</h3>
      <div style="font-size:14px; color:#475569; line-height:1.6; margin-bottom:20px; white-space:pre-wrap;">
회정교회 출석체크 시스템은 성도님의 개인정보를 소중하게 생각하며, 안전하게 보호하기 위해 최선을 다하고 있습니다.

1. 수집하는 개인정보 항목
- 필수항목: 이름, 생년월일, 소그룹, 직분, 성별
- 선택항목: 전화번호, 가족ID, 기도제목 등

2. 개인정보의 수집 및 이용 목적
- 교인 명단 및 출석/사역 관리
- 소그룹 편성 및 심방/목회 활동 지원
- 중보기도 제목 관리

3. 개인정보의 보유 및 이용 기간
원칙적으로 개인정보 수집 및 이용 목적이 달성된 후에는 해당 정보를 지체 없이 파기합니다. 단, 교적부 관리 등 지속적인 목회 목적을 위해 필요한 경우 보관될 수 있습니다.

4. 개인정보의 제3자 제공
시스템 내의 정보는 회정교회 사역자 및 인가된 리더 외에는 제공되지 않으며, 외부에 절대 유출되지 않도록 안전하게 구글 클라우드 환경(Google Apps Script, Sheets) 내에서 보호됩니다.
      </div>
      <div style="text-align:right;">
        <button onclick="document.getElementById('privacyModal').style.display='none';" style="padding:8px 16px; background:#e2e8f0; color:#475569; border:none; border-radius:6px; cursor:pointer; font-weight:bold;">닫기</button>
      </div>
    </div>
  </div>
'''

if 'id="termsModal"' not in text:
    text = text.replace('</body>', modals_html + '\n</body>')
    print("MODALS ADDED")
else:
    print("MODALS ALREADY EXIST")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
