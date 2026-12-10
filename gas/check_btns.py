import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

print("doLogin:", 'onclick="doLogin()"' in html)
print("doSignup:", 'onclick="doSignup()"' in html)
print("switchAuth:", 'onclick="switchAuth' in html)
