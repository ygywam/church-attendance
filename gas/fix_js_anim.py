import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

js_old = '''    function initFadeAnimations() {
      document.querySelectorAll('.fade-card').forEach((c, index) => {
        c.classList.remove('visible');
        c.style.opacity = '0';
        // Add a small stagger delay based on index
        setTimeout(() => {
          c.classList.add('visible');
        }, 50 + (index * 150));
      });
    }'''

js_new = '''    function initFadeAnimations() {
      document.querySelectorAll('.fade-card').forEach((c, index) => {
        c.classList.remove('visible');
        c.style.animation = 'none'; // reset any stuck animation state
        // force reflow
        void c.offsetWidth;
        
        // Add a small stagger delay based on index
        setTimeout(() => {
          c.style.animation = ''; // remove inline animation none
          c.classList.add('visible');
        }, 50 + (index * 150));
      });
    }'''

if js_old in text:
    text = text.replace(js_old, js_new)
    print("JS ANIMATION FIXED")
else:
    print("JS OLD NOT FOUND")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
