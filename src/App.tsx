import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { AdminTab } from './components/AdminTab';
import { AttendanceTab } from './components/AttendanceTab';
import { AuthScreen } from './components/AuthScreen';
import { DevlogTab } from './components/DevlogTab';
import { HomeTab } from './components/HomeTab';
import { PrivacyModal, TermsModal } from './components/LegalModals';
import { ManualTab } from './components/ManualTab';
import { MembersTab } from './components/MembersTab';
import { PrayerTab } from './components/PrayerTab';
import { ReportTab } from './components/ReportTab';
import { StatsTab } from './components/StatsTab';
import { supabase } from './lib/supabase';
import { AppUser, Member, NoticeItem, PrayerLog, ReportItem, TabId } from './types';

const STORAGE_KEY = 'hoijeong_att_user_v5';

export const App: React.FC = () => {
  const [currentUser, setCurrentUser] = useState<AppUser | null>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? (JSON.parse(saved) as AppUser) : null;
    } catch {
      return null;
    }
  });

  const [activeTab, setActiveTab] = useState<TabId>('home');
  const [members, setMembers] = useState<Member[]>([]);
  const [prayers, setPrayers] = useState<PrayerLog[]>([]);
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [notice, setNotice] = useState<NoticeItem | null>(null);
  const [loginGroupHints, setLoginGroupHints] = useState<string[]>([]);
  const [loadingInit, setLoadingInit] = useState(false);

  const [toastMsg, setToastMsg] = useState('');
  const [termsOpen, setTermsOpen] = useState(false);
  const [privacyOpen, setPrivacyOpen] = useState(false);

  const showToast = useCallback((msg: string) => {
    setToastMsg(msg);
    setTimeout(() => {
      setToastMsg((prev) => (prev === msg ? '' : prev));
    }, 3000);
  }, []);

  const allGroups = useMemo(() => {
    const set = new Set<string>();
    members.forEach((m) => {
      if (m.group_name?.trim()) set.add(m.group_name.trim());
    });
    return Array.from(set).sort((a, b) => a.localeCompare(b, 'ko'));
  }, [members]);

  const loadAllData = useCallback(async () => {
    if (!supabase) return;
    setLoadingInit(true);
    try {
      const [memRes, prayRes, repRes, notRes] = await Promise.all([
        supabase.from('attend_members').select('*').order('id', { ascending: true }),
        supabase.from('attend_prayer_log').select('*').order('prayer_date', { ascending: false }),
        supabase.from('attend_reports').select('*').order('report_date', { ascending: false }),
        supabase.from('attend_notices').select('*').order('id', { ascending: false }).limit(1),
      ]);

      if (memRes.error) throw memRes.error;
      if (prayRes.error) throw prayRes.error;
      if (repRes.error) throw repRes.error;
      if (notRes.error) throw notRes.error;

      setMembers((memRes.data || []) as Member[]);
      setPrayers((prayRes.data || []) as PrayerLog[]);
      setReports((repRes.data || []) as ReportItem[]);
      setNotice(notRes.data && notRes.data.length > 0 ? (notRes.data[0] as NoticeItem) : null);
    } catch (err: unknown) {
      const msg = (err as { message?: string })?.message || (err instanceof Error ? err.message : String(err));
      showToast('데이터 불러오기 오류: ' + msg);
    } finally {
      setLoadingInit(false);
    }
  }, [showToast]);

  useEffect(() => {
    if (currentUser) {
      loadAllData();
      return;
    }
    if (!supabase) return;
    supabase
      .from('attend_members')
      .select('group_name')
      .then(({ data }) => {
        if (!data) return;
        const set = new Set<string>();
        data.forEach((row: { group_name?: string | null }) => {
          if (row.group_name?.trim()) set.add(row.group_name.trim());
        });
        setLoginGroupHints(Array.from(set).sort((a, b) => a.localeCompare(b, 'ko')));
      });
  }, [currentUser, loadAllData]);

  const handleLoginSuccess = (user: AppUser) => {
    setCurrentUser(user);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(user));
    setActiveTab('home');
  };

  const handleLogout = () => {
    setCurrentUser(null);
    localStorage.removeItem(STORAGE_KEY);
    setActiveTab('home');
  };

  const navItems: Array<{ id: TabId; icon: string; label: string; adminOnly?: boolean }> = [
    { id: 'home', icon: '🏠', label: '홈' },
    { id: 'attendance', icon: '📅', label: '출석 체크' },
    { id: 'prayer', icon: '🙏', label: '기도 제목' },
    { id: 'report', icon: '📋', label: '사역 보고' },
    { id: 'members', icon: '👥', label: '명단 관리' },
    { id: 'stats', icon: '📊', label: '통계 대시보드' },
    { id: 'manual', icon: '📖', label: '사용설명서' },
    { id: 'devlog', icon: '⚙️', label: '개발 로그' },
    { id: 'admin', icon: '🛠️', label: '관리자 설정', adminOnly: true },
  ];

  const visibleNavItems = navItems.filter((item) => !item.adminOnly || currentUser?.role === 'admin');

  return (
    <>
      {!currentUser ? (
        <AuthScreen
          existingGroups={allGroups.length > 0 ? allGroups : loginGroupHints}
          onLoginSuccess={handleLoginSuccess}
          onOpenTerms={() => setTermsOpen(true)}
          onOpenPrivacy={() => setPrivacyOpen(true)}
        />
      ) : (
        <div>
          {/* 모바일 상단 헤더 */}
          <header className="mobile-header">
            <div style={{ minWidth: 'max-content' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontFamily: 'var(--font-heading)', fontSize: 16, color: 'var(--color-primary)' }}>
                <img src="/icon.svg" alt="회정교회 아이콘" style={{ width: 22, height: 22, borderRadius: 5 }} />
                <span>회정교회 출석체크</span>
              </div>
              <div style={{ fontFamily: 'var(--font-accent)', fontSize: 12, color: '#64748b' }}>
                {currentUser.name}님 환영합니다
              </div>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, justifyContent: 'center', flex: 1 }}>
              {visibleNavItems.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => {
                    setActiveTab(item.id);
                    showToast(`${item.label} 메뉴입니다.`);
                  }}
                  style={{
                    background: activeTab === item.id ? '#dbeafe' : 'transparent',
                    border: 'none',
                    borderRadius: 6,
                    fontSize: 18,
                    padding: '4px 6px',
                    cursor: 'pointer',
                  }}
                  title={item.label}
                >
                  {item.icon}
                </button>
              ))}
            </div>

            <button
              type="button"
              className="btn-secondary"
              style={{ padding: '6px 10px', fontSize: 12, flexShrink: 0 }}
              onClick={handleLogout}
            >
              로그아웃
            </button>
          </header>

          <div className="app-shell">
            {/* PC 사이드바 */}
            <aside className="sidebar">
              <div>
                <div className="sidebar-brand">
                  <h2>
                    <img
                      src="/icon.svg"
                      alt="회정교회 아이콘"
                      style={{ width: 28, height: 28, borderRadius: 7, verticalAlign: 'middle', marginRight: 6 }}
                    />
                    회정교회
                    <br />
                    출석체크 시스템
                  </h2>
                  <div className="user-badge-pc">{currentUser.name}님 환영합니다</div>
                </div>

                <nav className="menu-items">
                  {visibleNavItems.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      className={`tab-item ${activeTab === item.id ? 'active' : ''}`}
                      onClick={() => setActiveTab(item.id)}
                    >
                      <span>{item.icon}</span>
                      <span>{item.label}</span>
                    </button>
                  ))}
                </nav>
              </div>

              <button type="button" className="btn-secondary" style={{ width: '100%' }} onClick={handleLogout}>
                로그아웃
              </button>
            </aside>

            {/* 본문 영역 */}
            <main className="main-area">
              {loadingInit && members.length === 0 ? (
                <div className="container-card" style={{ textAlign: 'center', padding: 40 }}>
                  데이터를 불러오는 중입니다... ⏳
                </div>
              ) : (
                <>
                  {activeTab === 'home' && (
                    <HomeTab
                      currentUser={currentUser}
                      members={members}
                      notice={notice}
                      onNoticeUpdated={(n) => setNotice(n)}
                      showToast={showToast}
                    />
                  )}
                  {activeTab === 'attendance' && (
                    <AttendanceTab
                      currentUser={currentUser}
                      members={members}
                      allGroups={allGroups}
                      showToast={showToast}
                    />
                  )}
                  {activeTab === 'prayer' && (
                    <PrayerTab
                      currentUser={currentUser}
                      members={members}
                      allGroups={allGroups}
                      prayers={prayers}
                      onRefresh={loadAllData}
                      showToast={showToast}
                    />
                  )}
                  {activeTab === 'report' && (
                    <ReportTab
                      currentUser={currentUser}
                      reports={reports}
                      onRefresh={loadAllData}
                      showToast={showToast}
                    />
                  )}
                  {activeTab === 'members' && (
                    <MembersTab
                      currentUser={currentUser}
                      members={members}
                      allGroups={allGroups}
                      onRefresh={loadAllData}
                      showToast={showToast}
                    />
                  )}
                  {activeTab === 'stats' && (
                    <StatsTab currentUser={currentUser} allGroups={allGroups} showToast={showToast} />
                  )}
                  {activeTab === 'manual' && <ManualTab currentUser={currentUser} />}
                  {activeTab === 'devlog' && <DevlogTab />}
                  {activeTab === 'admin' && currentUser.role === 'admin' && (
                    <AdminTab onRefresh={loadAllData} showToast={showToast} />
                  )}
                </>
              )}
            </main>
          </div>

          <footer className="main-footer">
            만든이 회정교회 안수집사 조용희 &nbsp;|&nbsp;{' '}
            <button
              type="button"
              onClick={() => setTermsOpen(true)}
              style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', fontSize: 12 }}
            >
              이용약관
            </button>{' '}
            &nbsp;|&nbsp;{' '}
            <button
              type="button"
              onClick={() => setPrivacyOpen(true)}
              style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', fontSize: 12 }}
            >
              개인정보 처리방침
            </button>
          </footer>
        </div>
      )}

      {toastMsg && <div className="toast-banner">{toastMsg}</div>}
      <TermsModal open={termsOpen} onClose={() => setTermsOpen(false)} />
      <PrivacyModal open={privacyOpen} onClose={() => setPrivacyOpen(false)} />
    </>
  );
};

export default App;
