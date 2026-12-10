import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
    idx = text.find('<footer id="main-footer"')
    if idx != -1:
        print(text[idx:idx+800].encode('ascii', 'ignore').decode('ascii'))
