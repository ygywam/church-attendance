import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

target = 'let html = \'<div style="overflow-x: auto;"><table style="width:100%; border-collapse: collapse; min-width: 400px;">\';'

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

idx1 = text.find('function renderTable')
idx2 = text.find(target, idx1)

if idx2 != -1:
    text = text[:idx2] + sort_logic + text[idx2:]
    print("SUCCESS: SORT INJECTED")
else:
    print("FAILED TO FIND TARGET STRING")

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
