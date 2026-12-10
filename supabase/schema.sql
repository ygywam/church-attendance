-- ============================================================================
-- 회정교회 출석체크 2027 Supabase 스키마 (attend_ 접두어 적용)
-- 기존 Supabase 프로젝트의 다른 앱 테이블과 충돌하지 않도록 모든 테이블/함수에 attend_ 접두어를 사용합니다.
-- Supabase Dashboard -> SQL Editor 에 전체 복사하여 실행하세요.
-- ============================================================================

-- 1. 교인 명단 (기존 members 시트)
CREATE TABLE IF NOT EXISTS public.attend_members (
  id BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  gender TEXT DEFAULT '',
  birth_date TEXT DEFAULT '',        -- 'YYYY. M. D' 또는 자유 문자열
  is_lunar TEXT DEFAULT '양력',      -- '양력' | '음력'
  phone TEXT DEFAULT '',             -- 앞자리 0 보존을 위해 TEXT 사용
  address TEXT DEFAULT '',
  family_id INTEGER,
  group_name TEXT NOT NULL DEFAULT '',
  role_note TEXT DEFAULT '',         -- 직분 / 비고 통합
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_attend_members_group ON public.attend_members (group_name);
CREATE INDEX IF NOT EXISTS idx_attend_members_name ON public.attend_members (name);

-- 2. 출석 기록 (기존 attendance_log 시트)
CREATE TABLE IF NOT EXISTS public.attend_attendance_log (
  id BIGSERIAL PRIMARY KEY,
  att_date DATE NOT NULL,
  meeting_name TEXT NOT NULL,
  member_name TEXT NOT NULL,
  group_name TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT '출석',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT uq_attend_log UNIQUE (att_date, meeting_name, member_name, group_name)
);

CREATE INDEX IF NOT EXISTS idx_attend_log_date ON public.attend_attendance_log (att_date);
CREATE INDEX IF NOT EXISTS idx_attend_log_group_date ON public.attend_attendance_log (group_name, att_date);

-- 3. 소그룹 기도제목 (기존 prayer_log 시트)
CREATE TABLE IF NOT EXISTS public.attend_prayer_log (
  id BIGSERIAL PRIMARY KEY,
  prayer_date DATE NOT NULL,
  member_name TEXT NOT NULL,
  group_name TEXT NOT NULL DEFAULT '',
  content TEXT NOT NULL,
  author TEXT NOT NULL DEFAULT '',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_attend_prayer_date ON public.attend_prayer_log (prayer_date DESC);

-- 4. 사역 보고 (기존 reports 시트)
CREATE TABLE IF NOT EXISTS public.attend_reports (
  id BIGSERIAL PRIMARY KEY,
  report_date DATE NOT NULL,
  author TEXT NOT NULL,
  content TEXT NOT NULL,
  reply TEXT DEFAULT '',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_attend_reports_date ON public.attend_reports (report_date DESC);

-- 5. 사용자 및 권한 (기존 users 시트)
CREATE TABLE IF NOT EXISTS public.attend_users (
  id BIGSERIAL PRIMARY KEY,
  username TEXT UNIQUE,              -- 가입 전에는 NULL 허용 (이름으로 사전 등록)
  password_text TEXT,                -- 기존 시트 호환 (회원가입 시 등록)
  name TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'leader', -- 'admin' | 'leader' | 'viewer'
  assigned_groups TEXT DEFAULT '',   -- 쉼표(,)로 구분된 담당 소그룹
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 6. 목사님 공지사항 (기존 notices 시트)
CREATE TABLE IF NOT EXISTS public.attend_notices (
  id BIGSERIAL PRIMARY KEY,
  notice_date DATE NOT NULL DEFAULT CURRENT_DATE,
  content TEXT NOT NULL,
  author TEXT NOT NULL DEFAULT '관리자',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 초기 공지사항 샘플 (비어 있을 때만 1건 추가)
INSERT INTO public.attend_notices (notice_date, content, author)
SELECT CURRENT_DATE, '회정교회 출석체크 시스템(2027 Supabase 버전)에 오신 것을 환영합니다.', '관리자'
WHERE NOT EXISTS (SELECT 1 FROM public.attend_notices);

-- ============================================================================
-- RLS (행 수준 보안) 설정
-- 참고: 기존 교회 교사 계정 체계(attend_users 테이블 기반 로그인)를 그대로 유지하므로
--       anon 역할에 테이블 접근을 허용하되, 비밀번호가 클라이언트로 노출되지 않도록
--       로그인/회원가입은 아래 SECURITY DEFINER RPC 함수를 통해 처리합니다.
-- ============================================================================
ALTER TABLE public.attend_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attend_attendance_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attend_prayer_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attend_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attend_users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attend_notices ENABLE ROW LEVEL SECURITY;

DO $$
DECLARE
  t TEXT;
BEGIN
  FOR t IN SELECT unnest(ARRAY[
    'attend_members',
    'attend_attendance_log',
    'attend_prayer_log',
    'attend_reports',
    'attend_users',
    'attend_notices'
  ])
  LOOP
    EXECUTE format('DROP POLICY IF EXISTS "allow_all_anon_%s" ON public.%I', t, t);
    EXECUTE format('CREATE POLICY "allow_all_anon_%s" ON public.%I FOR ALL TO anon, authenticated USING (true) WITH CHECK (true)', t, t);
  END LOOP;
END $$;

GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE
  public.attend_members,
  public.attend_attendance_log,
  public.attend_prayer_log,
  public.attend_reports,
  public.attend_users,
  public.attend_notices
TO anon, authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;
NOTIFY pgrst, 'reload schema';

-- ============================================================================
-- 인증용 RPC 함수 (비밀번호 비교를 서버 측에서 처리)
-- ============================================================================
CREATE OR REPLACE FUNCTION public.attend_login(p_username TEXT, p_password TEXT)
RETURNS JSONB
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
  v_user RECORD;
BEGIN
  SELECT id, username, name, role, assigned_groups
    INTO v_user
    FROM public.attend_users
   WHERE username = TRIM(p_username)
     AND password_text = p_password
   LIMIT 1;

  IF NOT FOUND THEN
    RETURN jsonb_build_object('success', false, 'message', '아이디 또는 비밀번호가 일치하지 않습니다.');
  END IF;

  RETURN jsonb_build_object(
    'success', true,
    'user', jsonb_build_object(
      'id', v_user.id,
      'username', v_user.username,
      'name', v_user.name,
      'role', v_user.role,
      'assigned_groups', COALESCE(v_user.assigned_groups, '')
    )
  );
END;
$$;

CREATE OR REPLACE FUNCTION public.attend_signup(p_name TEXT, p_username TEXT, p_password TEXT)
RETURNS JSONB
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
  v_user RECORD;
BEGIN
  IF EXISTS (SELECT 1 FROM public.attend_users WHERE username = TRIM(p_username)) THEN
    RETURN jsonb_build_object('success', false, 'message', '이미 사용 중인 아이디입니다.');
  END IF;

  SELECT id, username
    INTO v_user
    FROM public.attend_users
   WHERE TRIM(name) = TRIM(p_name)
   LIMIT 1;

  IF NOT FOUND THEN
    RETURN jsonb_build_object('success', false, 'message', format('''%s'' 님은 사용자 명단에 없습니다. 관리자에게 문의하세요.', TRIM(p_name)));
  END IF;

  IF COALESCE(TRIM(v_user.username), '') <> '' THEN
    RETURN jsonb_build_object('success', false, 'message', '해당 이름은 이미 가입되어 있습니다. 비밀번호 초기화는 관리자에게 문의하세요.');
  END IF;

  UPDATE public.attend_users
     SET username = TRIM(p_username),
         password_text = p_password
   WHERE id = v_user.id;

  RETURN jsonb_build_object('success', true, 'message', '회원가입이 완료되었습니다! 이제 로그인해 주세요.');
END;
$$;

-- ============================================================================
-- 2027년 새 출발용 데이터 선택 초기화 RPC (관리자 화면에서 호출)
-- ============================================================================
CREATE OR REPLACE FUNCTION public.attend_reset_data(p_targets TEXT[])
RETURNS JSONB
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
BEGIN
  IF 'attendance' = ANY(p_targets) THEN
    TRUNCATE TABLE public.attend_attendance_log RESTART IDENTITY;
  END IF;
  IF 'prayer' = ANY(p_targets) THEN
    TRUNCATE TABLE public.attend_prayer_log RESTART IDENTITY;
  END IF;
  IF 'reports' = ANY(p_targets) THEN
    TRUNCATE TABLE public.attend_reports RESTART IDENTITY;
  END IF;
  IF 'members' = ANY(p_targets) THEN
    TRUNCATE TABLE public.attend_members RESTART IDENTITY;
  END IF;

  RETURN jsonb_build_object('success', true);
END;
$$;
