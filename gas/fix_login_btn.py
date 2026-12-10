import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

text = re.sub(
    r'<button id="loginBtn"[^>]*disabled="".*?>.*?</button>',
    '<button id="loginBtn" class="auth-btn" onclick="doLogin()" style="width:100%; padding:14px; background:var(--color-primary); color:white; border:none; border-radius:8px; font-weight:bold; font-size:15px; cursor:pointer;">확인</button>',
    text
)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
