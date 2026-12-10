import React from 'react';
import { AppUser } from '../types';

interface ManualTabProps {
  currentUser: AppUser;
}

export const ManualTab: React.FC<ManualTabProps> = ({ currentUser }) => {
  const isAdmin = currentUser.role === 'admin';

  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 22 }}>📖 시스템 사용설명서</h2>

      <div className="sub-card" style={{ borderLeft: '6px solid #3b82f6' }}>
        <h3 style={{ fontSize: 19, marginBottom: 10 }}>🏠 1. 홈 화면 (공지사항 &amp; 이달의 생일자)</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li>로그인 후 첫 화면에서 <b>목사님 공지사항</b>과 이번 달 생일자를 한눈에 확인할 수 있습니다.</li>
          <li>달력 위 <b>◀ / ▶</b> 버튼으로 다른 달의 생일자도 미리 볼 수 있습니다.</li>
          <li>음력 생일은 해당 연도의 양력 날짜로 자동 계산되어 <b style={{ color: '#d97706' }}>음</b> 표시와 함께 나타납니다.</li>
        </ul>
      </div>

      <div className="sub-card" style={{ borderLeft: '6px solid #2563eb' }}>
        <h3 style={{ fontSize: 19, marginBottom: 10 }}>📅 2. 출석 체크 하는 법</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li>날짜를 고르면 요일에 맞춰 예배 항목(주일 1·2부·오후·소그룹, 수요예배, 금요철야 등)이 자동으로 표시됩니다.</li>
          <li><b>정렬 옵션</b>(지속 출석자 우선 / 미출석자 우선 / 이름 가나다순 / 가족ID순)을 상황에 맞게 바꿔 볼 수 있습니다.</li>
          <li>실수 방지를 위해 하단의 <b>확인 체크박스</b>를 체크해야만 <b>[💾 출석 저장하기]</b> 버튼이 활성화됩니다.</li>
        </ul>
      </div>

      <div className="sub-card" style={{ borderLeft: '6px solid #8b5cf6' }}>
        <h3 style={{ fontSize: 19, marginBottom: 10 }}>🙏 3. 소그룹 기도제목 &amp; 📋 사역 보고</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li><b>[🙏 기도 제목]</b> 탭에서 날짜·소그룹·대상자를 고르고 기도제목을 기록하면 최신순으로 누적 관리됩니다.</li>
          <li><b>[📋 사역 보고]</b> 탭에서 매주 모임 내용을 제출할 수 있으며, 본인 글의 수정·삭제(2단계 확인) 및 목회자 답변 확인이 가능합니다.</li>
        </ul>
      </div>

      <div className="sub-card" style={{ borderLeft: '6px solid #0ea5e9' }}>
        <h3 style={{ fontSize: 19, marginBottom: 10 }}>👥 4. 명단 관리 (개별 수정 / 표 편집 / 엑셀 입출력)</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li><b>[+ 새 인원 추가]</b> 및 <b>[수정]</b>에서 생년월일 6자리/8자리는 자동 정리되며, 같은 가족은 동일한 <b>가족ID</b>를 입력해 묶을 수 있습니다.</li>
          <li><b>[📝 표 편집 모드]</b>를 켜면 별도 창을 열지 않고도 엑셀처럼 표의 칸을 직접 눌러 수정한 뒤 한꺼번에 저장할 수 있습니다.</li>
          <li><b>[📥 명단 엑셀 다운]</b>으로 현재 명단을 파일로 저장하거나, <b>[📤 엑셀 일괄 업로드]</b>로 여러 명단을 한 번에 등록할 수 있습니다.</li>
        </ul>
      </div>

      <div className="sub-card" style={{ borderLeft: '6px solid #10b981' }}>
        <h3 style={{ fontSize: 19, marginBottom: 10 }}>📊 5. 통계 대시보드</h3>
        <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
          <li>상단 <b>1~12월 빠른 버튼</b> 또는 시작일·종료일·소그룹을 선택한 뒤 <b>[조회하기]</b>를 누릅니다.</li>
          <li>일자별·개인별 출석 막대 그래프를 클릭하면 <b>상세 출석 명단 및 날짜 팝업</b>이 열립니다.</li>
          <li><b>[📥 엑셀 다운로드]</b> 버튼으로 개인별 출석 요약과 일자별 상세 내역이 담긴 엑셀 파일을 내려받을 수 있습니다.</li>
        </ul>
      </div>

      {isAdmin && (
        <>
          <div
            style={{
              marginTop: 28,
              marginBottom: 16,
              padding: '12px 16px',
              background: '#fef3c7',
              border: '1px solid #fcd34d',
              borderRadius: 10,
              color: '#92400e',
              fontWeight: 700,
              fontSize: 16,
              textAlign: 'center',
            }}
          >
            👑 관리자(Admin) 전용 운영 가이드
          </div>

          <div className="sub-card" style={{ borderLeft: '6px solid #f59e0b', background: '#fffbeb' }}>
            <h3 style={{ fontSize: 19, color: '#b45309', marginBottom: 10 }}>
              📥 1. 기존 구글 시트 데이터 이관 및 전체 백업 방법
            </h3>
            <p style={{ fontSize: 14, color: '#78350f', margin: '0 0 10px 0' }}>
              💡 <b>가장 쉬운 방법:</b> 구글 시트에서 <b>파일 → 다운로드 → Microsoft Excel (.xlsx)</b>으로 파일 하나만 내려받아 그대로 올리시면 됩니다! (한글이 깨지지 않으며, 앱이 알아서 <code>members</code>·<code>attendance_log</code>·<code>prayer_log</code>·<code>reports</code>·<code>notices</code>·<code>users</code> 시트를 한 번에 찾아 읽습니다. 개별 <code>.csv</code> 파일도 대상을 골라 올릴 수 있습니다.)
            </p>
            <ol style={{ margin: 0, paddingLeft: 20, lineHeight: 1.85 }}>
              <li>
                <b>구글 시트에서 파일 내려받기</b>: 기존 구글 스프레드시트에서 <b>파일 → 다운로드 → Microsoft Excel (.xlsx)</b>을 눌러 한 파일로 저장합니다.
              </li>
              <li>
                <b>전체 시트 한꺼번에 올리기</b>: <b>[🛠️ 관리자 설정] → [📤 전체 데이터 일괄 이관 / 복원]</b>에서 내려받은 <code>.xlsx</code> 파일을 선택하면 명단·출석·기도제목·사역보고·공지·교사 건수가 자동으로 표시됩니다. 원하는 항목만 체크한 뒤 <b>[🚀 선택한 항목 일괄 불러오기]</b>를 누르세요. (명단만 따로 올릴 때는 <b>[👥 명단 관리] → [📤 엑셀 일괄 업로드]</b>도 이용할 수 있습니다.)
              </li>
              <li>
                <b>전체 데이터 일괄 백업하기</b>: <b>[🛠️ 관리자 설정] → [📦 전체 데이터 일괄 백업 (.xlsx)]</b> 버튼을 누르면 현재 DB의 명단·출석기록·기도제목·사역보고·공지·교사목록(비밀번호 제외) 6개 시트를 엑셀 파일 1개로 언제든 안전하게 백업할 수 있습니다.
              </li>
              <li>
                <b>교사/인도자 계정 관리</b>: <b>[🛠️ 관리자 설정] → [👤 사용자 및 권한 표 편집]</b>에서 이름·역할(<code>admin</code> / <code>leader</code> / <code>viewer</code>)·담당 소그룹을 직접 등록·수정할 수 있습니다. 이후 각 교사는 로그인 화면 <b>[회원가입]</b>에서 본인 실명으로 아이디/비밀번호를 직접 만들 수 있습니다. (비밀번호 분실 시 <b>[가입 초기화]</b> 버튼 클릭)
              </li>
            </ol>
          </div>

          <div className="sub-card" style={{ borderLeft: '6px solid #ef4444', background: '#fef2f2' }}>
            <h3 style={{ fontSize: 19, color: '#b91c1c', marginBottom: 10 }}>
              🧹 2. 새해 정식 시작 전 데이터 초기화 방법
            </h3>
            <ol style={{ margin: 0, paddingLeft: 20, lineHeight: 1.85 }}>
              <li>
                테스트를 마친 뒤 <b>[🛠️ 관리자 설정]</b> 맨 아래의 <b>[🧹 2027년 새 출발 (테스트 데이터 초기화)]</b> 영역으로 이동합니다.
              </li>
              <li>
                비우고 싶은 항목만 체크합니다. (보통 <b>☑ 출석 기록 (권장)</b>만 체크하면 교인 명단과 교사 계정은 그대로 남고 테스트 출석 기록만 깨끗이 비워집니다. 필요 시 기도제목·사역 보고·교인 명단 전체도 선택 가능)
              </li>
              <li>
                확인 입력란에 정확히 <b><code>초기화</code></b>라고 입력한 뒤 빨간색 <b>[선택 항목 초기화 실행]</b> 버튼을 누르면 데이터베이스에 직접 들어가지 않아도 즉시 초기화됩니다.
              </li>
            </ol>
          </div>

          <div className="sub-card" style={{ borderLeft: '6px solid #6366f1' }}>
            <h3 style={{ fontSize: 19, color: '#4338ca', marginBottom: 10 }}>
              👑 3. 관리자 일상 관리 기능
            </h3>
            <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 1.8 }}>
              <li>
                <b>공지사항 관리</b>: <b>[🏠 홈]</b> 화면 공지사항 오른쪽 위의 <b>[수정하기]</b> 버튼을 눌러 목사님 공지사항을 바로 수정·저장할 수 있습니다.
              </li>
              <li>
                <b>전체 사역 보고 확인 및 답변</b>: <b>[📋 사역 보고]</b>에서 기간별 전체 소그룹 보고서를 모아보고 각 보고서 아래에 목회자 피드백 답변을 저장할 수 있습니다.
              </li>
            </ul>
          </div>
        </>
      )}
    </div>
  );
};
