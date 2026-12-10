import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
    idx = text.find('class="menu-items"')
    print(text[idx-50:idx+800].encode('ascii', 'ignore').decode('ascii'))
