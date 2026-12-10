import codecs
import re

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

matches = re.findall(r'headers\.indexOf\("([^"]+)"\)', text)
print(matches)

# Let's fix Code.gs directly!
# The user's screenshot clearly shows "담당소그룹". If the code expects "소그룹", it must be changed to "담당소그룹".
text = text.replace('headers.indexOf("소그룹")', 'headers.indexOf("담당소그룹")')

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
