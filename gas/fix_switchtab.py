import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

switch_old = '''      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      document.querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
      document.getElementById('sec-' + tabId).classList.add('active');'''

switch_new = '''      document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
      document.querySelectorAll('.tab-item').forEach(t => t.classList.remove('active'));
      document.getElementById('sec-' + tabId).classList.add('active');
      
      if (tabId === 'manual' || tabId === 'devlog') {
        initFadeAnimations();
      }'''

if switch_old in text:
    text = text.replace(switch_old, switch_new)
    with codecs.open('index.html', 'w', 'utf-8') as f:
        f.write(text)
    print("SWITCH TAB FIXED")
else:
    print("SWITCH OLD NOT FOUND")
