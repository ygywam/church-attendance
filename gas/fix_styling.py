import codecs

with codecs.open('index.html', 'r', 'utf-8') as f:
    text = f.read()

# 1. Update Title padding
sidebar_title_old = '<div style="padding: 20px; text-align: center; font-weight: 800; font-size: 20px; color: var(--color-primary); border-bottom: 1px solid #e2e8f0;">'
sidebar_title_new = '<div style="padding: 35px 20px 20px 20px; text-align: center; font-weight: 800; font-size: 20px; color: var(--color-primary); border-bottom: 1px solid #e2e8f0; line-height: 1.4;">'
text = text.replace(sidebar_title_old, sidebar_title_new)
text = text.replace('⛪ 회정교회 출석체크 시스템', '⛪ 회정교회<br>출석체크 시스템')

# 2. Rename 기도제목 to 기도 제목
text = text.replace('🙏 기도제목', '🙏 기도 제목')
text = text.replace('prayerList.innerHTML = "<p style=\'text-align:center;\'>기도제목 데이터를 불러오는 중입니다...</p>";', 'prayerList.innerHTML = "<p style=\'text-align:center;\'>기도 제목 데이터를 불러오는 중입니다...</p>";')

# 3. Add Members Group Filter
members_ui_old = '''        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:15px;">
          <h3 style="margin:0; font-size:16px; color:#475569;">명단 목록</h3>
          <button onclick="openMemberModal()" style="padding:8px 12px; background:var(--color-primary); color:white; border:none; border-radius:6px; font-size:13px; font-weight:bold; cursor:pointer;">+ 새 인원 추가</button>
        </div>'''
members_ui_new = '''        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:15px; flex-wrap:wrap; gap:10px;">
          <h3 style="margin:0; font-size:16px; color:#475569;">명단 목록</h3>
          <div style="display:flex; gap:10px; align-items:center;">
            <select id="grpSelectMembers" onchange="renderMembersTab()" style="padding:8px; border:1px solid #cbd5e1; border-radius:6px; font-size:13px;"></select>
            <button onclick="openMemberModal()" style="padding:8px 12px; background:var(--color-primary); color:white; border:none; border-radius:6px; font-size:13px; font-weight:bold; cursor:pointer;">+ 새 인원 추가</button>
          </div>
        </div>'''
text = text.replace(members_ui_old, members_ui_new)

update_group_sel_old = '''        const selects = [
          document.getElementById('grpSelect'),
          document.getElementById('grpSelectStats')
        ];'''
update_group_sel_new = '''        const selects = [
          document.getElementById('grpSelect'),
          document.getElementById('grpSelectStats'),
          document.getElementById('grpSelectMembers')
        ];'''
text = text.replace(update_group_sel_old, update_group_sel_new)

render_members_old = '''    function renderMembersTab() {
      if (!globalData || !globalData.members || !currentUser) return;
      
      let target = [];
      let myGroups = currentUser.groups || [];
      if (currentUser.role === 'admin' || currentUser.role === 'viewer') {
        target = globalData.members;
      } else {
        target = globalData.members.filter(m => myGroups.includes(m["소그룹"]));
      }'''
render_members_new = '''    function renderMembersTab() {
      if (!globalData || !globalData.members || !currentUser) return;
      
      let target = [];
      let myGroups = currentUser.groups || [];
      if (typeof myGroups === 'string') myGroups = myGroups.split(',').map(s=>s.trim());
      
      let baseTarget = [];
      if (currentUser.role === 'admin' || currentUser.role === 'viewer') {
        baseTarget = globalData.members;
      } else {
        baseTarget = globalData.members.filter(m => myGroups.includes(m["소그룹"]));
      }
      
      const selGrp = document.getElementById("grpSelectMembers").value;
      if (selGrp && selGrp !== "전체 보기") {
        target = baseTarget.filter(m => m["소그룹"] === selGrp);
      } else {
        target = baseTarget;
      }'''
text = text.replace(render_members_old, render_members_new)

# 4. Add Manual Tab below Stats
menu_old = '''          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
        </div>'''
menu_new = '''          <div class="tab-item" onclick="switchTab('stats', this)">📊 통계 대시보드</div>
          <div class="tab-item" onclick="switchTab('manual', this)">📖 사용설명서</div>
        </div>'''
text = text.replace(menu_old, menu_new)

manual_section = '''
      <div id="sec-manual" class="container section">
        <h2 style="color: var(--color-primary); margin-bottom: 20px;">📖 회정교회 출석체크 시스템 사용설명서</h2>
        
        <div class="card" style="margin-bottom:15px;">
          <h3 style="margin:0 0 10px 0; font-size:16px; color:#475569;">📌 1. 출석체크 하는 법</h3>
          <ul style="margin:0; padding-left:20px; font-size:14px; color:#333; line-height:1.6;">
            <li><strong>[📝 출석체크]</strong> 메뉴를 선택합니다.</li>
            <li>상단 <strong>'정렬'</strong> 옵션에서 <strong>'출석유무순'</strong>을 선택하면 미출석자가 위로 올라와 확인하기 편합니다.</li>
            <li>출석을 완료하려면 반드시 상단의 <strong>[안전 잠금 장치 해제]</strong> 체크박스를 선택해야 <strong>[저장]</strong> 버튼이 활성화됩니다.</li>
          </ul>
        </div>
        
        <div class="card" style="margin-bottom:15px;">
          <h3 style="margin:0 0 10px 0; font-size:16px; color:#475569;">📊 2. 통계 및 보고</h3>
          <ul style="margin:0; padding-left:20px; font-size:14px; color:#333; line-height:1.6;">
            <li><strong>[📊 통계 대시보드]</strong>에서 원하는 기간의 출석 현황을 한눈에 확인할 수 있습니다.</li>
            <li><strong>[📋 사역 보고]</strong>에서 이번 주 모임 내용이나 특이사항을 기록하여 목회자에게 제출합니다.</li>
          </ul>
        </div>

        <div class="card">
          <h3 style="margin:0 0 10px 0; font-size:16px; color:#475569;">🙏 3. 기도 제목 관리</h3>
          <ul style="margin:0; padding-left:20px; font-size:14px; color:#333; line-height:1.6;">
            <li><strong>[🙏 기도 제목]</strong>에서 각 멤버별 기도 제목을 기록하고 조회할 수 있습니다.</li>
            <li>소그룹장의 경우 본인이 담당하는 그룹원의 기도 제목만 관리합니다.</li>
          </ul>
        </div>
      </div>
'''
text = text.replace('    </main>', manual_section + '\n    </main>')

with codecs.open('index.html', 'w', 'utf-8') as f:
    f.write(text)
