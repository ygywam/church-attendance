import codecs
import re

with codecs.open('Code.gs', 'r', 'utf-8') as f:
    text = f.read()

# Append getNotice and saveNotice to Code.gs
notice_code = '''
function getNotice() {
  var props = PropertiesService.getScriptProperties();
  var notice = props.getProperty("church_notice");
  return notice || "공지사항이 없습니다.";
}

function saveNotice(text) {
  var props = PropertiesService.getScriptProperties();
  props.setProperty("church_notice", text);
  return { success: true, message: "공지사항이 저장되었습니다." };
}
'''
if 'function getNotice' not in text:
    text += '\n' + notice_code

with codecs.open('Code.gs', 'w', 'utf-8') as f:
    f.write(text)
