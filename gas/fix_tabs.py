import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Fix the menu-items list
old_menu_items = re.search(r'<div class="menu-items">.*?</div>', text, flags=re.DOTALL)
if old_menu_items:
    new_menu_items = '''<div class="menu-items">
          <div class="tab-item active" onclick="switchTab('home', this)">🏠 홈</div>
          <div class="tab-item" onclick="switchTab('attendance', this)">📅 출석 체크</div>
          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
        </div>'''
    text = text.replace(old_menu_items.group(0), new_menu_items)

# Ensure sections have correct classes
text = text.replace('id="sec-attendance" class="container section active"', 'id="sec-attendance" class="container section"')
text = text.replace('id="sec-home" class="container section"', 'id="sec-home" class="container section active"')
text = text.replace('id="sec-birthday" class="container section"', 'id="sec-home" class="container section active"')

# In switchTab, handle the active class
# (It's already handled by switchTab, we just need the default HTML to have the right active classes, which we just did)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
