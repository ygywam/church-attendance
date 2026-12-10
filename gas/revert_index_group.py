import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

text = re.sub(r'\["담당소그룹"\]', '["소그룹"]', text)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
