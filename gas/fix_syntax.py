import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Remove the duplicate const dateVal = ... inside renderTable
# Let's just find and replace the second one, or all of them inside renderTable and use let or just remove the second one.

def fix_duplicate_dateval(match):
    body = match.group(0)
    # find the first occurrence
    idx1 = body.find('const dateVal = document.getElementById("attDate").value;')
    if idx1 != -1:
        # find the second occurrence
        idx2 = body.find('const dateVal = document.getElementById("attDate").value;', idx1 + 10)
        if idx2 != -1:
            # Replace the second one with nothing
            body = body[:idx2] + body[idx2 + len('const dateVal = document.getElementById("attDate").value;'):]
    return body

text = re.sub(r'function renderTable\(\) \{.*?\}', fix_duplicate_dateval, text, flags=re.DOTALL)

# Let's just use string replace since it's easier and safer
text = text.replace('const dateVal = document.getElementById("attDate").value;', 'let dateVal_temp = document.getElementById("attDate").value;', 1)
text = text.replace('const dateVal = document.getElementById("attDate").value;', '')
text = text.replace('let dateVal_temp = document.getElementById("attDate").value;', 'const dateVal = document.getElementById("attDate").value;')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
