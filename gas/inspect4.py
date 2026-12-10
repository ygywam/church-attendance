import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

idx = html.find('<div id="sec-stats"')
if idx != -1:
    print(html[idx:idx+2500].encode('ascii', 'ignore').decode('ascii'))
