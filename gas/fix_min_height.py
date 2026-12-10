import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

# 1. Login box min-height (550px) to match signup form height
html = html.replace('.login-box" style="display: flex; flex-direction: row; width: 1000px;', '.login-box" style="display: flex; flex-direction: row; width: 1000px; min-height: 550px; height: 550px;')

# 2. login-left stretch
html = html.replace('.login-left" style="flex: 1.2; position: relative;', '.login-left" style="flex: 1.2; position: relative; height: 100%;')

# 3. Change "통계 및 보고" to "통계 대시보드"
html = html.replace('<h2>통계 및 보고</h2>', '<h2>통계 대시보드</h2>')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
