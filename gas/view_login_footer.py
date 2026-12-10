import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()
    # Check login footer
    idx = text.find('만든이 회정교회 안수집사 조용희')
    if idx != -1:
        print(text[idx-200:idx+300].encode('ascii', 'ignore').decode('ascii'))
