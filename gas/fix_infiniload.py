import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Fix dateVal in renderTable
def fix_rendertable(match):
    body = match.group(0)
    # Add const dateVal = document.getElementById("attDate").value; at the beginning
    if 'const dateVal =' not in body:
        body = body.replace('const container = document.getElementById("tableContainer");',
                            'const container = document.getElementById("tableContainer");\n      const dateVal = document.getElementById("attDate").value;')
    return body

text = re.sub(r'function renderTable\(\) \{.*?\}\s*function', lambda m: fix_rendertable(m) + '\n    function', text, flags=re.DOTALL)

# Fix switchTab
text = text.replace("tabId === 'birthday'", "tabId === 'home'")

# Add renderBirthdays() to fetchData()
fetch_data_target = '''        .withSuccessHandler(function(res) {
          globalData = res;
          updateGroupSelect();
          renderTable();'''
fetch_data_replacement = '''        .withSuccessHandler(function(res) {
          globalData = res;
          updateGroupSelect();
          renderTable();
          renderBirthdays();'''
text = text.replace(fetch_data_target, fetch_data_replacement)


with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
