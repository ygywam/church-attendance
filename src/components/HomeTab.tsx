import React, { useMemo, useState } from 'react';
import { supabase } from '../lib/supabase';
import { AppUser, Member, NoticeItem } from '../types';
import { computeMonthlyBirthdays, getTodayStr } from '../utils/format';

interface HomeTabProps {
  currentUser: AppUser;
  members: Member[];
  notice: NoticeItem | null;
  onNoticeUpdated: (next: NoticeItem) => void;
  showToast: (msg: string) => void;
}

export const HomeTab: React.FC<HomeTabProps> = ({
  currentUser,
  members,
  notice,
  onNoticeUpdated,
  showToast,
}) => {
  const now = new Date();
  const [bdayYear, setBdayYear] = useState(now.getFullYear());
  const [bdayMonth, setBdayMonth] = useState(now.getMonth() + 1);

  const [editingNotice, setEditingNotice] = useState(false);
  const [noticeText, setNoticeText] = useState('');
  const [savingNotice, setSavingNotice] = useState(false);

  const changeMonth = (delta: number) => {
    let nextM = bdayMonth + delta;
    let nextY = bdayYear;
    if (nextM < 1) {
      nextM = 12;
      nextY -= 1;
    } else if (nextM > 12) {
      nextM = 1;
      nextY += 1;
    }
    setBdayYear(nextY);
    setBdayMonth(nextM);
  };

  const monthBdays = useMemo(
    () => computeMonthlyBirthdays(members, bdayYear, bdayMonth),
    [members, bdayYear, bdayMonth]
  );

  const firstDay = new Date(bdayYear, bdayMonth - 1, 1).getDay();
  const lastDate = new Date(bdayYear, bdayMonth, 0).getDate();
  const trailingEmpty = (7 - ((firstDay + lastDate) % 7)) % 7;

  const handleStartEditNotice = () => {
    setNoticeText(notice?.content || '');
    setEditingNotice(true);
  };

  const handleSaveNotice = async () => {
    if (!supabase) return;
    setSavingNotice(true);
    try {
      const today = getTodayStr();
      const { data, error } = await supabase
        .from('attend_notices')
        .insert({ notice_date: today, content: noticeText, author: currentUser.name || '관리자' })
        .select()
        .single();
      if (error) throw error;
      onNoticeUpdated(data);
      setEditingNotice(false);
      showToast('공지사항이 저장되었습니다.');
    } catch (err: unknown) {
      showToast('공지 저장 오류: ' + (err instanceof Error ? err.message : '알 수 없는 오류'));
    } finally {
      setSavingNotice(false);
    }
  };

  return (
    <div className="container-card">
      {/* 목사님 공지사항 */}
      <div className="sub-card" style={{ background: '#ffffff', marginBottom: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <h2 style={{ margin: 0, fontSize: 22 }}>📢 목사님 공지사항</h2>
          {currentUser.role === 'admin' && !editingNotice && (
            <button type="button" className="btn-secondary" onClick={handleStartEditNotice}>
              수정하기
            </button>
          )}
        </div>

        {!editingNotice ? (
          <div>
            <div style={{ whiteSpace: 'pre-wrap', fontSize: 16, lineHeight: 1.7, color: '#1e293b' }}>
              {notice?.content || '등록된 공지사항이 없습니다.'}
            </div>
            {notice?.notice_date && (
              <div style={{ fontSize: 12, color: '#64748b', marginTop: 10 }}>
                최종 수정: {notice.notice_date} ({notice.author || '관리자'})
              </div>
            )}
          </div>
        ) : (
          <div>
            <textarea
              className="form-input"
              value={noticeText}
              onChange={(e) => setNoticeText(e.target.value)}
              style={{ height: 140, resize: 'vertical', marginBottom: 10 }}
            />
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
              <button type="button" className="btn-secondary" onClick={() => setEditingNotice(false)}>
                취소
              </button>
              <button type="button" className="btn-primary" onClick={handleSaveNotice} disabled={savingNotice}>
                {savingNotice ? '저장 중...' : '저장'}
              </button>
            </div>
          </div>
        )}
      </div>

      {/* 이달의 생일자 달력 */}
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 12 }}>🎂 이달의 생일자</h2>

      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, marginBottom: 16 }}>
        <button type="button" className="btn-primary" style={{ padding: '6px 14px' }} onClick={() => changeMonth(-1)}>
          ◀
        </button>
        <h3 style={{ margin: 0, fontSize: 20 }}>
          {bdayYear}년 {bdayMonth}월
        </h3>
        <button type="button" className="btn-primary" style={{ padding: '6px 14px' }} onClick={() => changeMonth(1)}>
          ▶
        </button>
      </div>

      <div style={{ background: '#fafbfc', borderRadius: 10, padding: 8, border: '1px solid #e2e8f0' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: 3, textAlign: 'center' }}>
          {['일', '월', '화', '수', '목', '금', '토'].map((w, idx) => (
            <div
              key={w}
              style={{
                fontWeight: 700,
                padding: '6px 2px',
                background: '#eaf0ff',
                fontSize: 13,
                color: idx === 0 ? '#dc2626' : idx === 6 ? '#2563eb' : '#334155',
                borderRadius: 4,
              }}
            >
              {w}
            </div>
          ))}

          {Array.from({ length: firstDay }).map((_, idx) => (
            <div key={`empty-start-${idx}`} />
          ))}

          {Array.from({ length: lastDate }).map((_, idx) => {
            const day = idx + 1;
            const isToday =
              day === now.getDate() && bdayMonth === now.getMonth() + 1 && bdayYear === now.getFullYear();
            const dayBdays = monthBdays.filter((b) => b.dateNum === day);

            return (
              <div
                key={day}
                style={{
                  minHeight: 68,
                  padding: 4,
                  textAlign: 'left',
                  borderRadius: 6,
                  background: isToday ? '#fff3cd' : '#ffffff',
                  border: isToday ? '2px solid #f59e0b' : '1px solid #e2e8f0',
                }}
              >
                <div style={{ fontWeight: 700, fontSize: 13, color: '#334155', marginBottom: 3 }}>{day}</div>
                {dayBdays.map((b, bi) => (
                  <div
                    key={`${b.name}-${bi}`}
                    style={{
                      fontSize: 11,
                      lineHeight: 1.25,
                      color: '#1e3a8a',
                      marginBottom: 2,
                      wordBreak: 'break-all',
                    }}
                  >
                    {b.name}
                    {b.isLunar && (
                      <span
                        style={{
                          background: 'var(--color-accent)',
                          color: '#ffffff',
                          fontSize: 9,
                          padding: '1px 3px',
                          borderRadius: 3,
                          marginLeft: 2,
                        }}
                      >
                        음
                      </span>
                    )}
                    {b.group && <span style={{ color: '#64748b' }}>({b.group})</span>}
                  </div>
                ))}
              </div>
            );
          })}

          {Array.from({ length: trailingEmpty }).map((_, idx) => (
            <div key={`empty-end-${idx}`} />
          ))}
        </div>
      </div>
    </div>
  );
};
