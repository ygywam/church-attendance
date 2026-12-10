import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

btn_old = '''    <div id="tableContainer">
      <p style="text-align: center;">데이터를 불러오는 중입니다... ⏳</p>
    </div>
    <button id="saveBtn" onclick="submitAttendance()" disabled="">출석 저장하기</button>
  </div>'''

btn_new = '''    <div style="background:#f1f5f9; padding:15px; border-radius:8px; margin-bottom:15px; text-align:center;">
      <label style="font-weight:bold; color:var(--color-primary); cursor:pointer;">
        <input type="checkbox" id="attLock" onchange="toggleSaveBtn()" style="transform:scale(1.3); margin-right:8px;"> 
        안전 잠금 장치 해제 (체크해야 저장 가능)
      </label>
    </div>
    <div id="tableContainer">
      <p style="text-align: center;">데이터를 불러오는 중입니다... ⏳</p>
    </div>
    <button id="saveBtn" onclick="submitAttendance()" disabled="" style="opacity:0.5; margin-top:15px;">🔒 출석 저장하기</button>
  </div>'''

if btn_old in text:
    text = text.replace(btn_old, btn_new)
else:
    print('COULD NOT FIND btn_old EXACT MATCH')
    
    # Try finding the parts manually
    idx1 = text.find('<div id="tableContainer">')
    idx2 = text.find('</button>\n  </div>', idx1)
    if idx1 != -1 and idx2 != -1:
        text = text[:idx1] + btn_new + text[idx2 + len('</button>\n  </div>'):]
        print("REPLACED BY MANUAL INDEX")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
