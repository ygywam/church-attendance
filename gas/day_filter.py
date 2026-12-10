import codecs
import re

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# Replace getMeetingsForGroup
new_get_meetings = '''
    function getMeetingsForGroup(grp, dayOfWeek) {
      if (!globalData || !globalData.config) return []; 
      const c = globalData.config;
      
      if (dayOfWeek === 3) return c.wednesday || ["수요예배"];
      if (dayOfWeek === 5) return c.friday || ["금요철야"];
      if (dayOfWeek === 0) {
        if (grp === "주일학교") return c.kids;
        if (grp === "중고등부") return c.youth;
        if (grp === "청년부") return c.young;
        return c.adult;
      }
      return [];
    }
'''

text = re.sub(r'function getMeetingsForGroup\(grp\) \{.*?return c\.adult;\s*\}', new_get_meetings.strip(), text, flags=re.DOTALL)

# Update renderTable to pass dayOfWeek
# Find: const dateVal = document.getElementById("attDate").value;
# And extract date object, getDay().
# Actually, we need dayOfWeek early in renderTable to determine targetMeetings.

render_table_update = '''
      const dateVal = document.getElementById("attDate").value;
      const dayOfWeek = new Date(dateVal).getDay();

      // Determine which meetings to show columns for
      let targetMeetings = [];
      if (grp !== "전체 보기" && grp !== "") {
        targetMeetings = getMeetingsForGroup(grp, dayOfWeek);
      } else {
        targetMeetings = getMeetingsForGroup("adult", dayOfWeek);
      }
      
      if (targetMeetings.length === 0) {
        container.innerHTML = "<p style='text-align:center; margin-top:20px; color:#64748b;'>해당 날짜에는 예정된 예배 모임이 없습니다.</p>";
        document.getElementById("targetMeetingsInfo").innerHTML = "";
        return;
      }
'''

# Find the block where targetMeetings is determined
old_target_meetings = '''      // Determine which meetings to show columns for
      let targetMeetings = [];
      if (grp !== "전체 보기" && grp !== "") {
        targetMeetings = getMeetingsForGroup(grp);
      } else {
        // For 전체 보기, just show a generic "출석" or all possible meetings.
        // Let's just show 주일 1부, 주일 2부, 주일 오후, 소그룹 모임 as default
        targetMeetings = getMeetingsForGroup("adult");
      }'''

text = text.replace(old_target_meetings, render_table_update.strip())

# Update submitAttendance to also use dayOfWeek
old_submit_meetings = '''      let targetMeetings = [];
      if (grp !== "전체 보기" && grp !== "") {
        targetMeetings = getMeetingsForGroup(grp);
      } else {
        targetMeetings = getMeetingsForGroup("adult");
      }'''

new_submit_meetings = '''      const dayOfWeek = new Date(dateVal).getDay();
      let targetMeetings = [];
      if (grp !== "전체 보기" && grp !== "") {
        targetMeetings = getMeetingsForGroup(grp, dayOfWeek);
      } else {
        targetMeetings = getMeetingsForGroup("adult", dayOfWeek);
      }'''

text = text.replace(old_submit_meetings, new_submit_meetings)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
