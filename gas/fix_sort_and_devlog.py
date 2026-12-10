import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Update sort logic in renderTable
idx1 = text.find('let html = \'<div style="overflow-x: auto;"><table style="width:100%; border-collapse: collapse; min-width: 400px;">\';')
if idx1 != -1:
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
    text = text[:idx1] + sort_logic + text[idx1:]

# 2. Add exact text back for Manual and Devlog
devlog_text_old = '''<h3 style="margin:0 0 10px 0; font-size:18px; color:#475569;">v3.7 - 버그 수정 및 안정화</h3>
          <p style="font-size:15px; color:#333; line-height:1.8; margin:0;">
            - 사역 보고 작성 중 새로고침 시 데이터 증발 버그 픽스<br>
            - 안전 잠금 장치 체크박스 기능 안정화
          </p>'''

devlog_text_new = '''<h3 style="margin:0 0 10px 0; font-size:18px; color:#475569;">v3.7 (2024.11) - 버그 수정 및 안정화</h3>
          <ul style="margin:0; padding-left:20px; font-size:15px; color:#333; line-height:1.8;">
            <li>사역 보고 내용 작성 중 새로고침 등 발생 시 작성중이던 텍스트 증발하는 버그 픽스</li>
            <li>출석체크 저장 버튼이 너무 쉽게 눌려 잘못 저장되는 사고 방지 위해, 안전 잠금 장치 체크박스 기능 신설 및 안정화</li>
            <li>이달의 생일자가 아무도 없을 경우, 빈칸으로 표시되는 대신 '생일자가 없습니다' 문구로 명확하게 표시되도록 개선</li>
            <li>사역 보고 UI를 조금 더 모바일 친화적으로 개선 (가로 스크롤 이슈 해결)</li>
          </ul>'''

if devlog_text_old in text:
    text = text.replace(devlog_text_old, devlog_text_new)

devlog_text_30_old = '''<h3 style="margin:0 0 10px 0; font-size:18px; color:#475569;">v3.0 - 대규모 기능 추가</h3>
          <p style="font-size:15px; color:#333; line-height:1.8; margin:0;">
            - 사역 보고 기능 및 목회자 피드백 기능 추가<br>
            - 기도 제목 누적 관리 시스템 도입<br>
            - 통계 대시보드 그래프 연동
          </p>'''

devlog_text_30_new = '''<h3 style="margin:0 0 10px 0; font-size:18px; color:#475569;">v3.0 (2024.10) - 대규모 기능 업데이트</h3>
          <ul style="margin:0; padding-left:20px; font-size:15px; color:#333; line-height:1.8;">
            <li><b>사역 보고서 기능 전면 추가:</b> 매주 소그룹 모임 후 보고서를 제출할 수 있는 시스템 도입. (관리자는 모든 보고서를 열람 및 코멘트 작성 가능, 소그룹장은 본인 보고서 관리)</li>
            <li><b>기도 제목 누적 관리:</b> 기존 구글 폼으로 받던 기도 제목을 앱 내부로 편입. 개별 멤버의 기도 제목을 누적해서 기록하고 조회 가능.</li>
            <li><b>통계 대시보드 고도화:</b> 주차별/월별 출석 현황을 직관적인 꺾은선/막대 그래프로 시각화.</li>
            <li>명단 관리 기능 강화 및 가족 단위 데이터 연동 추가.</li>
          </ul>'''

if devlog_text_30_old in text:
    text = text.replace(devlog_text_30_old, devlog_text_30_new)

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
