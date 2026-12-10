import React, { useState } from 'react';
import { isSupabaseConfigured, supabase } from '../lib/supabase';
import { AppUser } from '../types';
import { resolveCanonicalGroup } from '../utils/format';

interface AuthScreenProps {
  existingGroups: string[];
  onLoginSuccess: (user: AppUser) => void;
  onOpenTerms: () => void;
  onOpenPrivacy: () => void;
}

export const AuthScreen: React.FC<AuthScreenProps> = ({
  existingGroups,
  onLoginSuccess,
  onOpenTerms,
  onOpenPrivacy,
}) => {
  const [mode, setMode] = useState<'login' | 'signup'>('login');
  const [loginId, setLoginId] = useState('');
  const [loginPw, setLoginPw] = useState('');
  const [loginErr, setLoginErr] = useState('');
  const [loading, setLoading] = useState(false);

  const [regName, setRegName] = useState('');
  const [regId, setRegId] = useState('');
  const [regPw, setRegPw] = useState('');
  const [regPwChk, setRegPwChk] = useState('');
  const [signupMsg, setSignupMsg] = useState('');
  const [signupErr, setSignupErr] = useState('');

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!loginId.trim() || !loginPw) {
      setLoginErr('아이디와 비밀번호를 입력해 주세요.');
      return;
    }
    if (!supabase) {
      setLoginErr('Supabase 연결 설정(.env.local)이 필요합니다.');
      return;
    }
    setLoading(true);
    setLoginErr('');
    try {
      const { data, error } = await supabase.rpc('attend_login', {
        p_username: loginId.trim(),
        p_password: loginPw,
      });
      if (error) throw error;
      if (!data?.success) {
        setLoginErr(data?.message || '로그인에 실패했습니다.');
        return;
      }
      const rawUser = data.user;
      const rawGroups: string[] = String(rawUser.assigned_groups || '')
        .split(',')
        .map((s: string) => resolveCanonicalGroup(s.trim(), existingGroups))
        .filter(Boolean);

      const user: AppUser = {
        id: rawUser.id,
        username: rawUser.username,
        name: rawUser.name || '',
        role: (rawUser.role || 'leader') as AppUser['role'],
        assigned_groups: rawUser.assigned_groups || '',
        groups: rawGroups,
      };
      onLoginSuccess(user);
    } catch (err: unknown) {
      const msg = (err as { message?: string })?.message || (err instanceof Error ? err.message : '로그인 중 오류가 발생했습니다.');
      setLoginErr(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleSignup = async (e: React.FormEvent) => {
    e.preventDefault();
    setSignupErr('');
    setSignupMsg('');
    if (!regName.trim() || !regId.trim() || !regPw) {
      setSignupErr('모든 항목을 입력해 주세요.');
      return;
    }
    if (regPw !== regPwChk) {
      setSignupErr('비밀번호가 일치하지 않습니다.');
      return;
    }
    if (!supabase) {
      setSignupErr('Supabase 연결 설정(.env.local)이 필요합니다.');
      return;
    }
    setLoading(true);
    try {
      const { data, error } = await supabase.rpc('attend_signup', {
        p_name: regName.trim(),
        p_username: regId.trim(),
        p_password: regPw,
      });
      if (error) throw error;
      if (!data?.success) {
        setSignupErr(data?.message || '회원가입에 실패했습니다.');
        return;
      }
      setSignupMsg(data.message || '회원가입이 완료되었습니다! 로그인해 주세요.');
      setMode('login');
      setLoginId(regId.trim());
    } catch (err: unknown) {
      const msg = (err as { message?: string })?.message || (err instanceof Error ? err.message : '회원가입 중 오류가 발생했습니다.');
      setSignupErr(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        background: '#f8fafc',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        padding: '24px 16px',
      }}
    >
      <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div
          className="login-box-split"
          style={{
            display: 'flex',
            flexDirection: 'row',
            width: 960,
            maxWidth: '100%',
            minHeight: 560,
            background: '#ffffff',
            borderRadius: 14,
            boxShadow: '0 12px 30px rgba(15, 23, 42, 0.08)',
            overflow: 'hidden',
            border: '1px solid #e2e8f0',
          }}
        >
          {/* 왼쪽 안내 패널 */}
          <div
            className="login-left-panel"
            style={{
              flex: 1.15,
              position: 'relative',
              overflow: 'hidden',
              background: '#2563eb',
              color: '#ffffff',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              padding: '40px',
            }}
          >
            <div
              style={{
                position: 'absolute',
                inset: 0,
                backgroundImage: "url('/church-bg.png')",
                backgroundSize: 'cover',
                backgroundPosition: 'center',
                opacity: 0.25,
                mixBlendMode: 'overlay',
              }}
            />
            <div style={{ position: 'relative', zIndex: 2 }}>
              <h2
                style={{
                  color: '#ffffff',
                  fontSize: 30,
                  marginBottom: 14,
                  display: 'flex',
                  alignItems: 'center',
                  gap: 12,
                }}
              >
                <img
                  src="/icon.svg"
                  alt="회정교회 아이콘"
                  style={{ width: 42, height: 42, borderRadius: 10, boxShadow: '0 2px 8px rgba(0,0,0,0.22)' }}
                />
                <span>회정교회 출석체크 시스템</span>
              </h2>
              <p style={{ fontSize: 18, fontWeight: 700, lineHeight: 1.6, margin: 0, opacity: 0.95, paddingLeft: 54 }}>
                예수 그리스도를 만남이 곧,
                <br />
                축복의 시작입니다!!
              </p>
            </div>
          </div>

          {/* 오른쪽 로그인/가입 폼 */}
          <div
            style={{
              flex: 1,
              padding: '36px 32px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              background: '#ffffff',
            }}
          >
            {!isSupabaseConfigured && (
              <div
                style={{
                  background: '#fef3c7',
                  color: '#92400e',
                  border: '1px solid #fcd34d',
                  borderRadius: 8,
                  padding: '10px 12px',
                  fontSize: 13,
                  marginBottom: 16,
                }}
              >
                ⚠️ <b>Supabase 환경변수 미설정</b>: <code>.env.local</code>에{' '}
                <code>VITE_SUPABASE_URL</code>과 <code>VITE_SUPABASE_ANON_KEY</code>를 입력해 주세요.
              </div>
            )}

            <h3 style={{ marginBottom: 6, fontSize: 24, color: '#1e293b', textAlign: 'center' }}>
              {mode === 'login' ? '로그인' : '회원가입'}
            </h3>
            <p style={{ color: '#64748b', marginBottom: 20, fontSize: 14, marginTop: 0 }}>
              {mode === 'login'
                ? '아이디와 비밀번호를 입력해 주세요.'
                : '관리자가 사전 등록한 이름과 일치해야 가입됩니다.'}
            </p>

            <div style={{ display: 'flex', borderBottom: '1px solid #e2e8f0', marginBottom: 20 }}>
              <button
                type="button"
                onClick={() => {
                  setMode('login');
                  setSignupErr('');
                }}
                style={{
                  flex: 1,
                  padding: 10,
                  background: 'transparent',
                  border: 'none',
                  borderBottom: mode === 'login' ? '2px solid #2563eb' : '2px solid transparent',
                  color: mode === 'login' ? '#2563eb' : '#94a3b8',
                  fontWeight: 700,
                  cursor: 'pointer',
                  fontSize: 15,
                }}
              >
                로그인
              </button>
              <button
                type="button"
                onClick={() => {
                  setMode('signup');
                  setLoginErr('');
                }}
                style={{
                  flex: 1,
                  padding: 10,
                  background: 'transparent',
                  border: 'none',
                  borderBottom: mode === 'signup' ? '2px solid #2563eb' : '2px solid transparent',
                  color: mode === 'signup' ? '#2563eb' : '#94a3b8',
                  fontWeight: 700,
                  cursor: 'pointer',
                  fontSize: 15,
                }}
              >
                회원가입
              </button>
            </div>

            {signupMsg && (
              <div style={{ color: '#059669', fontSize: 13, marginBottom: 12, fontWeight: 700 }}>
                {signupMsg}
              </div>
            )}

            {mode === 'login' ? (
              <form onSubmit={handleLogin}>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, marginBottom: 5, color: '#475569' }}>
                  아이디
                </label>
                <input
                  className="form-input"
                  type="text"
                  value={loginId}
                  onChange={(e) => setLoginId(e.target.value)}
                  placeholder="아이디 입력"
                  style={{ marginBottom: 14 }}
                />

                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, marginBottom: 5, color: '#475569' }}>
                  비밀번호
                </label>
                <input
                  className="form-input"
                  type="password"
                  value={loginPw}
                  onChange={(e) => setLoginPw(e.target.value)}
                  placeholder="비밀번호 입력"
                  style={{ marginBottom: 20 }}
                />

                <button type="submit" className="btn-primary" style={{ width: '100%' }} disabled={loading}>
                  {loading ? '확인 중...' : '확인'}
                </button>
                {loginErr && (
                  <div style={{ color: '#ef4444', fontSize: 13, marginTop: 12, textAlign: 'center' }}>
                    {loginErr}
                  </div>
                )}
              </form>
            ) : (
              <form onSubmit={handleSignup}>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, marginBottom: 5, color: '#475569' }}>
                  이름 (실명)
                </label>
                <input
                  className="form-input"
                  type="text"
                  value={regName}
                  onChange={(e) => setRegName(e.target.value)}
                  placeholder="이름 입력"
                  style={{ marginBottom: 10 }}
                />

                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, marginBottom: 5, color: '#475569' }}>
                  사용할 아이디
                </label>
                <input
                  className="form-input"
                  type="text"
                  value={regId}
                  onChange={(e) => setRegId(e.target.value)}
                  placeholder="아이디 입력"
                  style={{ marginBottom: 10 }}
                />

                <div style={{ display: 'flex', gap: 10, marginBottom: 16 }}>
                  <div style={{ flex: 1 }}>
                    <label style={{ display: 'block', fontSize: 12, fontWeight: 700, marginBottom: 5, color: '#475569' }}>
                      비밀번호
                    </label>
                    <input
                      className="form-input"
                      type="password"
                      value={regPw}
                      onChange={(e) => setRegPw(e.target.value)}
                    />
                  </div>
                  <div style={{ flex: 1 }}>
                    <label style={{ display: 'block', fontSize: 12, fontWeight: 700, marginBottom: 5, color: '#475569' }}>
                      비밀번호 확인
                    </label>
                    <input
                      className="form-input"
                      type="password"
                      value={regPwChk}
                      onChange={(e) => setRegPwChk(e.target.value)}
                    />
                  </div>
                </div>

                <button type="submit" className="btn-primary" style={{ width: '100%' }} disabled={loading}>
                  {loading ? '가입 처리 중...' : '가입하기'}
                </button>
                {signupErr && (
                  <div style={{ color: '#ef4444', fontSize: 13, marginTop: 12, textAlign: 'center' }}>
                    {signupErr}
                  </div>
                )}
              </form>
            )}
          </div>
        </div>
      </div>

      <footer style={{ textAlign: 'center', color: '#64748b', fontSize: 12, paddingTop: 16 }}>
        만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp;{' '}
        <button
          type="button"
          onClick={onOpenTerms}
          style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', fontSize: 12 }}
        >
          이용약관
        </button>{' '}
        &nbsp;|&nbsp;{' '}
        <button
          type="button"
          onClick={onOpenPrivacy}
          style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', fontSize: 12 }}
        >
          개인정보 처리방침
        </button>
      </footer>
    </div>
  );
};
