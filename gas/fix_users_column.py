import codecs

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'var groupIdx = ' in l and 'sheet = ss.getSheetByName("users")' in ''.join(lines[max(0, i-20):i]):
        lines[i] = l.replace('"소그룹"', '"담당소그룹"')
        print(f"Fixed line {i}")

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.writelines(lines)
