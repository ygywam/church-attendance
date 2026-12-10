import React, { useMemo, useState } from 'react';
import { supabase } from '../lib/supabase';
import { AppUser, ReportItem } from '../types';
import { getTodayStr } from '../utils/format';

interface ReportTabProps {
  currentUser: AppUser;
  reports: ReportItem[];
  onRefresh: () => Promise<void>;
  showToast: (msg: string) => void;
}

export const ReportTab: React.FC<ReportTabProps> = ({
  currentUser,
  reports,
  onRefresh,
  showToast,
}) => {
  const today = getTodayStr();
  const firstOfMonth = today.slice(0, 8) + '01';

  // 관리자 필터
  const [adminStart, setAdminStart] = useState(firstOfMonth);
  const [adminEnd, setAdminEnd] = useState(today);
  const [replyDrafts, setReplyDrafts] = useState<Record<number, string>>({});

  // 사용자 작성/수정
  const [repDate, setRepDate] = useState(today);
  const [repContent, setRepContent] = useState('');
  const [editId, setEditId] = useState<number | null>(null);
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);
  const [saving, setSaving] = useState(false);

  const isAdmin = currentUser.role === 'admin';

  const adminFilteredReports = useMemo(
    () =>
      reports
        .filter((r) => (!adminStart || r.report_date >= adminStart) && (!adminEnd || r.report_date <= adminEnd))
        .sort((a, b) => b.report_date.localeCompare(a.report_date) || b.id - a.id),
    [reports, adminStart, adminEnd]
  );

  const myReports = useMemo(
    () =>
      reports
        .filter((r) => r.author === currentUser.name)
        .sort((a, b) => b.report_date.localeCompare(a.report_date) || b.id - a.id),
    [reports, currentUser.name]
  );

  const handleSaveReport = async () => {
    if (!supabase) return;
    if (!repContent.trim()) {
      showToast('보고 내용을 입력해 주세요.');
      return;
    }
    setSaving(true);
    try {
      if (editId) {
        const { error } = await supabase
          .from('attend_reports')
          .update({ report_date: repDate, content: repContent.trim(), updated_at: new Date().toISOString() })
          .eq('id', editId);
        if (error) throw error;
        showToast('사역 보고가 수정되었습니다.');
      } else {
        const { error } = await supabase.from('attend_reports').insert({
          report_date: repDate,
          author: currentUser.name,
          content: repContent.trim(),
          reply: '',
        });
        if (error) throw error;
        showToast('사역 보고가 제출되었습니다.');
      }
      setEditId(null);
      setRepContent('');
      await onRefresh();
    } catch (err: unknown) {
      showToast('저장 실패: ' + (err instanceof Error ? err.message : '오류'));
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteReport = async (id: number) => {
    if (!supabase) return;
    try {
      const { error } = await supabase.from('attend_reports').delete().eq('id', id);
      if (error) throw error;
      setConfirmDeleteId(null);
      showToast('보고서가 삭제되었습니다.');
      await onRefresh();
    } catch (err: unknown) {
      showToast('삭제 실패: ' + (err instanceof Error ? err.message : '오류'));
    }
  };

  const handleSaveReply = async (id: number, currentReply: string) => {
    if (!supabase) return;
    const nextReply = replyDrafts[id] ?? currentReply;
    try {
      const { error } = await supabase
        .from('attend_reports')
        .update({ reply: nextReply, updated_at: new Date().toISOString() })
        .eq('id', id);
      if (error) throw error;
      showToast('피드백 답변이 저장되었습니다.');
      await onRefresh();
    } catch (err: unknown) {
      showToast('답변 저장 실패: ' + (err instanceof Error ? err.message : '오류'));
    }
  };

  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 16 }}>📋 사역 보고</h2>

      {isAdmin ? (
        <div className="sub-card">
          <h3 style={{ fontSize: 17, marginBottom: 12 }}>👑 관리자 모드: 보고서 확인 및 피드백</h3>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, alignItems: 'center', marginBottom: 16 }}>
            <input
              type="date"
              className="form-input"
              style={{ width: 160 }}
              value={adminStart}
              onChange={(e) => setAdminStart(e.target.value)}
            />
            <span>~</span>
            <input
              type="date"
              className="form-input"
              style={{ width: 160 }}
              value={adminEnd}
              onChange={(e) => setAdminEnd(e.target.value)}
            />
            <span style={{ fontSize: 13, color: '#64748b' }}>총 {adminFilteredReports.length}건</span>
          </div>

          {adminFilteredReports.length === 0 ? (
            <p style={{ textAlign: 'center', color: '#64748b' }}>해당 기간의 보고서가 없습니다.</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              {adminFilteredReports.map((r) => (
                <div
                  key={r.id}
                  style={{
                    padding: 14,
                    borderRadius: 10,
                    background: '#f8fafc',
                    border: '1px solid #e2e8f0',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8, fontSize: 13 }}>
                    <b style={{ color: '#1d4ed8', fontSize: 15 }}>{r.author}</b>
                    <span style={{ color: '#64748b' }}>{r.report_date}</span>
                  </div>
                  <div style={{ whiteSpace: 'pre-wrap', fontSize: 15, marginBottom: 10 }}>{r.content}</div>
                  <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                    <input
                      type="text"
                      className="form-input"
                      placeholder="목회자 피드백 답변을 입력하세요"
                      value={replyDrafts[r.id] ?? r.reply ?? ''}
                      onChange={(e) => setReplyDrafts((prev) => ({ ...prev, [r.id]: e.target.value }))}
                    />
                    <button
                      type="button"
                      className="btn-primary"
                      style={{ whiteSpace: 'nowrap' }}
                      onClick={() => handleSaveReply(r.id, r.reply || '')}
                    >
                      답변 저장
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      ) : (
        <>
          {currentUser.role !== 'viewer' && (
            <div className="sub-card">
              <h3 style={{ fontSize: 17, marginBottom: 12 }}>
                {editId ? '✏️ 사역보고 수정' : '✏️ 새 사역보고 작성'}
              </h3>
              <input
                type="date"
                className="form-input"
                style={{ width: 170, marginBottom: 10 }}
                value={repDate}
                onChange={(e) => setRepDate(e.target.value)}
              />
              <textarea
                className="form-input"
                placeholder="이번 주 모임 내용이나 특이사항을 기록해 주세요."
                value={repContent}
                onChange={(e) => setRepContent(e.target.value)}
                style={{ height: 120, resize: 'vertical', marginBottom: 10 }}
              />
              <div style={{ display: 'flex', gap: 10 }}>
                <button
                  type="button"
                  className="btn-primary"
                  style={{ flex: 1 }}
                  disabled={saving}
                  onClick={handleSaveReport}
                >
                  {saving ? '저장 중...' : editId ? '수정 완료' : '제출하기'}
                </button>
                {editId && (
                  <button
                    type="button"
                    className="btn-danger"
                    style={{ flex: 1 }}
                    onClick={() => {
                      setEditId(null);
                      setRepContent('');
                    }}
                  >
                    수정 취소
                  </button>
                )}
              </div>
            </div>
          )}

          <div className="sub-card">
            <h3 style={{ fontSize: 17, marginBottom: 12 }}>📖 내 보고 내역 ({myReports.length}건)</h3>
            {myReports.length === 0 ? (
              <p style={{ textAlign: 'center', color: '#64748b' }}>작성한 사역보고가 없습니다.</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                {myReports.map((r) => (
                  <div
                    key={r.id}
                    style={{
                      padding: 14,
                      borderRadius: 10,
                      background: '#f8fafc',
                      border: '1px solid #e2e8f0',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                      <b style={{ color: '#334155' }}>{r.report_date}</b>
                      <div style={{ display: 'flex', gap: 6 }}>
                        <button
                          type="button"
                          className="btn-secondary"
                          style={{ padding: '4px 10px', fontSize: 12 }}
                          onClick={() => {
                            setEditId(r.id);
                            setRepDate(r.report_date);
                            setRepContent(r.content);
                          }}
                        >
                          수정
                        </button>
                        {confirmDeleteId === r.id ? (
                          <>
                            <button
                              type="button"
                              className="btn-danger"
                              style={{ padding: '4px 10px', fontSize: 12 }}
                              onClick={() => handleDeleteReport(r.id)}
                            >
                              삭제 확정
                            </button>
                            <button
                              type="button"
                              className="btn-secondary"
                              style={{ padding: '4px 10px', fontSize: 12 }}
                              onClick={() => setConfirmDeleteId(null)}
                            >
                              취소
                            </button>
                          </>
                        ) : (
                          <button
                            type="button"
                            className="btn-danger"
                            style={{ padding: '4px 10px', fontSize: 12 }}
                            onClick={() => setConfirmDeleteId(r.id)}
                          >
                            삭제
                          </button>
                        )}
                      </div>
                    </div>
                    <div style={{ whiteSpace: 'pre-wrap', fontSize: 15 }}>{r.content}</div>
                    {r.reply && (
                      <div
                        style={{
                          marginTop: 10,
                          padding: '8px 12px',
                          background: '#eff6ff',
                          borderLeft: '4px solid #2563eb',
                          borderRadius: 6,
                          fontSize: 14,
                        }}
                      >
                        <b>👑 관리자 답변:</b> {r.reply}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};
