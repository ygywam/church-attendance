import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Replace Attendance UI
att_regex = r'<div class="flex-col">\s*<label>소속\(그룹\) 보기</label>\s*<select id="grpSelect" onchange="renderTable\(\)"></select>\s*</div>\s*</div>'
att_new = '''<div class="flex-col">
        <label>소속(그룹) 보기</label>
        <select id="grpSelect" onchange="renderTable()"></select>
      </div>
      <div class="flex-col">
        <label>정렬 옵션</label>
        <select id="attSort" onchange="renderTable()" style="padding:10px; border:1px solid #cbd5e1; border-radius:8px;">
          <option value="출석 유무순">출석 유무순 (미출석자 상단)</option>
          <option value="이름순">이름순</option>
          <option value="가족ID순">가족ID 가족끼리(기본)</option>
        </select>
      </div>
    </div>'''
text = re.sub(att_regex, att_new, text)

# Replace tableContainer & saveBtn
btn_regex = r'<div id="tableContainer">\s*<p style="text-align: center;">데이터를 불러오는 중입니다\.\.\. ⏳</p>\s*</div>\s*<button id="saveBtn" onclick="submitAttendance\(\)" disabled="">출석 저장하기</button>'
btn_new = '''<div style="background:#f1f5f9; padding:15px; border-radius:8px; margin-bottom:15px; text-align:center;">
      <label style="font-weight:bold; color:var(--color-primary); cursor:pointer;">
        <input type="checkbox" id="attLock" onchange="toggleSaveBtn()" style="transform:scale(1.3); margin-right:8px;"> 
        안전 잠금 장치 해제 (체크해야 저장 가능)
      </label>
    </div>
    
    <div id="tableContainer">
      <p style="text-align: center;">데이터를 불러오는 중입니다... ⏳</p>
    </div>
    <button id="saveBtn" onclick="submitAttendance()" disabled="" style="opacity:0.5; margin-top:15px;">🔒 출석 저장하기</button>'''
text = re.sub(btn_regex, btn_new, text)

# Replace Members UI
mem_regex = r'<h3 style="margin:0; font-size:16px; color:#475569;">명단 목록</h3>\s*<button onclick="openMemberModal\(\)".*?</button>\s*</div>'
mem_new = '''<h3 style="margin:0; font-size:16px; color:#475569;">명단 목록</h3>
          <div style="display:flex; gap:10px; align-items:center;">
            <select id="grpSelectMembers" onchange="renderMembersTab()" style="padding:8px; border:1px solid #cbd5e1; border-radius:6px; font-size:13px;"></select>
            <button onclick="openMemberModal()" style="padding:8px 12px; background:var(--color-primary); color:white; border:none; border-radius:6px; font-size:13px; font-weight:bold; cursor:pointer;">+ 새 인원 추가</button>
          </div>
        </div>'''
text = re.sub(mem_regex, mem_new, text)

# Replace intersection observer with css animation for fade-card
css_fade_old = r'\.fade-card \{.*?\n\s*\}\n\s*\.fade-card\.visible \{.*?\n\s*\}'
css_fade_new = '''@keyframes fadeInUp {
      from { opacity: 0; transform: translateY(30px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .fade-card {
      animation: fadeInUp 0.6s ease-out forwards;
    }'''
text = re.sub(css_fade_old, css_fade_new, text, flags=re.DOTALL)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
