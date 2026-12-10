import React, { useEffect, useState } from 'react';
import * as XLSX from 'xlsx';
import { supabase } from '../lib/supabase';
import { AttendanceLog } from '../types';
import { normalizeDateStr } from '../utils/format';

interface AdminUserRow {
  id: number;
  username: string | null;
  name: string;
  role: 'admin' | 'leader' | 'viewer';
  assigned_groups: string;
}

interface AdminTabProps {
  onRefresh: () => Promise<void>;
  showToast: (msg: string) => void;
}

export const AdminTab: React.FC<AdminTabProps> = ({ onRefresh, showToast }) => {
  const [users, setUsers] = useState<AdminUserRow[]>([]);
  const [editedUsers, setEditedUsers] = useState<Record<number, AdminUserRow>>({});
  const [newName, setNewName] = useState('');
  const [newRole, setNewRole] = useState<'admin' | 'leader' | 'viewer'>('leader');
  const [newGroups, setNewGroups] = useState('');

  // 2027년 초기화 상태
  const [resetTargets, setResetTargets] = useState<{
    attendance: boolean;
    prayer: boolean;
    reports: boolean;
    members: boolean;
  }>({
    attendance: true,
    prayer: false,
    reports: false,
    members: false,
  });
  const [resetConfirmText, setResetConfirmText] = useState('');
  const [resetting, setResetting] = useState(false);

  const loadUsers = async () => {
    if (!supabase) return;
    const { data, error } = await supabase
      .from('attend_users')
      .select('id, username, name, role, assigned_groups')
      .order('id', { ascending: true });
    if (error) {
      showToast('사용자 목록 조회 오류: ' + error.message);
      return;
    }
    setUsers((data || []) as AdminUserRow[]);
  };

  useEffect(() => {
    loadUsers();
  }, []);

  const handleAddUser = async () => {
    if (!supabase || !newName.trim()) {
      showToast('이름을 입력해 주세요.');
      return;
    }
    const { error } = await supabase.from('attend_users').insert({
      name: newName.trim(),
      role: newRole,
      assigned_groups: newGroups.trim(),
    });
    if (error) {
      showToast('추가 실패: ' + error.message);
      return;
    }
    setNewName('');
    setNewGroups('');
    showToast('사전 등록 사용자가 추가되었습니다.');
    await loadUsers();
  };

  const updateUserCell = (u: AdminUserRow, field: keyof AdminUserRow, value: string) => {
    const base = editedUsers[u.id] ?? { ...u };
    setEditedUsers((prev) => ({
      ...prev,
      [u.id]: { ...base, [field]: value },
    }));
  };

  const handleSaveUsers = async () => {
    if (!supabase) return;
    const list = Object.values(editedUsers);
    if (list.length === 0) return;
    for (const u of list) {
      const { error } = await supabase
        .from('attend_users')
        .update({
          name: u.name.trim(),
          role: u.role,
          assigned_groups: u.assigned_groups.trim(),
        })
        .eq('id', u.id);
      if (error) {
        showToast('저장 실패: ' + error.message);
        return;
      }
    }
    setEditedUsers({});
    showToast(`${list.length}명의 권한 정보가 저장되었습니다.`);
    await loadUsers();
  };

  const handleResetPassword = async (id: number, name: string) => {
    if (!supabase) return;
    const { error } = await supabase
      .from('attend_users')
      .update({ username: null, password_text: null })
      .eq('id', id);
    if (error) {
      showToast('초기화 실패: ' + error.message);
      return;
    }
    showToast(`${name} 님의 가입 정보(아이디/비번)를 초기화했습니다. 다시 회원가입할 수 있습니다.`);
    await loadUsers();
  };

  // 과거 출석 기록 엑셀 업로드 (2026 더미 테스트용)
  const handleAttendanceExcelUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !supabase) return;
    try {
      const buf = await file.arrayBuffer();
      const wb = XLSX.read(buf, { type: 'array', cellDates: true });
      const sheet = wb.Sheets[wb.SheetNames[0]];
      const rows = XLSX.utils.sheet_to_json<Record<string, unknown>>(sheet, { defval: '' });

      const payload: AttendanceLog[] = rows
        .map((r) => ({
          att_date: normalizeDateStr(r['날짜'] ?? r['att_date']),
          meeting_name: String(r['모임명'] ?? r['meeting_name'] ?? '').trim(),
          member_name: String(r['이름'] ?? r['member_name'] ?? '').trim(),
          group_name: String(r['소그룹'] ?? r['group_name'] ?? '').trim(),
          status: String(r['출석여부'] ?? r['status'] ?? '출석').trim() || '출석',
        }))
        .filter((x) => x.att_date && x.meeting_name && x.member_name);

      if (payload.length === 0) {
        showToast('업로드할 유효한 출석 행이 없습니다.');
        return;
      }

      const { error } = await supabase
        .from('attend_attendance_log')
        .upsert(payload, { onConflict: 'att_date,meeting_name,member_name,group_name', ignoreDuplicates: true });
      if (error) throw error;
      showToast(`기존 출석 기록 ${payload.length}건이 이관되었습니다.`);
    } catch (err: unknown) {
      showToast('출석 이관 오류: ' + (err instanceof Error ? err.message : '오류'));
    }
  };

  // 2027년 데이터 선택 초기화
  const handleResetData = async () => {
    if (!supabase) return;
    if (resetConfirmText.trim() !== '초기화') {
      showToast('확인란에 정확히 "초기화"라고 입력해 주세요.');
      return;
    }
    const targets = Object.entries(resetTargets)
      .filter(([, v]) => v)
      .map(([k]) => k);
    if (targets.length === 0) {
      showToast('초기화할 항목을 하나 이상 선택해 주세요.');
      return;
    }
    setResetting(true);
    try {
      const { error } = await supabase.rpc('attend_reset_data', { p_targets: targets });
      if (error) throw error;
      setResetConfirmText('');
      showToast('선택한 데이터가 깨끗하게 초기화되었습니다!');
      await onRefresh();
    } catch (err: unknown) {
      showToast('초기화 실패: ' + (err instanceof Error ? err.message : '오류'));
    } finally {
      setResetting(false);
    }
  };

  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 18 }}>🛠️ 관리자 전용 설정 &amp; 데이터 관리</h2>

      {/* 1. 교사/사용자 권한 표 편집 */}
      <div className="sub-card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
          <h3 style={{ margin: 0, fontSize: 18 }}>👤 사용자 및 권한 표 편집</h3>
          {Object.keys(editedUsers).length > 0 && (
            <button type="button" className="btn-success" onClick={handleSaveUsers}>
              💾 권한 변경사항 저장 ({Object.keys(editedUsers).length}건)
            </button>
          )}
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 12 }}>
          <input
            className="form-input"
            style={{ flex: '1 1 120px' }}
            placeholder="이름 (예: 김교사)"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
          />
          <select
            className="form-select"
            style={{ flex: '0 0 120px' }}
            value={newRole}
            onChange={(e) => setNewRole(e.target.value as 'admin' | 'leader' | 'viewer')}
          >
            <option value="leader">leader (인도자)</option>
            <option value="admin">admin (관리자)</option>
            <option value="viewer">viewer (열람전용)</option>
          </select>
          <input
            className="form-input"
            style={{ flex: '1.5 1 180px' }}
            placeholder="담당소그룹 (예: ①조 사랑, ②조 희락)"
            value={newGroups}
            onChange={(e) => setNewGroups(e.target.value)}
          />
          <button type="button" className="btn-primary" onClick={handleAddUser}>
            + 교사 등록
          </button>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table className="data-table" style={{ minWidth: 640 }}>
            <thead>
              <tr>
                <th>이름</th>
                <th>가입 아이디</th>
                <th>역할</th>
                <th>담당 소그룹 (쉼표 구분)</th>
                <th>관리</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => {
                const row = editedUsers[u.id] ?? u;
                return (
                  <tr key={u.id} style={{ background: editedUsers[u.id] ? '#eff6ff' : '#ffffff' }}>
                    <td>
                      <input
                        className="form-input"
                        style={{ padding: '5px 8px', fontSize: 13 }}
                        value={row.name}
                        onChange={(e) => updateUserCell(u, 'name', e.target.value)}
                      />
                    </td>
                    <td style={{ fontSize: 13, color: row.username ? '#1e293b' : '#94a3b8' }}>
                      {row.username || '(미가입)'}
                    </td>
                    <td>
                      <select
                        className="form-select"
                        style={{ padding: '5px 6px', fontSize: 13 }}
                        value={row.role}
                        onChange={(e) => updateUserCell(u, 'role', e.target.value)}
                      >
                        <option value="leader">leader</option>
                        <option value="admin">admin</option>
                        <option value="viewer">viewer</option>
                      </select>
                    </td>
                    <td>
                      <input
                        className="form-input"
                        style={{ padding: '5px 8px', fontSize: 13 }}
                        value={row.assigned_groups || ''}
                        onChange={(e) => updateUserCell(u, 'assigned_groups', e.target.value)}
                      />
                    </td>
                    <td>
                      {u.username && (
                        <button
                          type="button"
                          className="btn-secondary"
                          style={{ padding: '4px 8px', fontSize: 12 }}
                          onClick={() => handleResetPassword(u.id, u.name)}
                        >
                          가입 초기화
                        </button>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* 2. 과거 출석 기록 일괄 업로드 (2026 테스트용) */}
      <div className="sub-card">
        <h3 style={{ fontSize: 18, marginBottom: 8 }}>📥 기존 출석 기록(attendance_log) 엑셀 이관</h3>
        <p style={{ fontSize: 13, color: '#64748b', marginTop: 0 }}>
          구글 시트의 <code>attendance_log</code> 시트를 <code>.xlsx</code>로 내려받아 올리면, 과거 데이터로 통계·출석 기능을 테스트할 수 있습니다.
        </p>
        <input type="file" accept=".xlsx,.xls,.csv" onChange={handleAttendanceExcelUpload} />
      </div>

      {/* 3. 2027년 새 출발 선택 초기화 */}
      <div className="sub-card" style={{ border: '1px solid #fecaca', background: '#fef2f2' }}>
        <h3 style={{ fontSize: 18, color: '#dc2626', marginBottom: 8 }}>🧹 2027년 새 출발 (테스트 데이터 초기화)</h3>
        <p style={{ fontSize: 13, color: '#7f1d1d', marginTop: 0 }}>
          2026년 더미 데이터로 테스트를 마친 뒤, 아래에서 비우고 싶은 항목만 골라 원클릭으로 초기화할 수 있습니다. (사용자 계정은 유지됩니다)
        </p>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 14, marginBottom: 12, fontSize: 14, fontWeight: 700 }}>
          <label style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={resetTargets.attendance}
              onChange={(e) => setResetTargets((p) => ({ ...p, attendance: e.target.checked }))}
            />
            출석 기록 (권장)
          </label>
          <label style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={resetTargets.prayer}
              onChange={(e) => setResetTargets((p) => ({ ...p, prayer: e.target.checked }))}
            />
            기도제목
          </label>
          <label style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={resetTargets.reports}
              onChange={(e) => setResetTargets((p) => ({ ...p, reports: e.target.checked }))}
            />
            사역 보고
          </label>
          <label style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
            <input
              type="checkbox"
              checked={resetTargets.members}
              onChange={(e) => setResetTargets((p) => ({ ...p, members: e.target.checked }))}
            />
            교인 명단 전체
          </label>
        </div>

        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center' }}>
          <input
            className="form-input"
            style={{ maxWidth: 240 }}
            placeholder='확인을 위해 "초기화" 입력'
            value={resetConfirmText}
            onChange={(e) => setResetConfirmText(e.target.value)}
          />
          <button
            type="button"
            className="btn-danger"
            disabled={resetting || resetConfirmText.trim() !== '초기화'}
            onClick={handleResetData}
          >
            {resetting ? '초기화 중...' : '선택 항목 초기화 실행'}
          </button>
        </div>
      </div>
    </div>
  );
};
