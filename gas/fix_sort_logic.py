import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

idx1 = text.find('document.getElementById("targetMeetingsInfo").innerHTML = "체크 모임: " + targetMeetings.join(", ");')
if idx1 != -1:
    idx2 = text.find('let html = \'<div style="overflow-x: auto;">', idx1)
    if idx2 != -1:
        sort_logic = '''
      // Calculate attendance for sorting
      filtered.forEach(m => {
        const name = m["이름"] || m["name"];
        m._attCount = 0;
        targetMeetings.forEach(mtg => {
          if (globalData.attendance.find(a => a["이름"] === name && a["모임명"] === mtg)) {
            m._attCount++;
          }
        });
      });
      
      const sortOpt = document.getElementById("attSort");
      if (sortOpt && sortOpt.value) {
        const sv = sortOpt.value;
        if (sv === "이름순") {
          filtered.sort((a,b) => (a["이름"]||"").localeCompare(b["이름"]||""));
        } else if (sv === "출석 유무순") {
          filtered.sort((a,b) => a._attCount - b._attCount || (a["이름"]||"").localeCompare(b["이름"]||""));
        } else if (sv === "가족ID순") {
          filtered.sort((a,b) => {
            let fa = parseInt(a["가족ID"])||99999;
            let fb = parseInt(b["가족ID"])||99999;
            return fa - fb || (a["이름"]||"").localeCompare(b["이름"]||"");
          });
        }
      }
      
      '''
        text = text[:idx1 + len('document.getElementById("targetMeetingsInfo").innerHTML = "체크 모임: " + targetMeetings.join(", ");')] + sort_logic + text[idx2:]
        print('SORT REPLACED')
        with codecs.open('index.html', 'w', 'utf-8') as f:
            f.write(text)
    else:
        print('html div NOT FOUND')
else:
    print('targetMeetingsInfo NOT FOUND')
