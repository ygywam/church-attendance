import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Update CSS
css_old = '''@keyframes fadeInUp {
      from { opacity: 0; transform: translateY(30px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .fade-card {
      opacity: 0;
      transform: translateY(30px);
    }'''

css_new = '''@keyframes fadeInUp {
      from { opacity: 0; transform: translateY(30px); }
      to { opacity: 1; transform: translateY(0); }
    }
    .fade-card {
      opacity: 0;
      transform: translateY(30px);
    }
    .fade-card.visible {
      animation: fadeInUp 0.6s ease-out forwards;
    }'''
if css_old in text: text = text.replace(css_old, css_new)

# 2. Update JS
js_old = '''    const observer = new IntersectionObserver((entries) => {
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
    }'''

js_new = '''    function initFadeAnimations() {
      document.querySelectorAll('.fade-card').forEach((c, index) => {
        c.classList.remove('visible');
        c.style.opacity = '0';
        // Add a small stagger delay based on index
        setTimeout(() => {
          c.classList.add('visible');
        }, 50 + (index * 150));
      });
    }'''
if js_old in text: text = text.replace(js_old, js_new)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
