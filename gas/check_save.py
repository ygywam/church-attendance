import codecs
with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()
idx = text.find('function saveAttendanceFull')
with codecs.open('dump.txt', 'w', 'utf-8') as f:
    f.write(text[idx:idx+2500])
