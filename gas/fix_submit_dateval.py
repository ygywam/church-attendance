import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

text = text.replace('function submitAttendance() {\n      \n      const grp', 'function submitAttendance() {\n      const dateVal = document.getElementById("attDate").value;\n      const grp')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
