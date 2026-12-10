import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    html = f.read()

html = html.replace('placeholder="예: 홍길동"', 'placeholder="이름 입력"')
html = html.replace('placeholder="예: hong123"', 'placeholder="아이디 입력"')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(html)
