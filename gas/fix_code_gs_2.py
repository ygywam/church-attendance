import codecs
import re

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

# Force replace groupIdx search
text = re.sub(r'var groupIdx = headers\.indexOf\([^)]+\);', 'var groupIdx = headers.indexOf("담당소그룹");', text)

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
