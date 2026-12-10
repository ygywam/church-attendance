import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
    idx = text.find("el.classList.add('active');")
    print(text[idx-100:idx+100].encode('ascii', 'ignore').decode('ascii'))
