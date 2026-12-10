import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Remove unsplash URL from #main-content
css_old = '''#main-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: linear-gradient(rgba(248, 250, 252, 0.92), rgba(248, 250, 252, 0.95)), url('https://images.unsplash.com/photo-1438032005730-c779502fac39?q=80&w=2070&auto=format&fit=crop');
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
}'''

css_new = '''#main-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
}'''

text = text.replace(css_old, css_new)

# 2. Add JS to copy the base64 background from login-left-bg to main-content
js_old = '''function showApp() {
      document.getElementById('login-wrapper').style.display = 'none';'''
js_new = '''function showApp() {
      // Apply login background to main content
      const bgElem = document.querySelector('.login-left-bg');
      if (bgElem) {
        const bgImg = window.getComputedStyle(bgElem).backgroundImage;
        if (bgImg && bgImg !== 'none') {
          document.getElementById('main-content').style.backgroundImage = 'linear-gradient(rgba(248, 250, 252, 0.92), rgba(248, 250, 252, 0.95)), ' + bgImg;
        }
      }
      
      document.getElementById('login-wrapper').style.display = 'none';'''
text = text.replace(js_old, js_new)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
