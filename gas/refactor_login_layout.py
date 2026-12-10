import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Clean up old #login-wrapper inline styles
# Replace:
# <div id="login-wrapper" style="position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: #f8fafc; display: flex; flex-direction: column; align-items: center; justify-content: center; z-index: 1000; overflow-y: auto; box-sizing: border-box;">
old_wrapper_style = r'style="position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: #f8fafc; display: flex; flex-direction: column; align-items: center; justify-content: center; z-index: 1000; overflow-y: auto; box-sizing: border-box;"'
new_wrapper_style = 'style="position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: #f8fafc; display: flex; flex-direction: column; z-index: 1000; overflow-y: auto; box-sizing: border-box;"'
text = re.sub(old_wrapper_style, new_wrapper_style, text)

# 2. Add flex: 1 container around .login-box
text = text.replace('<div class="login-box"', '<div style="flex: 1; display: flex; align-items: center; justify-content: center; padding: 20px 0;">\n    <div class="login-box"')

# 3. Remove margin: auto from .login-box
text = text.replace('overflow: hidden; margin: auto; flex-shrink: 0;"', 'overflow: hidden; flex-shrink: 0;"')

# 4. Close the flex: 1 container just before #login-footer
text = text.replace('<div id="login-footer">', '</div>\n    <div id="login-footer">')

# 5. Remove the old #login-footer CSS completely
css_to_remove = r'#login-footer \{\s*width: 100%; text-align: center !important; color: #64748b; font-size: 13px; z-index: 10; padding-bottom: 20px;\s*\}\s*@media \(min-width: 769px\) \{\s*#login-footer \{ \s*position: absolute !important; \s*bottom: 20px !important; \s*left: 50% !important; \s*transform: translateX\(-50%\) !important; \s*width: 100% !important;\s*\}\s*\}\s*@media \(max-width: 768px\) \{\s*#login-footer \{ position: relative; margin-top: 20px; flex-shrink: 0; \}\s*\}'
text = re.sub(css_to_remove, '', text, flags=re.DOTALL)

# Also remove the literal \n \n that might be there
text = text.replace('\\n  \n', '')

# 6. Apply simple CSS to #login-footer inline (or via CSS)
text = text.replace('<div id="login-footer">', '<div id="login-footer" style="padding: 20px; text-align: center; color: #64748b; font-size: 13px; flex-shrink: 0; width: 100%; box-sizing: border-box;">')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
