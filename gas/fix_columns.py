import codecs
import re

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

# 1. Revert obj["담당소그룹"] to obj["소그룹"] for the members sheet loop
text = text.replace('obj["담당소그룹"]', 'obj["소그룹"]')

# 2. Revert headers.indexOf("담당소그룹") to headers.indexOf("소그룹")
# BUT ONLY FOR attendance_log!
# We know "users" sheet is at line 200 (approx). 
# So let's replace ALL to "소그룹", then ONLY replace the one in users to "담당소그룹"!
text = text.replace('headers.indexOf("담당소그룹")', 'headers.indexOf("소그룹")')

# Now carefully find the processLogin function and change its groupIdx
def fix_users_group(match):
    return match.group(0).replace('headers.indexOf("소그룹")', 'headers.indexOf("담당소그룹")')

text = re.sub(r'function processLogin.*?return\s*\{.*?\}', fix_users_group, text, flags=re.DOTALL)

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
