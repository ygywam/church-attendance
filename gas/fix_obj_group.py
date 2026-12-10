import codecs
import re

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

# Replace direct property access: obj["소그룹"] to obj["담당소그룹"]
text = re.sub(r'obj\["소그룹"\]', 'obj["담당소그룹"]', text)

# Just in case there are others like r["소그룹"]
text = re.sub(r'\["소그룹"\]', '["담당소그룹"]', text)

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
