import React from 'react';

export const DevlogTab: React.FC = () => {
  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 16 }}>🚀 개발 및 업데이트 로그</h2>
      <div
        style={{
          textAlign: 'center',
          marginBottom: 20,
          background: '#e0f2fe',
          color: '#0369a1',
          padding: 10,
          borderRadius: 8,
          fontSize: 14,
        }}
      >
        본 시스템이 발전해 온 기록입니다.
      </div>

      <div className="sub-card" style={{ background: '#eff6ff', borderLeft: '6px solid #2563eb' }}>
        <h3 style={{ fontSize: 18, marginBottom: 8 }}>v5.0 2027 업그레이드 (Supabase + Vercel 전환)</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li>Google Apps Script(GAS) 특유의 지연/버벅거림을 해결하기 위해 Supabase DB + React(Vercel)로 전면 업그레이드</li>
          <li>기존 기능 100% 유지 + 앱 내 <b>스프레드시트형 표 편집 모드</b> 추가</li>
          <li>초기 명단 및 연초 개편용 <b>엑셀(.xlsx/.csv) 일괄 업로드 및 내려받기</b> 추가</li>
          <li>관리자 전용 <b>2027년 새 출발 선택 초기화</b> 기능 추가</li>
        </ul>
      </div>

      <div className="sub-card">
        <h3 style={{ fontSize: 17, color: '#475569', marginBottom: 6 }}>v4.0 ~ v4.2 (2026.10 ~ 12)</h3>
        <p style={{ margin: 0, fontSize: 14, color: '#334155' }}>
          Google Apps Script 기반 운영, 음력 생일자 계산, 통계 상세 모달, 소그룹 약칭 유연 매칭, 통계 엑셀 다운로드 구축.
        </p>
      </div>
    </div>
  );
};
