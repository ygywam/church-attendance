import React, { useState } from 'react';
import * as XLSX from 'xlsx';
import { supabase } from '../lib/supabase';
import { getErrorMessage, getTodayStr } from '../utils/format';
import {
  DetectedWorkbookData,
  detectAllSheetsFromWorkbook,
  parseAttendanceRows,
  parseMembersRows,
  parseNoticeRows,
  parsePrayerRows,
  parseReportRows,
  parseUserRows,
  readWorkbookAllSheets,
} from '../utils/spreadsheet';

interface AdminBackupSectionProps {
  existingGroups: string[];
  onRefresh: () => Promise<void>;
  onUsersReload: () => Promise<void>;
  showToast: (msg: string) => void;
}

type ImportKey = 'members' | 'attendance' | 'prayers' | 'reports' | 'notices' | 'users';

const EMPTY_DETECTED: DetectedWorkbookData = {
  members: [],
  attendance: [],
  prayers: [],
  reports: [],
  notices: [],
  users: [],
  matchedSheets: {},
};

export const AdminBackupSection: React.FC<AdminBackupSectionProps> = ({
  existingGroups,
  onRefresh,
  onUsersReload,
  showToast,
}) => {
  const [backingUp, setBackingUp] = useState(false);

  const [fileName, setFileName] = useState('');
  const [isCsvFile, setIsCsvFile] = useState(false);
  const [csvTarget, setCsvTarget] = useState<ImportKey>('prayers');
  const [rawCsvRows, setRawCsvRows] = useState<Record<string, unknown>[]>([]);
  const [detected, setDetected] = useState<DetectedWorkbookData>(EMPTY_DETECTED);
  const [selected, setSelected] = useState<Record<ImportKey, boolean>>({
    members: false,
    attendance: false,
    prayers: false,
    reports: false,
    notices: false,
    users: false,
  });
  const [importing, setImporting] = useState(false);
  const [progressText, setProgressText] = useState('');
  const [importError, setImportError] = useState('');

  // 1,000건 제한 없이 전체 행을 페이지 단위로 모두 가져오기
  const fetchAllRows = async <T,>(table: string, orderCol: string): Promise<T[]> => {
    if (!supabase) return [];
    const all: T[] = [];
    const pageSize = 1000;
    let from = 0;

    while (true) {
      const { data, error } = await supabase
        .from(table)
        .select('*')
        .order(orderCol, { ascending: true })
        .range(from, from + pageSize - 1);
      if (error) throw error;
      const chunk = (data || []) as T[];
      all.push(...chunk);
      if (chunk.length < pageSize) break;
      from += pageSize;
    }
    return all;
  };

  // 전체 데이터 일괄 백업 다운로드 (.xlsx)
  const handleDownloadFullBackup = async () => {
    if (!supabase) return;
    setBackingUp(true);
    try {
      const [members, attendance, prayers, reports, notices, users] = await Promise.all([
        fetchAllRows<Record<string, any>>('attend_members', 'id'),
        fetchAllRows<Record<string, any>>('attend_attendance_log', 'att_date'),
        fetchAllRows<Record<string, any>>('attend_prayer_log', 'prayer_date'),
        fetchAllRows<Record<string, any>>('attend_reports', 'report_date'),
        fetchAllRows<Record<string, any>>('attend_notices', 'id'),
        fetchAllRows<Record<string, any>>('attend_users', 'id'),
      ]);

      const toSheet = (rows: Record<string, unknown>[], headers: string[]) => {
        if (rows.length === 0) return XLSX.utils.aoa_to_sheet([headers]);
        return XLSX.utils.json_to_sheet(rows, { header: headers });
      };

      const wb = XLSX.utils.book_new();
      XLSX.utils.book_append_sheet(
        wb,
        toSheet(
          members.map((m) => ({
            이름: m.name || '',
            성별: m.gender || '',
            생일: m.birth_date || '',
            음양: m.is_lunar || '양력',
            전화번호: m.phone || '',
            주소: m.address || '',
            가족ID: m.family_id ?? '',
            소그룹: m.group_name || '',
            '직분/비고': m.role_note || '',
          })),
          ['이름', '성별', '생일', '음양', '전화번호', '주소', '가족ID', '소그룹', '직분/비고']
        ),
        'members'
      );

      XLSX.utils.book_append_sheet(
        wb,
        toSheet(
          attendance.map((a) => ({
            날짜: a.att_date || '',
            모임명: a.meeting_name || '',
            이름: a.member_name || '',
            소그룹: a.group_name || '',
            출석여부: a.status || '출석',
          })),
          ['날짜', '모임명', '이름', '소그룹', '출석여부']
        ),
        'attendance_log'
      );

      XLSX.utils.book_append_sheet(
        wb,
        toSheet(
          prayers.map((p) => ({
            날짜: p.prayer_date || '',
            이름: p.member_name || '',
            소그룹: p.group_name || '',
            내용: p.content || '',
            작성자: p.author || '',
          })),
          ['날짜', '이름', '소그룹', '내용', '작성자']
        ),
        'prayer_log'
      );

      XLSX.utils.book_append_sheet(
        wb,
        toSheet(
          reports.map((r) => ({
            날짜: r.report_date || '',
            작성자: r.author || '',
            내용: r.content || '',
            답변: r.reply || '',
          })),
          ['날짜', '작성자', '내용', '답변']
        ),
        'reports'
      );

      XLSX.utils.book_append_sheet(
        wb,
        toSheet(
          notices.map((n) => ({
            날짜: n.notice_date || '',
            내용: n.content || '',
            작성자: n.author || '',
          })),
          ['날짜', '내용', '작성자']
        ),
        'notices'
      );

      // 보안을 위해 비밀번호는 백업에서 제외
      XLSX.utils.book_append_sheet(
        wb,
        toSheet(
          users.map((u) => ({
            이름: u.name || '',
            아이디: u.username || '',
            역할: u.role || 'leader',
            담당소그룹: u.assigned_groups || '',
          })),
          ['이름', '아이디', '역할', '담당소그룹']
        ),
        'users'
      );

      XLSX.writeFile(wb, `회정교회_전체백업_${getTodayStr()}.xlsx`);
      showToast(
        `전체 백업 완료! (명단 ${members.length}, 출석 ${attendance.length}, 기도 ${prayers.length}, 보고 ${reports.length}건)`
      );
    } catch (err: unknown) {
      showToast('백업 다운로드 실패: ' + getErrorMessage(err));
    } finally {
      setBackingUp(false);
    }
  };

  const buildCsvDetected = (rows: Record<string, unknown>[], target: ImportKey): DetectedWorkbookData => ({
    ...EMPTY_DETECTED,
    members: target === 'members' ? parseMembersRows(rows, existingGroups) : [],
    attendance: target === 'attendance' ? parseAttendanceRows(rows) : [],
    prayers: target === 'prayers' ? parsePrayerRows(rows) : [],
    reports: target === 'reports' ? parseReportRows(rows) : [],
    notices: target === 'notices' ? parseNoticeRows(rows) : [],
    users: target === 'users' ? parseUserRows(rows) : [],
    matchedSheets: { [target]: 'CSV' },
  });

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setImportError('');
    setProgressText('');
    try {
      const wb = await readWorkbookAllSheets(file);
      setFileName(wb.fileName);
      setIsCsvFile(wb.isCsv);

      if (wb.isCsv) {
        const firstRows = Object.values(wb.sheets)[0] || [];
        setRawCsvRows(firstRows);
        const lowerName = wb.fileName.toLowerCase();
        let guessed: ImportKey = 'prayers';
        if (lowerName.includes('member') || lowerName.includes('명단')) guessed = 'members';
        else if (lowerName.includes('attend') || lowerName.includes('출석')) guessed = 'attendance';
        else if (lowerName.includes('report') || lowerName.includes('사역') || lowerName.includes('보고')) guessed = 'reports';
        else if (lowerName.includes('notice') || lowerName.includes('공지')) guessed = 'notices';
        else if (lowerName.includes('user') || lowerName.includes('사용자')) guessed = 'users';

        setCsvTarget(guessed);
        setDetected(buildCsvDetected(firstRows, guessed));
        setSelected({
          members: guessed === 'members',
          attendance: guessed === 'attendance',
          prayers: guessed === 'prayers',
          reports: guessed === 'reports',
          notices: guessed === 'notices',
          users: guessed === 'users',
        });
      } else {
        setRawCsvRows([]);
        const parsed = detectAllSheetsFromWorkbook(wb.sheets, existingGroups);
        setDetected(parsed);
        setSelected({
          members: parsed.members.length > 0,
          attendance: parsed.attendance.length > 0,
          prayers: parsed.prayers.length > 0,
          reports: parsed.reports.length > 0,
          notices: parsed.notices.length > 0,
          users: false, // 기존 관리자 계정 충돌 방지를 위해 필요 시 체크
        });
      }
    } catch (err: unknown) {
      setImportError(getErrorMessage(err));
    }
  };

  const handleCsvTargetChange = (nextTarget: ImportKey) => {
    setCsvTarget(nextTarget);
    setDetected(buildCsvDetected(rawCsvRows, nextTarget));
    setSelected({
      members: nextTarget === 'members',
      attendance: nextTarget === 'attendance',
      prayers: nextTarget === 'prayers',
      reports: nextTarget === 'reports',
      notices: nextTarget === 'notices',
      users: nextTarget === 'users',
    });
  };

  const insertInChunks = async (table: string, rows: Record<string, any>[], label: string) => {
    if (!supabase || rows.length === 0) return;
    const chunkSize = 100;
    for (let i = 0; i < rows.length; i += chunkSize) {
      const chunk = rows.slice(i, i + chunkSize);
      setProgressText(`${label} 저장 중... (${Math.min(i + chunk.length, rows.length)} / ${rows.length})`);
      const { error } = await supabase.from(table).insert(chunk);
      if (error) throw error;
    }
  };

  const handleConfirmImport = async () => {
    if (!supabase) return;
    setImporting(true);
    setImportError('');
    setProgressText('');
    const summary: string[] = [];

    try {
      if (selected.members && detected.members.length > 0) {
        await insertInChunks('attend_members', detected.members, '교인 명단');
        summary.push(`명단 ${detected.members.length}명`);
      }

      if (selected.attendance && detected.attendance.length > 0) {
        const chunkSize = 100;
        for (let i = 0; i < detected.attendance.length; i += chunkSize) {
          const chunk = detected.attendance.slice(i, i + chunkSize);
          setProgressText(
            `출석 기록 저장 중... (${Math.min(i + chunk.length, detected.attendance.length)} / ${detected.attendance.length})`
          );
          const { error } = await supabase
            .from('attend_attendance_log')
            .upsert(chunk, {
              onConflict: 'att_date,meeting_name,member_name,group_name',
              ignoreDuplicates: true,
            });
          if (error) throw error;
        }
        summary.push(`출석 ${detected.attendance.length}건`);
      }

      if (selected.prayers && detected.prayers.length > 0) {
        await insertInChunks('attend_prayer_log', detected.prayers, '기도제목');
        summary.push(`기도제목 ${detected.prayers.length}건`);
      }

      if (selected.reports && detected.reports.length > 0) {
        await insertInChunks('attend_reports', detected.reports, '사역 보고');
        summary.push(`사역보고 ${detected.reports.length}건`);
      }

      if (selected.notices && detected.notices.length > 0) {
        await insertInChunks('attend_notices', detected.notices, '공지사항');
        summary.push(`공지 ${detected.notices.length}건`);
      }

      if (selected.users && detected.users.length > 0) {
        setProgressText('기존 교사 명단 확인 중...');
        const { data: existingUsers, error: uErr } = await supabase.from('attend_users').select('name');
        if (uErr) throw uErr;
        const existingNameSet = new Set((existingUsers || []).map((u: { name: string }) => u.name.trim()));
        const newUsers = detected.users.filter((u) => !existingNameSet.has(u.name.trim()));
        if (newUsers.length > 0) {
          await insertInChunks('attend_users', newUsers, '교사 사전등록');
        }
        summary.push(`교사 신규 ${newUsers.length}명`);
      }

      if (summary.length === 0) {
        showToast('불러올 항목을 선택해 주세요.');
        return;
      }

      showToast(`일괄 이관 완료! (${summary.join(', ')})`);
      setProgressText(`완료: ${summary.join(', ')}`);
      await Promise.all([onRefresh(), onUsersReload()]);
    } catch (err: unknown) {
      const msg = getErrorMessage(err);
      setImportError(msg);
      showToast('일괄 이관 실패: ' + msg);
    } finally {
      setImporting(false);
    }
  };

  const items: Array<{ key: ImportKey; label: string; count: number; sheet?: string }> = [
    { key: 'members', label: '교인 명단 (members)', count: detected.members.length, sheet: detected.matchedSheets.members },
    { key: 'attendance', label: '출석 기록 (attendance_log)', count: detected.attendance.length, sheet: detected.matchedSheets.attendance },
    { key: 'prayers', label: '기도제목 (prayer_log)', count: detected.prayers.length, sheet: detected.matchedSheets.prayers },
    { key: 'reports', label: '사역 보고 (reports)', count: detected.reports.length, sheet: detected.matchedSheets.reports },
    { key: 'notices', label: '공지사항 (notices)', count: detected.notices.length, sheet: detected.matchedSheets.notices },
    { key: 'users', label: '교사/사용자 (없는 이름만 추가)', count: detected.users.length, sheet: detected.matchedSheets.users },
  ];

  const totalSelectedCount = items.reduce((sum, it) => (selected[it.key] ? sum + it.count : sum), 0);

  return (
    <>
      {/* 전체 데이터 일괄 백업 */}
      <div className="sub-card" style={{ background: '#f0fdf4', border: '1px solid #bbf7d0' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
          <div>
            <h3 style={{ fontSize: 18, color: '#15803d', marginBottom: 4 }}>📦 전체 데이터 일괄 백업 (.xlsx)</h3>
            <p style={{ fontSize: 13, color: '#166534', margin: 0 }}>
              명단·출석기록·기도제목·사역보고·공지사항·교사목록(비밀번호 제외) 6개 시트를 엑셀 파일 1개로 한 번에 내려받습니다.
            </p>
          </div>
          <button type="button" className="btn-success" onClick={handleDownloadFullBackup} disabled={backingUp}>
            {backingUp ? '백업 생성 중...' : '📥 전체 데이터 엑셀 백업'}
          </button>
        </div>
      </div>

      {/* 전체 데이터 일괄 이관 / 복원 */}
      <div className="sub-card">
        <h3 style={{ fontSize: 18, marginBottom: 6 }}>📤 전체 데이터 일괄 이관 / 복원 (구글 시트 &amp; 백업 파일)</h3>
        <p style={{ fontSize: 13, color: '#64748b', marginTop: 0, marginBottom: 12 }}>
          구글 시트에서 내려받은 <code>.xlsx</code> 파일(또는 위에서 받은 백업 파일)을 올리면 <b>명단·출석·기도제목·사역보고·공지·교사</b> 시트를 한 번에 읽어 원하는 항목만 골라 불러올 수 있습니다.
        </p>

        <input type="file" accept=".xlsx,.xls,.csv" onChange={handleFileChange} />

        {isCsvFile && fileName && (
          <div style={{ marginTop: 10, display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
            <span style={{ fontSize: 13, fontWeight: 700, color: '#334155' }}>CSV 넣을 대상 선택:</span>
            <select
              className="form-select"
              style={{ width: 240, padding: '6px 10px', fontSize: 13 }}
              value={csvTarget}
              onChange={(e) => handleCsvTargetChange(e.target.value as ImportKey)}
            >
              <option value="members">교인 명단 (members)</option>
              <option value="attendance">출석 기록 (attendance_log)</option>
              <option value="prayers">기도제목 (prayer_log)</option>
              <option value="reports">사역 보고 (reports)</option>
              <option value="notices">공지사항 (notices)</option>
              <option value="users">교사/사용자 (users)</option>
            </select>
          </div>
        )}

        {fileName && (
          <div style={{ marginTop: 14, background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 8, padding: 12 }}>
            <div style={{ fontSize: 13, fontWeight: 700, color: '#1e293b', marginBottom: 8 }}>
              선택한 파일: <code>{fileName}</code> (불러올 항목 체크)
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 8 }}>
              {items.map((it) => (
                <label
                  key={it.key}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 8,
                    fontSize: 13,
                    padding: '6px 8px',
                    background: '#ffffff',
                    borderRadius: 6,
                    border: '1px solid #e2e8f0',
                    opacity: it.count === 0 ? 0.55 : 1,
                    cursor: it.count === 0 ? 'not-allowed' : 'pointer',
                  }}
                >
                  <input
                    type="checkbox"
                    disabled={it.count === 0}
                    checked={selected[it.key]}
                    onChange={(e) => setSelected((p) => ({ ...p, [it.key]: e.target.checked }))}
                  />
                  <span>
                    <b>{it.label}</b>: {it.count}건
                  </span>
                </label>
              ))}
            </div>

            {progressText && (
              <div style={{ marginTop: 10, fontSize: 13, fontWeight: 700, color: '#2563eb' }}>{progressText}</div>
            )}

            {importError && (
              <div
                style={{
                  marginTop: 10,
                  background: '#fef2f2',
                  color: '#b91c1c',
                  border: '1px solid #fecaca',
                  borderRadius: 8,
                  padding: '10px 12px',
                  fontSize: 13,
                }}
              >
                ⚠️ <b>이관 오류:</b> {importError}
              </div>
            )}

            <div style={{ marginTop: 12 }}>
              <button
                type="button"
                className="btn-primary"
                disabled={importing || totalSelectedCount === 0}
                onClick={handleConfirmImport}
              >
                {importing ? '일괄 불러오는 중...' : `🚀 선택한 항목 일괄 불러오기 (총 ${totalSelectedCount}건)`}
              </button>
            </div>
          </div>
        )}
      </div>
    </>
  );
};
