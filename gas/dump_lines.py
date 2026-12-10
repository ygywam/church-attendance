import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    lines = f.readlines()

with codecs.open('dump.txt', 'w', 'utf-8') as f:
    f.writelines(lines[890:920])
