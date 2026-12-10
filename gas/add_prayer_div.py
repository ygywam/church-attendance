import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

prayer_section = '''
      <div id="sec-prayer" class="container section">
        <h2 style="color: var(--color-primary); margin-bottom: 20px;">🙏 소그룹 기도제목</h2>
        <div class="card">
          <h3 style="margin-bottom:15px; font-size:16px; color:#475569;">✏️ 기도제목 작성</h3>
          <div style="display:flex; gap:10px; margin-bottom:10px;">
            <input type="date" id="prayerDate" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; width:150px;">
            <select id="prayerMember" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px; flex:1;">
              <option value="">대상자 선택 (소속 그룹원)</option>
            </select>
          </div>
          <textarea id="prayerContent" placeholder="기도제목을 입력하세요..." style="width:100%; height:100px; padding:10px; border:1px solid #cbd5e1; border-radius:8px; box-sizing:border-box; margin-bottom:10px; resize:vertical;"></textarea>
          <button onclick="savePrayer()" class="auth-btn" style="width:100%; padding:12px; background:var(--color-primary); color:white; border:none; border-radius:8px; font-weight:bold; font-size:15px; cursor:pointer;">저장하기</button>
        </div>
        
        <div class="card" style="margin-top:20px;">
          <h3 style="margin-bottom:15px; font-size:16px; color:#475569;">📖 우리 그룹 기도제목</h3>
          <div id="prayerList" style="display:flex; flex-direction:column; gap:10px;">
            <p style="text-align:center; color:#64748b; font-size:14px;">데이터를 불러오는 중입니다...</p>
          </div>
        </div>
      </div>
'''
text = text.replace('<div id="sec-home"', prayer_section + '\n      <div id="sec-home"')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
