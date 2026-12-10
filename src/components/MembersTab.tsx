import React, { useEffect, useMemo, useState } from 'react';
import * as XLSX from 'xlsx';
import { supabase } from '../lib/supabase';
import { AppUser, Member } from '../types';
import {
  formatBirthForStorage,
  formatPhoneForStorage,
  getErrorMessage,
  isGroupMatch,
  resolveCanonicalGroup,
} from '../utils/format';
import { readSpreadsheetRows } from '../utils/spreadsheet';

interface MembersTabProps {
  currentUser: AppUser;
  members: Member[];
  allGroups: string[];
  onRefresh: () => Promise<void>;
  showToast: (msg: string) => void;
}

interface MemberFormState {
  id: number | null;
  name: string;
  gender: string;
  group_name: string;
  customGroup: string;
  birth_date: string;
  is_lunar: string;
  phone: string;
  family_id: string;
  role_note: string;
  address: string;
}

const EMPTY_FORM: MemberFormState = {
  id: null,
  name: '',
  gender: '여',
  group_name: '',
  customGroup: '',
  birth_date: '',
  is_lunar: '양력',
  phone: '',
  family_id: '',
  role_note: '',
  address: '',
};

export const MembersTab: React.FC<MembersTabProps> = ({
  currentUser,
  members,
  allGroups,
  onRefresh,
  showToast,
}) => {
  const [selectedGroup, setSelectedGroup] = useState('전체 보기');
  const [sheetEditMode, setSheetEditMode] = useState(false);
  const [editedRows, setEditedRows] = useState<Record<number, Member>>({});
  const [savingSheet, setSavingSheet] = useState(false);

  // 개별 모달
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState<MemberFormState>(EMPTY_FORM);
  const [savingModal, setSavingModal] = useState(false);
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);

  // 엑셀 업로드 모달
  const [uploadModalOpen, setUploadModalOpen] = useState(false);
  const [uploadPreview, setUploadPreview] = useState<Omit<Member, 'id'>[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState('');

  const isReadOnly = currentUser.role === 'viewer';

  const selectableGroups = useMemo(() => {
    if (currentUser.role === 'admin' || currentUser.role === 'viewer') {
      return ['전체 보기', ...allGroups];
    }
    const mine = allGroups.filter((g) => currentUser.groups.some((ug) => isGroupMatch(ug, g)));
    if (mine.length > 1) return ['전체 보기', ...mine];
    if (mine.length === 1) return mine;
    return ['전체 보기', ...allGroups];
  }, [currentUser, allGroups]);

  useEffect(() => {
    if (selectableGroups.length > 0 && !selectableGroups.includes(selectedGroup)) {
      setSelectedGroup(selectableGroups[0]);
    }
  }, [selectableGroups, selectedGroup]);

  const filteredMembers = useMemo(() => {
    let list = [...members];
    if (selectedGroup !== '전체 보기') {
      list = list.filter((m) => isGroupMatch(m.group_name, selectedGroup));
    }
    return list.sort((a, b) => a.group_name.localeCompare(b.group_name, 'ko') || a.name.localeCompare(b.name, 'ko'));
  }, [members, selectedGroup]);

  const nextFamId = useMemo(() => {
    const maxId = members.reduce((max, m) => Math.max(max, m.family_id || 0), 0);
    return maxId + 1;
  }, [members]);

  // 표 편집 모드 시작/변경
  const startSheetEdit = () => {
    setEditedRows({});
    setSheetEditMode(true);
  };

  const updateCell = (member: Member, field: keyof Member, value: string) => {
    const base = editedRows[member.id] ?? { ...member };
    const updated: Member = {
      ...base,
      [field]: field === 'family_id' ? (value === '' ? null : parseInt(value, 10) || null) : value,
    };
    setEditedRows((prev) => ({ ...prev, [member.id]: updated }));
  };

  const saveSheetChanges = async () => {
    if (!supabase) return;
    const changed = Object.values(editedRows);
    if (changed.length === 0) {
      setSheetEditMode(false);
      return;
    }
    setSavingSheet(true);
    try {
      for (const row of changed) {
        const { error } = await supabase
          .from('attend_members')
          .update({
            name: row.name.trim(),
            gender: row.gender.trim(),
            birth_date: formatBirthForStorage(row.birth_date),
            is_lunar: row.is_lunar.trim() || '양력',
            phone: formatPhoneForStorage(row.phone),
            address: row.address.trim(),
            family_id: row.family_id,
            group_name: resolveCanonicalGroup(row.group_name, allGroups),
            role_note: row.role_note.trim(),
            updated_at: new Date().toISOString(),
          })
          .eq('id', row.id);
        if (error) throw error;
      }
      showToast(`${changed.length}명의 명단이 일괄 저장되었습니다!`);
      setEditedRows({});
      setSheetEditMode(false);
      await onRefresh();
    } catch (err: unknown) {
      showToast('일괄 저장 실패: ' + getErrorMessage(err));
    } finally {
      setSavingSheet(false);
    }
  };

  // 개별 모달 열기
  const openAddModal = () => {
    const defaultGrp =
      selectedGroup !== '전체 보기'
        ? selectedGroup
        : currentUser.groups[0] || allGroups[0] || '';
    setForm({
      ...EMPTY_FORM,
      group_name: defaultGrp,
      family_id: String(nextFamId),
    });
    setModalOpen(true);
  };

  const openEditModal = (m: Member) => {
    const inList = allGroups.includes(m.group_name);
    setForm({
      id: m.id,
      name: m.name,
      gender: m.gender || '여',
      group_name: inList ? m.group_name : '__custom__',
      customGroup: inList ? '' : m.group_name,
      birth_date: m.birth_date || '',
      is_lunar: m.is_lunar || '양력',
      phone: m.phone || '',
      family_id: m.family_id ? String(m.family_id) : '',
      role_note: m.role_note || '',
      address: m.address || '',
    });
    setModalOpen(true);
  };

  const handleSaveModal = async () => {
    if (!supabase) return;
    const finalGroup = form.group_name === '__custom__' ? form.customGroup.trim() : form.group_name.trim();
    if (!form.name.trim() || !finalGroup) {
      showToast('이름과 소그룹은 필수 입력입니다.');
      return;
    }
    setSavingModal(true);
    try {
      const payload = {
        name: form.name.trim(),
        gender: form.gender,
        birth_date: formatBirthForStorage(form.birth_date),
        is_lunar: form.is_lunar || '양력',
        phone: formatPhoneForStorage(form.phone),
        address: form.address.trim(),
        family_id: form.family_id ? parseInt(form.family_id, 10) : null,
        group_name: resolveCanonicalGroup(finalGroup, allGroups),
        role_note: form.role_note.trim(),
        updated_at: new Date().toISOString(),
      };

      if (form.id) {
        const { error } = await supabase.from('attend_members').update(payload).eq('id', form.id);
        if (error) throw error;
        showToast('성도 정보가 수정되었습니다.');
      } else {
        const { error } = await supabase.from('attend_members').insert(payload);
        if (error) throw error;
        showToast('새 성도가 등록되었습니다.');
      }
      setModalOpen(false);
      await onRefresh();
    } catch (err: unknown) {
      showToast('저장 실패: ' + getErrorMessage(err));
    } finally {
      setSavingModal(false);
    }
  };

  const handleDeleteMember = async (id: number) => {
    if (!supabase) return;
    try {
      const { error } = await supabase.from('attend_members').delete().eq('id', id);
      if (error) throw error;
      setConfirmDeleteId(null);
      showToast('명단에서 삭제되었습니다.');
      await onRefresh();
    } catch (err: unknown) {
      showToast('삭제 실패: ' + getErrorMessage(err));
    }
  };

  // 엑셀 내려받기
  const handleDownloadMembersExcel = () => {
    const rows = filteredMembers.map((m) => ({
      이름: m.name,
      성별: m.gender,
      생일: m.birth_date,
      음양: m.is_lunar,
      전화번호: m.phone,
      주소: m.address,
      가족ID: m.family_id ?? '',
      소그룹: m.group_name,
      '직분/비고': m.role_note,
    }));
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, XLSX.utils.json_to_sheet(rows), '명단');
    XLSX.writeFile(wb, `회정교회_명단_${selectedGroup}.xlsx`);
    showToast('명단 엑셀 파일이 다운로드되었습니다.');
  };

  // 샘플 양식 다운로드
  const handleDownloadTemplate = () => {
    const sample = [
      {
        이름: '홍길동',
        성별: '남',
        생일: '1980. 5. 15',
        음양: '양력',
        전화번호: '010-1234-5678',
        주소: '경기도 양주시 ...',
        가족ID: 1,
        소그룹: '①조 사랑',
        '직분/비고': '집사',
      },
    ];
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, XLSX.utils.json_to_sheet(sample), '명단양식');
    XLSX.writeFile(wb, '회정교회_명단_업로드양식.xlsx');
  };

  // 엑셀 파일 읽기
  const handleExcelFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploadError('');
    try {
      const { sheetName, rows: rawRows } = await readSpreadsheetRows(file, ['members', '명단']);

      const cleanText = (v: unknown) => String(v || '').replace(/\u0000/g, '').trim();

      const parsed: Omit<Member, 'id'>[] = rawRows
        .map((r) => {
          const getCol = (keys: string[]) => {
            for (const k of Object.keys(r)) {
              const trimmed = k.trim().toLowerCase();
              if (keys.some((cand) => trimmed === cand || trimmed.includes(cand))) {
                return r[k];
              }
            }
            return '';
          };
          const name = cleanText(getCol(['이름', 'name']));
          const groupRaw = cleanText(getCol(['소그룹', '구역', '조', 'group']));
          const lunarRaw = cleanText(getCol(['음양', '음/양', '음력', '음', 'lunar']));
          const lunarLower = lunarRaw.toLowerCase();
          const isLunar =
            lunarRaw !== '' &&
            !lunarRaw.includes('양') &&
            lunarLower !== 'x' &&
            lunarLower !== 'n' &&
            lunarLower !== 'no' &&
            lunarLower !== 'false';
          const famRaw = cleanText(getCol(['가족id', '가족', 'famid']));
          const parsedFam = famRaw ? parseInt(famRaw.replace(/[^0-9-]/g, ''), 10) : NaN;
          const safeFamId =
            Number.isInteger(parsedFam) && parsedFam >= 0 && parsedFam <= 2147483647 ? parsedFam : null;

          return {
            name,
            gender: cleanText(getCol(['성별', 'gender'])),
            birth_date: formatBirthForStorage(getCol(['생일', '생년월일', 'birth'])),
            is_lunar: isLunar ? '음력' : '양력',
            phone: formatPhoneForStorage(getCol(['전화번호', '연락처', 'phone'])),
            address: cleanText(getCol(['주소', 'address'])),
            family_id: safeFamId,
            group_name: resolveCanonicalGroup(groupRaw, allGroups),
            role_note: cleanText(getCol(['직분', '비고', 'role', 'note'])),
          };
        })
        .filter((item) => item.name !== '');

      setUploadPreview(parsed);
      if (parsed.length === 0) {
        showToast('읽어온 행이 없습니다. "이름" 열이 포함되어 있는지 확인해 주세요.');
      } else {
        showToast(`'${sheetName}' 시트에서 ${parsed.length}명을 불러왔습니다. 미리보기 확인 후 등록해 주세요.`);
      }
    } catch (err: unknown) {
      const msg = getErrorMessage(err, '파일 형식 확인');
      setUploadError(msg);
      showToast('엑셀 읽기 오류: ' + msg);
    }
  };

  const handleConfirmUpload = async () => {
    if (!supabase || uploadPreview.length === 0) return;
    setUploading(true);
    setUploadError('');
    try {
      const chunkSize = 100;
      for (let i = 0; i < uploadPreview.length; i += chunkSize) {
        const chunk = uploadPreview.slice(i, i + chunkSize);
        const { error } = await supabase.from('attend_members').insert(chunk);
        if (error) throw error;
      }
      showToast(`${uploadPreview.length}명의 명단이 일괄 등록되었습니다!`);
      setUploadPreview([]);
      setUploadModalOpen(false);
      await onRefresh();
    } catch (err: unknown) {
      const msg = getErrorMessage(err);
      setUploadError(msg);
      showToast('업로드 실패: ' + msg);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 16 }}>👥 명단 관리</h2>

      <div style={{ display: 'flex', gap: 14, marginBottom: 14, flexWrap: 'wrap' }}>
        <div className="sub-card" style={{ flex: 1, minWidth: 160, textAlign: 'center', marginBottom: 0 }}>
          <div style={{ fontSize: 13, color: '#64748b' }}>총 인원</div>
          <div style={{ fontSize: 24, fontWeight: 700, color: '#2563eb' }}>{filteredMembers.length}명</div>
        </div>
        <div className="sub-card" style={{ flex: 1, minWidth: 160, textAlign: 'center', marginBottom: 0 }}>
          <div style={{ fontSize: 13, color: '#64748b' }}>새 가족 등록 추천 ID</div>
          <div style={{ fontSize: 24, fontWeight: 700, color: '#10b981' }}>{nextFamId}</div>
        </div>
      </div>

      <p style={{ fontSize: 13, color: '#64748b', marginBottom: 14 }}>
        💡 동일한 가족은 <b>가족ID</b>를 같게 입력해 주세요. 아래 <b>표 편집 모드</b>를 켜면 구글 시트처럼 셀을 클릭해 바로 수정할 수 있습니다.
      </p>

      {/* 상단 제어 바 */}
      <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 10, marginBottom: 14 }}>
        <select
          className="form-select"
          style={{ width: 200 }}
          value={selectedGroup}
          onChange={(e) => setSelectedGroup(e.target.value)}
        >
          {selectableGroups.map((g) => (
            <option key={g} value={g}>
              {g}
            </option>
          ))}
        </select>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
          <button type="button" className="btn-secondary" onClick={handleDownloadMembersExcel}>
            📥 명단 엑셀 다운
          </button>

          {!isReadOnly && (
            <>
              <button
                type="button"
                className="btn-secondary"
                onClick={() => {
                  setUploadPreview([]);
                  setUploadError('');
                  setUploadModalOpen(true);
                }}
              >
                📤 엑셀 일괄 업로드
              </button>

              {!sheetEditMode ? (
                <button type="button" className="btn-secondary" onClick={startSheetEdit}>
                  📝 표 편집 모드
                </button>
              ) : (
                <>
                  <button type="button" className="btn-success" onClick={saveSheetChanges} disabled={savingSheet}>
                    {savingSheet ? '저장 중...' : `💾 변경사항 일괄 저장 (${Object.keys(editedRows).length}건)`}
                  </button>
                  <button
                    type="button"
                    className="btn-secondary"
                    onClick={() => {
                      setEditedRows({});
                      setSheetEditMode(false);
                    }}
                  >
                    편집 취소
                  </button>
                </>
              )}

              <button type="button" className="btn-primary" onClick={openAddModal}>
                + 새 인원 추가
              </button>
            </>
          )}
        </div>
      </div>

      {/* 명단 테이블 */}
      <div style={{ overflowX: 'auto' }}>
        <table className="data-table" style={{ minWidth: 780 }}>
          <thead>
            <tr>
              <th>이름</th>
              <th>성별</th>
              <th>생일</th>
              <th>음/양</th>
              <th>전화번호</th>
              <th>소그룹</th>
              <th>직분/비고</th>
              <th>가족ID</th>
              {!isReadOnly && !sheetEditMode && <th>관리</th>}
            </tr>
          </thead>
          <tbody>
            {filteredMembers.map((m) => {
              const row = editedRows[m.id] ?? m;
              const isDirty = Boolean(editedRows[m.id]);

              if (sheetEditMode) {
                return (
                  <tr key={m.id} style={{ background: isDirty ? '#eff6ff' : '#ffffff' }}>
                    <td>
                      <input
                        className="form-input"
                        style={{ padding: '5px 6px', fontSize: 13 }}
                        value={row.name}
                        onChange={(e) => updateCell(m, 'name', e.target.value)}
                      />
                    </td>
                    <td>
                      <select
                        className="form-select"
                        style={{ padding: '5px 4px', fontSize: 13 }}
                        value={row.gender}
                        onChange={(e) => updateCell(m, 'gender', e.target.value)}
                      >
                        <option value="여">여</option>
                        <option value="남">남</option>
                      </select>
                    </td>
                    <td>
                      <input
                        className="form-input"
                        style={{ padding: '5px 6px', fontSize: 13, width: 115 }}
                        value={row.birth_date}
                        onChange={(e) => updateCell(m, 'birth_date', e.target.value)}
                      />
                    </td>
                    <td>
                      <select
                        className="form-select"
                        style={{ padding: '5px 4px', fontSize: 13 }}
                        value={row.is_lunar || '양력'}
                        onChange={(e) => updateCell(m, 'is_lunar', e.target.value)}
                      >
                        <option value="양력">양력</option>
                        <option value="음력">음력</option>
                      </select>
                    </td>
                    <td>
                      <input
                        className="form-input"
                        style={{ padding: '5px 6px', fontSize: 13, width: 125 }}
                        value={row.phone}
                        onChange={(e) => updateCell(m, 'phone', e.target.value)}
                      />
                    </td>
                    <td>
                      <input
                        className="form-input"
                        style={{ padding: '5px 6px', fontSize: 13, width: 110 }}
                        value={row.group_name}
                        onChange={(e) => updateCell(m, 'group_name', e.target.value)}
                      />
                    </td>
                    <td>
                      <input
                        className="form-input"
                        style={{ padding: '5px 6px', fontSize: 13, width: 95 }}
                        value={row.role_note}
                        onChange={(e) => updateCell(m, 'role_note', e.target.value)}
                      />
                    </td>
                    <td>
                      <input
                        type="number"
                        className="form-input"
                        style={{ padding: '5px 6px', fontSize: 13, width: 64 }}
                        value={row.family_id ?? ''}
                        onChange={(e) => updateCell(m, 'family_id', e.target.value)}
                      />
                    </td>
                  </tr>
                );
              }

              return (
                <tr key={m.id}>
                  <td style={{ fontWeight: 700 }}>{m.name}</td>
                  <td>{m.gender}</td>
                  <td>{m.birth_date}</td>
                  <td>
                    <span
                      style={{
                        background: m.is_lunar === '음력' ? '#fef3c7' : '#e0f2fe',
                        color: m.is_lunar === '음력' ? '#b45309' : '#0369a1',
                        fontSize: 12,
                        padding: '2px 8px',
                        borderRadius: 10,
                        fontWeight: 700,
                      }}
                    >
                      {m.is_lunar || '양력'}
                    </span>
                  </td>
                  <td>{m.phone}</td>
                  <td>{m.group_name}</td>
                  <td>{m.role_note}</td>
                  <td>{m.family_id ?? '-'}</td>
                  {!isReadOnly && (
                    <td>
                      <div style={{ display: 'flex', gap: 4, justifyContent: 'center' }}>
                        <button
                          type="button"
                          className="btn-secondary"
                          style={{ padding: '4px 8px', fontSize: 12 }}
                          onClick={() => openEditModal(m)}
                        >
                          수정
                        </button>
                        {confirmDeleteId === m.id ? (
                          <button
                            type="button"
                            className="btn-danger"
                            style={{ padding: '4px 8px', fontSize: 12 }}
                            onClick={() => handleDeleteMember(m.id)}
                          >
                            확정
                          </button>
                        ) : (
                          <button
                            type="button"
                            className="btn-danger"
                            style={{ padding: '4px 8px', fontSize: 12 }}
                            onClick={() => setConfirmDeleteId(m.id)}
                          >
                            삭제
                          </button>
                        )}
                      </div>
                    </td>
                  )}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* 개별 추가/수정 모달 */}
      {modalOpen && (
        <div className="modal-backdrop" onClick={() => setModalOpen(false)}>
          <div className="modal-box" onClick={(e) => e.stopPropagation()}>
            <h3 style={{ textAlign: 'left', marginBottom: 14 }}>{form.id ? '성도 정보 수정' : '새 인원 추가'}</h3>

            <div style={{ display: 'flex', gap: 10, marginBottom: 10 }}>
              <div style={{ flex: 1.3 }}>
                <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>이름 *</label>
                <input
                  className="form-input"
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                />
              </div>
              <div style={{ flex: 0.7 }}>
                <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>성별</label>
                <select
                  className="form-select"
                  value={form.gender}
                  onChange={(e) => setForm({ ...form, gender: e.target.value })}
                >
                  <option value="여">여</option>
                  <option value="남">남</option>
                </select>
              </div>
            </div>

            <div style={{ marginBottom: 10 }}>
              <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>소그룹 *</label>
              <select
                className="form-select"
                value={form.group_name}
                onChange={(e) => setForm({ ...form, group_name: e.target.value })}
              >
                {allGroups.map((g) => (
                  <option key={g} value={g}>
                    {g}
                  </option>
                ))}
                <option value="__custom__">+ 새 소그룹 직접 입력</option>
              </select>
              {form.group_name === '__custom__' && (
                <input
                  className="form-input"
                  style={{ marginTop: 6 }}
                  placeholder="새 소그룹명 입력"
                  value={form.customGroup}
                  onChange={(e) => setForm({ ...form, customGroup: e.target.value })}
                />
              )}
            </div>

            <div style={{ display: 'flex', gap: 10, marginBottom: 10 }}>
              <div style={{ flex: 1.4 }}>
                <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>생일 (6자리/8자리 자동변환)</label>
                <input
                  className="form-input"
                  placeholder="예: 711103 또는 1999. 9. 1"
                  value={form.birth_date}
                  onChange={(e) => setForm({ ...form, birth_date: e.target.value })}
                />
              </div>
              <div style={{ flex: 0.8 }}>
                <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>음력/양력</label>
                <select
                  className="form-select"
                  value={form.is_lunar}
                  onChange={(e) => setForm({ ...form, is_lunar: e.target.value })}
                >
                  <option value="양력">양력</option>
                  <option value="음력">음력</option>
                </select>
              </div>
            </div>

            <div style={{ display: 'flex', gap: 10, marginBottom: 10 }}>
              <div style={{ flex: 1.2 }}>
                <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>전화번호</label>
                <input
                  className="form-input"
                  placeholder="010-0000-0000"
                  value={form.phone}
                  onChange={(e) => setForm({ ...form, phone: e.target.value })}
                />
              </div>
              <div style={{ flex: 0.8 }}>
                <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>가족ID</label>
                <input
                  type="number"
                  className="form-input"
                  value={form.family_id}
                  onChange={(e) => setForm({ ...form, family_id: e.target.value })}
                />
              </div>
            </div>

            <div style={{ marginBottom: 10 }}>
              <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>직분 / 비고</label>
              <input
                className="form-input"
                placeholder="예: 성도, 집사, 청년 등"
                value={form.role_note}
                onChange={(e) => setForm({ ...form, role_note: e.target.value })}
              />
            </div>

            <div style={{ marginBottom: 16 }}>
              <label style={{ fontSize: 12, color: '#475569', fontWeight: 700 }}>주소 (선택)</label>
              <input
                className="form-input"
                value={form.address}
                onChange={(e) => setForm({ ...form, address: e.target.value })}
              />
            </div>

            <div style={{ display: 'flex', gap: 10 }}>
              <button
                type="button"
                className="btn-primary"
                style={{ flex: 1 }}
                disabled={savingModal}
                onClick={handleSaveModal}
              >
                {savingModal ? '저장 중...' : '저장'}
              </button>
              <button type="button" className="btn-secondary" style={{ flex: 1 }} onClick={() => setModalOpen(false)}>
                취소
              </button>
            </div>
          </div>
        </div>
      )}

      {/* 엑셀 일괄 업로드 모달 */}
      {uploadModalOpen && (
        <div className="modal-backdrop" onClick={() => setUploadModalOpen(false)}>
          <div className="modal-box" style={{ maxWidth: 700 }} onClick={(e) => e.stopPropagation()}>
            <h3 style={{ textAlign: 'left', marginBottom: 8 }}>📤 명단 엑셀 일괄 업로드</h3>
            <p style={{ fontSize: 13, color: '#64748b', marginTop: 0 }}>
              구글 시트에서 내려받은 <code>.xlsx</code> 또는 <code>.csv</code> 파일을 그대로 올리시면 생일·전화번호(`010` 앞자리)·소그룹을 자동 정리해 등록합니다.
            </p>

            <div style={{ display: 'flex', gap: 10, marginBottom: 14, flexWrap: 'wrap' }}>
              <button type="button" className="btn-secondary" onClick={handleDownloadTemplate}>
                📄 샘플 양식 받기
              </button>
              <input type="file" accept=".xlsx,.xls,.csv" onChange={handleExcelFileChange} />
            </div>

            {uploadPreview.length > 0 && (
              <div style={{ maxHeight: 280, overflowY: 'auto', marginBottom: 14, border: '1px solid #e2e8f0', borderRadius: 8 }}>
                <table className="data-table" style={{ fontSize: 13 }}>
                  <thead>
                    <tr>
                      <th>이름</th>
                      <th>성별</th>
                      <th>생일</th>
                      <th>음/양</th>
                      <th>전화번호</th>
                      <th>소그룹</th>
                      <th>직분</th>
                    </tr>
                  </thead>
                  <tbody>
                    {uploadPreview.slice(0, 50).map((row, idx) => (
                      <tr key={idx}>
                        <td>{row.name}</td>
                        <td>{row.gender}</td>
                        <td>{row.birth_date}</td>
                        <td>{row.is_lunar}</td>
                        <td>{row.phone}</td>
                        <td>{row.group_name}</td>
                        <td>{row.role_note}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {uploadPreview.length > 50 && (
                  <div style={{ textAlign: 'center', fontSize: 12, color: '#64748b', padding: 6 }}>
                    외 {uploadPreview.length - 50}명 더 있음 (총 {uploadPreview.length}명)
                  </div>
                )}
              </div>
            )}

            {uploadError && (
              <div
                style={{
                  background: '#fef2f2',
                  color: '#b91c1c',
                  border: '1px solid #fecaca',
                  borderRadius: 8,
                  padding: '10px 12px',
                  fontSize: 13,
                  marginBottom: 12,
                  wordBreak: 'break-word',
                }}
              >
                ⚠️ <b>업로드 실패 사유:</b> {uploadError}
              </div>
            )}

            <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end' }}>
              <button type="button" className="btn-secondary" onClick={() => setUploadModalOpen(false)}>
                닫기
              </button>
              <button
                type="button"
                className="btn-primary"
                disabled={uploadPreview.length === 0 || uploading}
                onClick={handleConfirmUpload}
              >
                {uploading ? '등록 중...' : `${uploadPreview.length}명 일괄 등록하기`}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
