import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

correct_updateGroupSelect = """function updateGroupSelect() {
      if (!globalData || !globalData.groups) return;
      
      const selects = [
        document.getElementById('grpSelect'),
        document.getElementById('grpSelectStats')
      ];
      
      let allowedGroups = [];
      if (!currentUser || currentUser.role === 'admin' || currentUser.role === 'viewer') {
        allowedGroups = ['전체 보기', ...(globalData.groups || [])];
      } else if (currentUser && currentUser.groups) {
        allowedGroups = (globalData.groups || []).filter(g => currentUser.groups.includes(g));
      }
      
      selects.forEach(sel => {
        if (!sel) return;
        const currentVal = sel.value;
        sel.innerHTML = '';
        allowedGroups.forEach(g => {
          sel.innerHTML += `<option value="${g}">${g}</option>`;
        });
        if (allowedGroups.includes(currentVal)) {
          sel.value = currentVal;
        } else if (allowedGroups.length > 0) {
          sel.value = allowedGroups[0];
        }
      });
    }"""

html = re.sub(r'function updateGroupSelect\(\) \{.*?\}\s*\n', correct_updateGroupSelect + '\n\n', html, flags=re.DOTALL, count=1)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
