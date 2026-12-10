import React from 'react';

export const ManualTab: React.FC = () => {
  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 22 }}>📖 시스템 사용설명서</h2>

      <div className="sub-card" style={{ borderLeft: '6px solid #3b82f6' }}>
        <h3 style={{ fontSize: 19, marginBottom: 10 }}>📝 1. 출석체크 하는 법</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li>매주 주일, 수요일, 금요일에 <b>[📅 출석 체크]</b> 탭에서 그룹원들의 출석을 체크해 주세요.</li>
          <li>정렬 옵션(지속 출석자 우선 / 미출석자 우선 / 가나다순 / 가족ID순)을 활용하면 편리합니다.</li>
          <li>실수 방지를 위해 하단 <b>확인 체크박스</b>를 체크해야만 <b>[출석 저장하기]</b> 버튼이 활성화됩니다.</li>
        </ul>
      </div>

      <div className="sub-card" style={{ borderLeft: '6px solid #10b981' }}>
        <h3 style={{ fontSize: 19, marginBottom: 10 }}>📊 2. 통계 확인 &amp; 사역 보고</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li><b>[📊 통계 대시보드]</b>에서 월별 또는 기간별 출석 그래프를 보고, 막대를 클릭해 상세 명단을 확인할 수 있습니다.</li>
          <li>조회 결과를 <b>엑셀(.xlsx)</b> 파일로 한 번에 내려받을 수 있습니다.</li>
          <li><b>[📋 사역 보고]</b>에서 매주 보고서를 제출하고 목회자 피드백을 확인할 수 있습니다.</li>
        </ul>
      </div>

      <div className="sub-card" style={{ borderLeft: '6px solid #8b5cf6' }}>
        <h3 style={{ fontSize: 19, marginBottom: 10 }}>👥 3. 명단 관리 (표 편집 &amp; 엑셀 일괄 업로드)</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li><b>[👥 명단 관리]</b>에서 개별 추가/수정뿐 아니라 <b>[표 편집 모드]</b>를 켜서 엑셀처럼 셀을 클릭해 바로 수정하고 일괄 저장할 수 있습니다.</li>
          <li><b>[📤 엑셀 일괄 업로드]</b>로 기존 명단이나 연초 새 명단을 한 번에 등록할 수 있습니다.</li>
        </ul>
      </div>
    </div>
  );
};
