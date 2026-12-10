import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Replace any ["소그룹"] with ["담당소그룹"]
text = re.sub(r'\["소그룹"\]', '["담당소그룹"]', text)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
