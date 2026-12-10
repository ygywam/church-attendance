import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
idx = text.find('id="grpSelect"')
with codecs.open('dump.txt', 'w', 'utf-8') as f:
    f.write(text[max(0, idx-400):idx+400])
