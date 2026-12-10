import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
    idx = text.find('id="layout-wrapper"')
    print(text[idx-200:idx+800].encode('ascii', 'ignore').decode('ascii'))
