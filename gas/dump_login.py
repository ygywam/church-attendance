import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

start = html.find('<div id="login-wrapper">')
end = html.find('<!-- End login-wrapper -->')
if end == -1:
    end = html.find('<div id="layout-wrapper">')

print(html[start:end])
