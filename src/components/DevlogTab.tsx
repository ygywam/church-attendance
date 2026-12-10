import React from 'react';

export const DevlogTab: React.FC = () => {
  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 20 }}>🚀 개발 및 업데이트 로그</h2>
      <div
        style={{
          textAlign: 'center',
          marginBottom: 24,
          background: '#e0f2fe',
          color: '#0369a1',
          padding: 10,
          borderRadius: 8,
          fontSize: 14,
        }}
      >
        본 시스템이 발전해 온 기록입니다.
      </div>

      <div
        className="sub-card"
        style={{
          padding: 24,
          background: 'linear-gradient(to right, #f8fafc, #eff6ff)',
          borderLeft: '6px solid #2563eb',
        }}
      >
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#2563eb', textAlign: 'center' }}>
          v5.0 2026.12.09
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          Supabase + Vercel 기반 전면 업그레이드 (2027 대비)
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - Google Apps Script(GAS) 특유의 지연/버벅거림을 해결하기 위해 Supabase DB + React(Vercel)로 전면 업그레이드
          <br />
          - 기존 기능 100% 유지 + 앱 내 <b>스프레드시트형 표 편집 모드</b> 추가
          <br />
          - 초기 명단 및 연초 개편용 <b>엑셀(.xlsx/.csv) 일괄 업로드 및 내려받기</b> 추가
          <br />
          - 관리자 전용 <b>2027년 새 출발 선택 초기화</b> 기능 추가
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v4.0 2026.10.06
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          Google Apps Script 기반 전면 마이그레이션!
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - 기존 Streamlit 파이썬 앱을 Google Apps Script(HTML/JS) 기반으로 완벽하게 이전
          <br />
          - 별도의 외부 서버 없이 구글 스프레드시트와 직접 연결되어 속도 및 안정성 극대화
          <br />
          - 더 깔끔하고 직관적인 모바일 친화적 UI 개편 및 탭 애니메이션 효과 추가
          <br />
          - &apos;안전 저장 장치 체크박스&apos; 등 기존 주요 편의/보안 기능 100% 복구 및 고도화
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v3.7 2026-07-19
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          관리자 사역 보고 답변 저장 오류 수정
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - <b>버그 픽스:</b> 관리자가 사역 보고서에 답변을 저장할 때 발생하던 화면 멈춤 현상(AttributeError: time.slice 오류) 수정
          <br />
          - 정상적인 새로고침 및 UI 상태 업데이트 기능 복구
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v3.6 2026-07-05
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          데이터 전수 삭제 방지 안전 잠금장치(Safety Lock) 도입
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - <b>실수 방지:</b> 무분별한 덮어쓰기 및 터치 실수를 원천 방지하기 위해 모든 관리자/유저 삭제 버튼에 2단계 확정 팝오버(Popover) 도입
          <br />
          - <b>보안 가드:</b> 출석 저장, 명단 수정, 상세 통계 변경 시 &apos;안전 확인 체크박스&apos;를 체크해야만 최종 저장 버튼이 활성화되도록 UX 고도화
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v3.5 2026-06-05
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          정기 시스템 보완 및 안정 점검
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - 상반기 출석 누적 데이터 연동 프로세스 최적화 및 오류 복구
          <br />
          - 개발 내역 및 배포 안정성 재점검 완료
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v3.4 2026-04-23
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          시트 제목행 틀 고정 자동화
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - 데이터를 저장할 때마다 구글 시트의 1행(제목)을 자동으로 &apos;틀 고정&apos; 하도록 개선
          <br />
          - 스프레드시트에서 수동으로 정렬 시 제목이 아래로 밀리는 현상 완벽 차단
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v3.3 2026-02-18
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          시트 제목행 오류 방어막 추가
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - 구글 시트 앱 삭제/이동 시 발생하는 에러 처리 추가 및 친절한 에러 안내 적용
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v3.2 2026-01-30
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          입력창 오류 해결 (StreamlitAPIException)
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - 저장 후 폼(Form) 자동 비우기 옵션 적용으로 세션 상태 충돌 해결
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v3.1 2026-01-30
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          뷰어(Viewer) 권한 수정
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - 뷰어 계정(viewer)이 &apos;명단 관리&apos; 탭에서 전체 명단을 볼 수 있도록 권한 확대
        </p>
      </div>

      <div className="sub-card" style={{ padding: 24 }}>
        <h3 style={{ margin: '0 0 10px 0', fontSize: 18, color: '#475569', textAlign: 'center' }}>
          v3.0 2026-01-30
        </h3>
        <p style={{ fontWeight: 'bold', color: '#1e293b', margin: '0 0 10px 0' }}>
          권한 체계 개편 및 뷰어(Viewer) 모드 도입
        </p>
        <p style={{ fontSize: 15, color: '#333333', lineHeight: 1.8, margin: 0 }}>
          - 뷰어 계정 추가 및 공동 리더 프라이버시(작성자 기준 필터링) 보호 강화
        </p>
      </div>
    </div>
  );
};
