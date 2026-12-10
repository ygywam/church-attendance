import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Add intersection observer logic back
js_observer = '''
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.animation = 'fadeInUp 0.6s ease-out forwards';
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1 });

    function initFadeAnimations() {
      document.querySelectorAll('.fade-card').forEach(c => {
        c.style.opacity = '0';
        c.style.animation = 'none';
        setTimeout(() => observer.observe(c), 10);
      });
    }
'''

text = text.replace('    let globalData = null;', js_observer + '\n    let globalData = null;')

# Call initFadeAnimations in switchTab
switch_tab_old = '''      document.getElementById('sec-' + tabId).style.display = 'block';'''
switch_tab_new = '''      document.getElementById('sec-' + tabId).style.display = 'block';
      if(tabId === 'manual' || tabId === 'devlog') {
        initFadeAnimations();
      }'''
text = text.replace(switch_tab_old, switch_tab_new)

# Update CSS to not autoplay, but wait for animation property
css_fade_old = '''@keyframes fadeInUp {
      from { opacity: 0; transform: translateY(30px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .fade-card {
      animation: fadeInUp 0.6s ease-out forwards;
    }'''

css_fade_new = '''@keyframes fadeInUp {
      from { opacity: 0; transform: translateY(30px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .fade-card {
      opacity: 0;
      transform: translateY(30px);
    }'''
text = text.replace(css_fade_old, css_fade_new)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
