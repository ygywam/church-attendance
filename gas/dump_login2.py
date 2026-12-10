import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()
start = html.find('<div id="login-wrapper">')
end = html.find('<div id="layout-wrapper">')
with codecs.open('dump.txt', 'w', 'utf-8') as f:
    f.write(html[start:end])
