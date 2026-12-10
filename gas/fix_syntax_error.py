import codecs
with codecs.open('Code.gs', 'r', 'utf-8') as f:
    lines = f.readlines()

# Remove lines 298 and 299 (the extra '};' and '}') if they are there
# Wait, let's just find the last line that has just '}' and delete it, or delete anything after the valid saveNotice
# Let's just strip the file of trailing whitespace and then check the last chars.
text = "".join(lines)
text = text.rstrip()

# The correct end of the file should be:
# return { success: true, message: "공지사항이 저장되었습니다." };
# }
# So if it ends with '};\n}', we remove the last '}'
if text.endswith('};\n}'):
    text = text[:-1]
elif text.endswith(';\n}'):
    # if it just has an extra }
    # wait, the dump showed:
    # 297: return { success: true, message: "..." };
    # 298: };
    # 299: }
    pass

# Let's just fix the end manually using python
import re
text = re.sub(r'return \{ success: true, message: "공지사항이 저장되었습니다." \};\n\};\n\}', 'return { success: true, message: "공지사항이 저장되었습니다." };\n}', text)
text = re.sub(r'return \{ success: true, message: ".*?" \};\n\};\n\}', 'return { success: true, message: "공지사항이 저장되었습니다." };\n}', text)

# Just in case, let's just truncate anything after the correct saveNotice
idx = text.rfind('return { success: true, message: "공지사항이 저장되었습니다." };')
if idx != -1:
    text = text[:idx] + 'return { success: true, message: "공지사항이 저장되었습니다." };\n}'

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
