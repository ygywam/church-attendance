import codecs
import re
with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

text = re.sub(r'class="login-box" style="[^"]+"', 'class="login-box" style="display: flex; flex-direction: row; width: 1000px; max-width: 95vw; height: 620px; background: white; border-radius: 12px; box-shadow: 0 10px 25px rgba(0,0,0,0.1); overflow: hidden; margin: auto; flex-shrink: 0;"', text)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
