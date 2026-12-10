import codecs
with codecs.open('index.html', 'r', 'utf-8') as f:
    for l in f:
        if 'switchTab' in l and 'class="tab-item' in l:
            print(repr(l.strip()))
