import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Replace inline style of main-footer
target_old = '<footer id="main-footer" style="background:#f1f5f9; color:#64748b; padding:15px 20px; font-size:13px; text-align:center; border-top:1px solid #e2e8f0; width:calc(100% - 220px); margin-left:220px; position:fixed; bottom:0; box-sizing:border-box; z-index:90;">'
target_new = '<footer id="main-footer" style="display:block; background:#f1f5f9; color:#64748b; padding:15px 20px; font-size:13px; text-align:center; border-top:1px solid #e2e8f0; width:calc(100% - 220px); margin-left:220px; position:fixed; bottom:0; box-sizing:border-box; z-index:90;">'

if target_old in text:
    text = text.replace(target_old, target_new)
    print("MAIN FOOTER FIXED")
else:
    # Just in case, try a regex
    text = re.sub(r'<footer id="main-footer" style="([^"]*)"', r'<footer id="main-footer" style="display:block; \1"', text)
    print("MAIN FOOTER FIXED VIA REGEX")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
