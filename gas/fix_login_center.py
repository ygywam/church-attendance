import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Fix #login-wrapper to remove padding so it's a pure 100vh container
wrapper_old = 'padding: 20px 0; box-sizing: border-box;"'
wrapper_new = 'box-sizing: border-box;"'
text = text.replace(wrapper_old, wrapper_new)

# 2. Fix login-box to ensure it uses margin: auto for flex centering fallback, or just relies on justify-content: center
# Let's add margin: auto back since it handles overflow better in some browsers
text = text.replace('overflow: hidden; flex-shrink: 0;"', 'overflow: hidden; margin: auto; flex-shrink: 0;"')

# 3. Fix #login-footer
# Let's completely rewrite the #login-footer CSS
old_footer_css = '''    #login-footer {
      width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10; padding-bottom: 20px;
    }
    @media (min-width: 769px) {
      #login-footer { position: absolute; bottom: 0px; left: 0; right: 0; }
    }
    @media (max-width: 768px) {
      #login-footer { position: relative; margin-top: 20px; flex-shrink: 0; }
    }'''

new_footer_css = '''    #login-footer {
      width: 100%; text-align: center !important; color: #64748b; font-size: 13px; z-index: 10; padding-bottom: 20px;
    }
    @media (min-width: 769px) {
      #login-footer { 
        position: absolute !important; 
        bottom: 20px !important; 
        left: 50% !important; 
        transform: translateX(-50%) !important; 
        width: 100% !important;
      }
    }
    @media (max-width: 768px) {
      #login-footer { position: relative; margin-top: 20px; flex-shrink: 0; }
    }'''

text = text.replace(old_footer_css, new_footer_css)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
