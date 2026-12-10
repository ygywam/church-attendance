import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

robust_update = '''function updateGroupSelect() {
      try {
        if (!globalData || !globalData.groups) return;
        
        const selects = [
          document.getElementById('grpSelect'),
          document.getElementById('grpSelectStats')
        ];
        
        let allowedGroups = [];
        let userGrps = (currentUser && currentUser.groups) ? currentUser.groups : [];
        if (typeof userGrps === 'string') userGrps = userGrps.split(',').map(s=>s.trim());
        
        if (!currentUser || currentUser.role === 'admin' || currentUser.role === 'viewer') {
          allowedGroups = ['전체 보기'].concat(globalData.groups || []);
        } else if (userGrps && userGrps.length > 0) {
          allowedGroups = (globalData.groups || []).filter(g => userGrps.includes(g));
        } else {
          allowedGroups = ['전체 보기']; // Fallback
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
      } catch(e) {
        console.error("updateGroupSelect error:", e);
      }
    }'''

html = re.sub(r'function updateGroupSelect\(\) \{.*?(?=//)', robust_update + '\n\n    ', html, flags=re.DOTALL, count=1)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
