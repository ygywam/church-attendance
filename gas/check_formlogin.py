import codecs
import re
with codecs.open('index.html', 'r', 'utf-8') as f: text = f.read()
m = re.search(r'<div id="formLogin".*?</button>', text, flags=re.DOTALL)
if m: print(m.group(0))
