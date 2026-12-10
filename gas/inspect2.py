import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(x in l for x in ['sec-', 'class="tab-bar"', 'id="toast"', '<footer', 'tab-item', '</main>']):
        l = l.encode('ascii', 'ignore').decode('ascii')
        print(f'{i+1}: {l.strip()}')
