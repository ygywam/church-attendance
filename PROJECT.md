# 프로젝트 정보

- 프로젝트 이름: 회정교회 출석체크 웹앱 (2027 Supabase + Vercel 업그레이드)
- 한 줄 목표: 기존 GAS 기반 출석체크 앱을 빠르고 안정적인 Supabase + React(Vite) + Vercel 기반으로 100% 이관하고, 표 편집 및 엑셀 일괄 업로드·초기화 기능을 추가한다.
- 사용 대상: 교회 교사, 소그룹 인도자 및 관리자
- 실행 환경: 스마트폰 및 PC 브라우저 (Vercel 배포 웹앱)
- 프로젝트 유형: 데이터처리·대시보드 / 다중화면
- 형태: B 빌드 도구 (React + Vite + TypeScript)
- 기술 스택과 버전: React 19, Vite 6, TypeScript 5.7, Supabase (`@supabase/supabase-js`), Chart.js 4, SheetJS (`xlsx`), `korean-lunar-calendar`
- 인터넷 연결 필요 여부: 필요 (Supabase DB 연동)
- 개인정보 취급 여부: 있음 (이름, 생일, 연락처, 주소, 소속, 출석 기록) - Supabase `attend_` 테이블 및 `attend_login`/`attend_signup` RPC로 서버 측 인증 처리, `.env.local` 키 비공개
- 검증 방법: `npm run build` 빌드 검증 및 `npm run dev`로 브라우저(PC/모바일 폭) UI·콘솔 에러 확인
- 시작일: 2026-10-05 (2027 업그레이드 시작: 2026-12-09)

## 이 프로젝트만의 규칙
- 기존 `gas/` 폴더는 백업 및 참고용으로 보존한다.
- 기존 Supabase 프로젝트와 충돌하지 않도록 모든 DB 테이블 및 RPC 함수에 `attend_` 접두어를 사용한다.
- 프론트엔드 폰트는 'Jua'(제목), 'Gowun Dodum'(본문), 'Gaegu'(강조)를 유지하고 라이트 모드(`color-scheme: light only`)를 강제한다.
- 음력 달력 계산은 `korean-lunar-calendar`를 사용해 프론트엔드에서 수행한다.
- 모바일(스마트폰) 폭에서도 화면과 표가 깨지지 않도록 반응형 CSS를 유지한다.

## 동작 확인 목록
- [x] `npm run build` (TypeScript 타입 검사 + Vite 번들링) 통과 확인
- [ ] Supabase `supabase/schema.sql` 실행 및 `.env.local` 연결 후 로그인/회원가입 확인
- [ ] 엑셀 일괄 업로드로 명단 등록 및 표 편집 모드 일괄 저장 확인
- [ ] 출석체크(정렬 4종, 안전 잠금장치, 저장/복원) 및 통계 대시보드(차트 클릭 모달, 엑셀 다운로드) 확인
- [ ] 관리자 화면에서 2027년 새 출발 선택 초기화 동작 확인
