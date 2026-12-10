import React, { useEffect, useMemo, useState } from 'react';
import { supabase } from '../lib/supabase';
import { AppUser, AttendanceLog, Member, SortOption } from '../types';
import { getMeetingsForGroup, getTodayStr, isGroupMatch } from '../utils/format';

interface AttendanceTabProps {
  currentUser: AppUser;
  members: Member[];
  allGroups: string[];
  showToast: (msg: string) => void;
}

export const AttendanceTab: React.FC<AttendanceTabProps> = ({
  currentUser,
  members,
  allGroups,
  showToast,
}) => {
  const [attDate, setAttDate] = useState(getTodayStr());
  const [selectedGroup, setSelectedGroup] = useState('');
  const [sortOpt, setSortOpt] = useState<SortOption>('지속출석순');
  const [lockChecked, setLockChecked] = useState(false);

  const [existingLogs, setExistingLogs] = useState<AttendanceLog[]>([]);
  const [checkedKeys, setCheckedKeys] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);

  // 권한에 따른 선택 가능 소그룹 목록
  const selectableGroups = useMemo(() => {
    if (currentUser.role === 'admin' || currentUser.role === 'viewer') {
      return ['전체 보기', ...allGroups];
    }
    const mine = allGroups.filter((g) => currentUser.groups.some((ug) => isGroupMatch(ug, g)));
    if (mine.length > 1) return ['전체 보기', ...mine];
    if (mine.length === 1) return mine;
    return currentUser.groups.length > 0 ? currentUser.groups : allGroups;
  }, [currentUser, allGroups]);

  useEffect(() => {
    if (selectableGroups.length > 0 && !selectableGroups.includes(selectedGroup)) {
      setSelectedGroup(selectableGroups[0]);
    }
  }, [selectableGroups, selectedGroup]);

  // 선택한 날짜의 기존 출석 기록 불러오기
  const fetchDayAttendance = async (dateVal: string) => {
    if (!supabase || !dateVal) return;
    setLoading(true);
    try {
      const { data, error } = await supabase
        .from('attend_attendance_log')
        .select('*')
        .eq('att_date', dateVal);
      if (error) throw error;
      const rows = (data || []) as AttendanceLog[];
      setExistingLogs(rows);

      const nextSet = new Set<string>();
      rows.forEach((r) => {
        nextSet.add(`${r.member_name}||${r.meeting_name}`);
      });
      setCheckedKeys(nextSet);
      setLockChecked(false);
    } catch (err: unknown) {
      showToast('출석 기록 조회 실패: ' + (err instanceof Error ? err.message : '오류'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDayAttendance(attDate);
  }, [attDate]);

  const dayOfWeek = useMemo(() => {
    const [y, m, d] = attDate.split('-').map(Number);
    if (!y || !m || !d) return -1;
    return new Date(y, m - 1, d).getDay();
  }, [attDate]);

  const targetMeetings = useMemo(() => {
    if (dayOfWeek === -1) return [];
    if (selectedGroup && selectedGroup !== '전체 보기') {
      return getMeetingsForGroup(selectedGroup, dayOfWeek);
    }
    return getMeetingsForGroup('adult', dayOfWeek);
  }, [selectedGroup, dayOfWeek]);

  // 권한 및 소그룹 필터 + 정렬 적용
  const filteredMembers = useMemo(() => {
    let list = [...members];

    // 일반 인도자(leader)가 '전체 보기'(다중 소그룹) 선택 시 본인 담당 소그룹만 제한
    if (currentUser.role !== 'admin' && currentUser.role !== 'viewer') {
      list = list.filter((m) => currentUser.groups.some((ug) => isGroupMatch(ug, m.group_name)));
    }

    if (selectedGroup && selectedGroup !== '전체 보기') {
      list = list.filter((m) => isGroupMatch(m.group_name, selectedGroup));
    }

    const getAttCount = (name: string) =>
      targetMeetings.reduce(
        (acc, mtg) => (existingLogs.some((l) => l.member_name === name && l.meeting_name === mtg) ? acc + 1 : acc),
        0
      );

    list.sort((a, b) => {
      if (sortOpt === '지속출석순') {
        const aa = getAttCount(a.name) > 0 ? 1 : 0;
        const ba = getAttCount(b.name) > 0 ? 1 : 0;
        if (ba !== aa) return ba - aa;
        return a.name.localeCompare(b.name, 'ko');
      }
      if (sortOpt === '미출석순') {
        const aa = getAttCount(a.name) > 0 ? 1 : 0;
        const ba = getAttCount(b.name) > 0 ? 1 : 0;
        if (aa !== ba) return aa - ba;
        return a.name.localeCompare(b.name, 'ko');
      }
      if (sortOpt === '가족ID순') {
        const fa = a.family_id ?? 99999;
        const fb = b.family_id ?? 99999;
        return fa - fb || a.name.localeCompare(b.name, 'ko');
      }
      return a.name.localeCompare(b.name, 'ko');
    });

    return list;
  }, [members, currentUser, selectedGroup, sortOpt, targetMeetings, existingLogs]);

  const toggleCheck = (memberName: string, meeting: string) => {
    if (currentUser.role === 'viewer') return;
    const key = `${memberName}||${meeting}`;
    setCheckedKeys((prev) => {
      const next = new Set(prev);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return next;
    });
  };

  const handleSave = async () => {
    if (!supabase || currentUser.role === 'viewer') return;
    if (!lockChecked) return;
    setSaving(true);
    try {
      // 1. 덮어쓰기 대상(현재 날짜 + 대상 모임 + 표시 중인 성도들의 소그룹) 기존 기록 삭제
      const targetGroupsToClear =
        selectedGroup && selectedGroup !== '전체 보기'
          ? Array.from(new Set(filteredMembers.map((m) => m.group_name)))
          : Array.from(new Set(filteredMembers.map((m) => m.group_name)));

      if (targetGroupsToClear.length > 0 && targetMeetings.length > 0) {
        const { error: delErr } = await supabase
          .from('attend_attendance_log')
          .delete()
          .eq('att_date', attDate)
          .in('group_name', targetGroupsToClear)
          .in('meeting_name', targetMeetings);
        if (delErr) throw delErr;
      }

      // 2. 체크된 항목만 새로 삽입
      const rowsToInsert: AttendanceLog[] = [];
      filteredMembers.forEach((m) => {
        targetMeetings.forEach((mtg) => {
          if (checkedKeys.has(`${m.name}||${mtg}`)) {
            rowsToInsert.push({
              att_date: attDate,
              meeting_name: mtg,
              member_name: m.name,
              group_name: m.group_name,
              status: '출석',
            });
          }
        });
      });

      if (rowsToInsert.length > 0) {
        const { error: insErr } = await supabase.from('attend_attendance_log').insert(rowsToInsert);
        if (insErr) throw insErr;
      }

      showToast(`출석 ${rowsToInsert.length}건이 저장되었습니다!`);
      await fetchDayAttendance(attDate);
    } catch (err: unknown) {
      showToast('출석 저장 실패: ' + (err instanceof Error ? err.message : '오류'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 16 }}>📅 출석 체크</h2>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, marginBottom: 14 }}>
        <div style={{ flex: '1 1 160px' }}>
          <label style={{ display: 'block', fontSize: 13, fontWeight: 700, color: '#475569', marginBottom: 4 }}>
            날짜
          </label>
          <input
            type="date"
            className="form-input"
            value={attDate}
            onChange={(e) => setAttDate(e.target.value)}
          />
        </div>

        <div style={{ flex: '1 1 180px' }}>
          <label style={{ display: 'block', fontSize: 13, fontWeight: 700, color: '#475569', marginBottom: 4 }}>
            소속(그룹) 보기
          </label>
          <select
            className="form-select"
            value={selectedGroup}
            onChange={(e) => setSelectedGroup(e.target.value)}
          >
            {selectableGroups.map((g) => (
              <option key={g} value={g}>
                {g}
              </option>
            ))}
          </select>
        </div>

        <div style={{ flex: '1 1 180px' }}>
          <label style={{ display: 'block', fontSize: 13, fontWeight: 700, color: '#475569', marginBottom: 4 }}>
            정렬 옵션
          </label>
          <select
            className="form-select"
            value={sortOpt}
            onChange={(e) => setSortOpt(e.target.value as SortOption)}
          >
            <option value="지속출석순">지속 출석자 우선 (기본)</option>
            <option value="미출석순">오랫동안 미출석자 우선</option>
            <option value="이름순">이름순 (가나다)</option>
            <option value="가족ID순">가족ID 가족끼리</option>
          </select>
        </div>
      </div>

      {targetMeetings.length > 0 && (
        <div style={{ textAlign: 'center', color: '#64748b', fontSize: 14, marginBottom: 12 }}>
          체크 항목: <b>{targetMeetings.join(', ')}</b> (총 {filteredMembers.length}명)
        </div>
      )}

      {loading ? (
        <p style={{ textAlign: 'center', padding: 24 }}>데이터를 불러오는 중입니다... ⏳</p>
      ) : targetMeetings.length === 0 ? (
        <p style={{ textAlign: 'center', padding: 24, color: '#64748b' }}>
          선택하신 날짜(평일)에는 예정된 예배 모임이 없습니다. (주일·수요일·금요일을 선택해 주세요)
        </p>
      ) : filteredMembers.length === 0 ? (
        <p style={{ textAlign: 'center', padding: 24, color: '#64748b' }}>해당 소그룹에 등록된 명단이 없습니다.</p>
      ) : (
        <div style={{ overflowX: 'auto' }}>
          <table className="data-table" style={{ minWidth: 420 }}>
            <thead>
              <tr>
                <th>이름</th>
                {targetMeetings.map((mtg) => (
                  <th key={mtg}>{mtg}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filteredMembers.map((m) => (
                <tr key={m.id}>
                  <td style={{ fontWeight: 700, color: '#1e293b' }}>
                    {m.name}
                    <div style={{ fontSize: 11, color: '#64748b', fontWeight: 400 }}>{m.group_name}</div>
                  </td>
                  {targetMeetings.map((mtg) => {
                    const checked = checkedKeys.has(`${m.name}||${mtg}`);
                    return (
                      <td key={mtg}>
                        <input
                          type="checkbox"
                          checked={checked}
                          disabled={currentUser.role === 'viewer'}
                          onChange={() => toggleCheck(m.name, mtg)}
                          style={{ width: 22, height: 22, cursor: currentUser.role === 'viewer' ? 'not-allowed' : 'pointer' }}
                        />
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* 확인 체크박스 & 저장 버튼 바 */}
      {currentUser.role !== 'viewer' && targetMeetings.length > 0 && (
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginTop: 18,
            background: '#f8fafc',
            padding: '14px 18px',
            borderRadius: 8,
            border: '1px solid #e2e8f0',
            flexWrap: 'wrap',
            gap: 12,
          }}
        >
          <label style={{ display: 'flex', alignItems: 'center', gap: 10, cursor: 'pointer', fontSize: 14, fontWeight: 700 }}>
            <input
              type="checkbox"
              checked={lockChecked}
              onChange={(e) => setLockChecked(e.target.checked)}
              style={{ width: 18, height: 18, cursor: 'pointer' }}
            />
            입력한 출석 내용이 정확한지 확인하셨습니까?
          </label>
          <button
            type="button"
            className="btn-primary"
            disabled={!lockChecked || saving}
            onClick={handleSave}
          >
            {saving ? '저장 중...' : lockChecked ? '💾 출석 저장하기' : '🔒 출석 저장하기'}
          </button>
        </div>
      )}
    </div>
  );
};
