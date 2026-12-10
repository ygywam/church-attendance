import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
idx = text.find('id="grpSelect"')
print(text[max(0, idx-200):idx+400])
