import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Change login-wrapper flex-direction to column so items stack naturally
text = text.replace('<div id="login-wrapper" style="position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: #f8fafc; display: flex; align-items: center; justify-content: center; z-index: 1000; overflow-y: auto;">', 
                    '<div id="login-wrapper" style="position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background: #f8fafc; display: flex; flex-direction: column; align-items: center; justify-content: center; z-index: 1000; overflow-y: auto; padding: 20px 0; box-sizing: border-box;">')

# Change login-footer to relative positioning
text = text.replace('<div id="login-footer" style="position: absolute; bottom: 15px; left: 0; width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10;">',
                    '<div id="login-footer" style="position: relative; margin-top: 20px; width: 100%; text-align: center; color: #64748b; font-size: 13px; z-index: 10; flex-shrink: 0;">')

# Ensure login-box doesn't stretch the wrapper unnecessarily, just let margin: auto center it.
text = text.replace('.login-box" style="display: flex; flex-direction: row; width: 1000px; min-height: 550px; height: 550px;',
                    '.login-box" style="display: flex; flex-direction: row; width: 1000px; min-height: 550px; height: 550px; margin: auto; flex-shrink: 0;')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
