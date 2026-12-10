import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
idx1 = text.find('id="app-container"')
with codecs.open('dump.txt', 'w', 'utf-8') as f:
    f.write(text[idx1-200:idx1+1500])
