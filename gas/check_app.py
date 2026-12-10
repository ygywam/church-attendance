import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
    idx = text.find('id="app-container"')
    print(text[idx-50:idx+200].encode('ascii', 'ignore').decode('ascii'))
