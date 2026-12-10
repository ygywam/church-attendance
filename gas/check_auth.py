import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

print("switchAuth in HTML:", bool(re.search(r'function switchAuth', html)))

m = re.search(r'<div id="tabSignup".*?>', html)
if m:
    print("tabSignup HTML:", m.group(0))

m2 = re.search(r'function switchAuth.*?\}', html, flags=re.DOTALL)
if m2:
    print("switchAuth JS:", m2.group(0))
