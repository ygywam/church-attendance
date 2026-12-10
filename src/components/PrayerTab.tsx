import React, { useEffect, useMemo, useState } from 'react';
import { supabase } from '../lib/supabase';
import { AppUser, Member, PrayerLog } from '../types';
import { getTodayStr, isGroupMatch } from '../utils/format';

interface PrayerTabProps {
  currentUser: AppUser;
  members: Member[];
  allGroups: string[];
  prayers: PrayerLog[];
  onRefresh: () => Promise<void>;
  showToast: (msg: string) => void;
}

export const PrayerTab: React.FC<PrayerTabProps> = ({
  currentUser,
  members,
  allGroups,
  prayers,
  onRefresh,
  showToast,
}) => {
  const [prayerDate, setPrayerDate] = useState(getTodayStr());
  const [selectedGroup, setSelectedGroup] = useState('');
  const [selectedMember, setSelectedMember] = useState('');
  const [content, setContent] = useState('');
  const [saving, setSaving] = useState(false);

  const selectableGroups = useMemo(() => {
    if (currentUser.role === 'admin' || currentUser.role === 'viewer') return allGroups;
    const mine = allGroups.filter((g) => currentUser.groups.some((ug) => isGroupMatch(ug, g)));
    return mine.length > 0 ? mine : currentUser.groups;
  }, [currentUser, allGroups]);

  useEffect(() => {
    if (selectableGroups.length > 0 && !selectableGroups.includes(selectedGroup)) {
      setSelectedGroup(selectableGroups[0]);
    }
  }, [selectableGroups, selectedGroup]);

  const groupMembers = useMemo(
    () =>
      members
        .filter((m) => isGroupMatch(m.group_name, selectedGroup))
        .sort((a, b) => a.name.localeCompare(b.name, 'ko')),
    [members, selectedGroup]
  );

  useEffect(() => {
    if (groupMembers.length > 0 && !groupMembers.some((m) => m.name === selectedMember)) {
      setSelectedMember(groupMembers[0].name);
    } else if (groupMembers.length === 0) {
      setSelectedMember('');
    }
  }, [groupMembers, selectedMember]);

  const visiblePrayers = useMemo(() => {
    const list =
      currentUser.role === 'admin' || currentUser.role === 'viewer'
        ? prayers
        : prayers.filter(
            (p) =>
              currentUser.groups.some((ug) => isGroupMatch(ug, p.group_name)) ||
              p.author === currentUser.name
          );
    return [...list].sort((a, b) => b.prayer_date.localeCompare(a.prayer_date) || b.id - a.id);
  }, [prayers, currentUser]);

  const handleSave = async () => {
    if (!supabase) return;
    if (!selectedGroup || !selectedMember || !content.trim()) {
      showToast('소그룹, 대상자, 기도제목을 모두 입력해 주세요.');
      return;
    }
    setSaving(true);
    try {
      const { error } = await supabase.from('attend_prayer_log').insert({
        prayer_date: prayerDate,
        group_name: selectedGroup,
        member_name: selectedMember,
        content: content.trim(),
        author: currentUser.name,
      });
      if (error) throw error;
      setContent('');
      showToast('기도제목이 저장되었습니다.');
      await onRefresh();
    } catch (err: unknown) {
      showToast('저장 실패: ' + (err instanceof Error ? err.message : '오류'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 16 }}>🙏 소그룹 기도제목</h2>

      {currentUser.role !== 'viewer' && (
        <div className="sub-card">
          <h3 style={{ fontSize: 17, marginBottom: 12 }}>✏️ 기도제목 작성</h3>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginBottom: 10 }}>
            <input
              type="date"
              className="form-input"
              style={{ flex: '1 1 140px' }}
              value={prayerDate}
              onChange={(e) => setPrayerDate(e.target.value)}
            />
            <select
              className="form-select"
              style={{ flex: '1 1 150px' }}
              value={selectedGroup}
              onChange={(e) => setSelectedGroup(e.target.value)}
            >
              <option value="">그룹 선택</option>
              {selectableGroups.map((g) => (
                <option key={g} value={g}>
                  {g}
                </option>
              ))}
            </select>
            <select
              className="form-select"
              style={{ flex: '1 1 150px' }}
              value={selectedMember}
              onChange={(e) => setSelectedMember(e.target.value)}
            >
              <option value="">대상자 선택</option>
              {groupMembers.map((m) => (
                <option key={m.id} value={m.name}>
                  {m.name}
                </option>
              ))}
            </select>
          </div>

          <textarea
            className="form-input"
            placeholder="기도제목을 입력하세요..."
            value={content}
            onChange={(e) => setContent(e.target.value)}
            style={{ height: 100, resize: 'vertical', marginBottom: 10 }}
          />
          <button
            type="button"
            className="btn-primary"
            style={{ width: '100%' }}
            disabled={saving}
            onClick={handleSave}
          >
            {saving ? '저장 중...' : '저장하기'}
          </button>
        </div>
      )}

      <div className="sub-card">
        <h3 style={{ fontSize: 17, marginBottom: 12 }}>📖 우리 그룹 기도제목 ({visiblePrayers.length}건)</h3>
        {visiblePrayers.length === 0 ? (
          <p style={{ textAlign: 'center', color: '#64748b' }}>등록된 기도제목이 없습니다.</p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {visiblePrayers.map((p) => (
              <div
                key={p.id}
                style={{
                  padding: '12px 14px',
                  borderRadius: 8,
                  background: '#f8fafc',
                  border: '1px solid #e2e8f0',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6, fontSize: 13 }}>
                  <span>
                    <b style={{ color: '#1d4ed8' }}>{p.member_name}</b>{' '}
                    <span style={{ color: '#64748b' }}>({p.group_name})</span>
                  </span>
                  <span style={{ color: '#64748b' }}>
                    {p.prayer_date} · 작성: {p.author}
                  </span>
                </div>
                <div style={{ whiteSpace: 'pre-wrap', fontSize: 15, color: '#1e293b' }}>{p.content}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
