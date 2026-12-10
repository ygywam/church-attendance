with open('index.html', 'r', encoding='utf-8') as f:
    html = f.read()

idx = html.find('id="mobile-header"')
with open('debug.txt', 'w', encoding='utf-8') as f:
    f.write(html[idx:idx+1000])
