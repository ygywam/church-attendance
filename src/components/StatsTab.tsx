import React, { useEffect, useMemo, useRef, useState } from 'react';
import Chart from 'chart.js/auto';
import * as XLSX from 'xlsx';
import { supabase } from '../lib/supabase';
import { AppUser, AttendanceLog } from '../types';
import { getTodayStr, isGroupMatch } from '../utils/format';

interface StatsTabProps {
  currentUser: AppUser;
  allGroups: string[];
  showToast: (msg: string) => void;
}

const CHART_COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#14B8A6'];

export const StatsTab: React.FC<StatsTabProps> = ({ currentUser, allGroups, showToast }) => {
  const today = getTodayStr();
  const [startDate, setStartDate] = useState(today.slice(0, 8) + '01');
  const [endDate, setEndDate] = useState(today);
  const [selectedGroup, setSelectedGroup] = useState('');
  const [statsData, setStatsData] = useState<AttendanceLog[]>([]);
  const [loading, setLoading] = useState(false);

  const [modalInfo, setModalInfo] = useState<{
    title: string;
    subtitle: string;
    mode: 'daily' | 'person';
    logs: AttendanceLog[];
  } | null>(null);

  const dailyCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const personCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const dailyChartRef = useRef<Chart | null>(null);
  const personChartRef = useRef<Chart | null>(null);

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

  const setMonthFilter = (month: number) => {
    const year = new Date().getFullYear();
    const lastDay = new Date(year, month, 0).getDate();
    const mm = String(month).padStart(2, '0');
    setStartDate(`${year}-${mm}-01`);
    setEndDate(`${year}-${mm}-${String(lastDay).padStart(2, '0')}`);
  };

  const fetchStats = async () => {
    if (!supabase) return;
    setLoading(true);
    try {
      const { data, error } = await supabase
        .from('attend_attendance_log')
        .select('*')
        .gte('att_date', startDate)
        .lte('att_date', endDate);
      if (error) throw error;

      let rows = (data || []) as AttendanceLog[];
      if (currentUser.role !== 'admin' && currentUser.role !== 'viewer') {
        rows = rows.filter((r) => currentUser.groups.some((ug) => isGroupMatch(ug, r.group_name)));
      }
      if (selectedGroup && selectedGroup !== '전체 보기') {
        rows = rows.filter((r) => isGroupMatch(r.group_name, selectedGroup));
      }
      setStatsData(rows);
      if (rows.length === 0) {
        showToast('해당 기간의 출석 기록이 없습니다.');
      }
    } catch (err: unknown) {
      showToast('통계 조회 실패: ' + (err instanceof Error ? err.message : '오류'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (dailyChartRef.current) {
      dailyChartRef.current.destroy();
      dailyChartRef.current = null;
    }
    if (personChartRef.current) {
      personChartRef.current.destroy();
      personChartRef.current = null;
    }
    if (statsData.length === 0 || !dailyCanvasRef.current || !personCanvasRef.current) return;

    const dailyTotal: Record<string, Record<string, number>> = {};
    const personTotal: Record<string, Record<string, number>> = {};
    const meetingSet = new Set<string>();

    statsData.forEach((row) => {
      const d = row.att_date;
      const mtg = row.meeting_name || '기타';
      const displayName = `${row.member_name}(${row.group_name || ''})`;
      meetingSet.add(mtg);
      if (!dailyTotal[d]) dailyTotal[d] = {};
      dailyTotal[d][mtg] = (dailyTotal[d][mtg] || 0) + 1;
      if (!personTotal[displayName]) personTotal[displayName] = {};
      personTotal[displayName][mtg] = (personTotal[displayName][mtg] || 0) + 1;
    });

    const meetingsArr = Array.from(meetingSet).sort();
    const datesArr = Object.keys(dailyTotal).sort();
    const namesArr = Object.keys(personTotal).sort((a, b) => a.localeCompare(b, 'ko'));

    // 1. 일자별 차트
    const dailyDatasets: any[] = meetingsArr.map((mtg, i) => ({
      label: mtg,
      data: datesArr.map((d) => dailyTotal[d][mtg] || 0),
      backgroundColor: CHART_COLORS[i % CHART_COLORS.length],
      stack: 'Stack 0',
    }));
    dailyDatasets.push({
      type: 'line',
      label: '총 출석 인원',
      data: datesArr.map((d) => meetingsArr.reduce((s, m) => s + (dailyTotal[d][m] || 0), 0)),
      borderColor: '#1e293b',
      backgroundColor: 'transparent',
      borderWidth: 2,
      tension: 0.3,
      pointBackgroundColor: '#1e293b',
      pointRadius: 4,
    });

    dailyChartRef.current = new Chart(dailyCanvasRef.current, {
      type: 'bar',
      data: { labels: datesArr, datasets: dailyDatasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        scales: {
          x: { stacked: true },
          y: { stacked: true, beginAtZero: true, ticks: { stepSize: 1 } },
        },
        onClick: (_evt, elements) => {
          if (!elements.length) return;
          const clickedDate = datesArr[elements[0].index];
          const dayLogs = statsData.filter((r) => r.att_date === clickedDate);
          const [y, m, d] = clickedDate.split('-').map(Number);
          const dayName = ['일', '월', '화', '수', '목', '금', '토'][new Date(y, m - 1, d).getDay()] || '';
          setModalInfo({
            title: `📅 ${clickedDate} (${dayName}) 출석 교인 명단`,
            subtitle: `총 ${dayLogs.length}건 출석 기록`,
            mode: 'daily',
            logs: dayLogs,
          });
        },
      },
    });

    // 2. 개인별 차트
    const personDatasets: any[] = meetingsArr.map((mtg, i) => ({
      label: mtg,
      data: namesArr.map((n) => personTotal[n][mtg] || 0),
      backgroundColor: CHART_COLORS[i % CHART_COLORS.length],
      stack: 'Stack 0',
    }));
    personDatasets.push({
      type: 'line',
      label: '총 출석 횟수',
      data: namesArr.map((n) => meetingsArr.reduce((s, m) => s + (personTotal[n][m] || 0), 0)),
      borderColor: '#1e293b',
      backgroundColor: 'transparent',
      borderWidth: 2,
      tension: 0.3,
      pointBackgroundColor: '#1e293b',
      pointRadius: 4,
    });

    personChartRef.current = new Chart(personCanvasRef.current, {
      type: 'bar',
      data: { labels: namesArr, datasets: personDatasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        scales: {
          x: { stacked: true },
          y: { stacked: true, beginAtZero: true, ticks: { stepSize: 1 } },
        },
        onClick: (_evt, elements) => {
          if (!elements.length) return;
          const clickedNameFull = namesArr[elements[0].index];
          const personLogs = statsData
            .filter((r) => `${r.member_name}(${r.group_name || ''})` === clickedNameFull)
            .sort((a, b) => a.att_date.localeCompare(b.att_date));
          setModalInfo({
            title: `👤 ${clickedNameFull} 상세 출석 기록`,
            subtitle: `조회 기간 내 총 ${personLogs.length}회 출석 완료`,
            mode: 'person',
            logs: personLogs,
          });
        },
      },
    });

    return () => {
      dailyChartRef.current?.destroy();
      personChartRef.current?.destroy();
    };
  }, [statsData]);

  const exportStatsToExcel = () => {
    if (statsData.length === 0) {
      showToast('먼저 조회하기 버튼을 눌러 통계 내역을 조회해 주세요.');
      return;
    }

    const meetingSet = new Set<string>();
    const personMap: Record<string, { group: string; name: string; counts: Record<string, number>; total: number }> = {};

    statsData.forEach((r) => {
      const mtg = r.meeting_name || '기타';
      const key = `${r.group_name}||${r.member_name}`;
      meetingSet.add(mtg);
      if (!personMap[key]) {
        personMap[key] = { group: r.group_name, name: r.member_name, counts: {}, total: 0 };
      }
      personMap[key].counts[mtg] = (personMap[key].counts[mtg] || 0) + 1;
      personMap[key].total += 1;
    });

    const meetings = Array.from(meetingSet).sort();
    const summaryRows = Object.values(personMap)
      .sort((a, b) => a.group.localeCompare(b.group, 'ko') || a.name.localeCompare(b.name, 'ko'))
      .map((p) => {
        const row: Record<string, string | number> = {
          소그룹: p.group,
          이름: p.name,
        };
        meetings.forEach((m) => {
          row[m] = p.counts[m] || 0;
        });
        row['총 출석 횟수'] = p.total;
        return row;
      });

    const detailRows = [...statsData]
      .sort((a, b) => a.att_date.localeCompare(b.att_date) || a.member_name.localeCompare(b.member_name, 'ko'))
      .map((r) => ({
        날짜: r.att_date,
        모임명: r.meeting_name,
        소그룹: r.group_name,
        이름: r.member_name,
        출석여부: r.status,
      }));

    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, XLSX.utils.json_to_sheet(summaryRows), '개인별 출석 요약');
    XLSX.utils.book_append_sheet(wb, XLSX.utils.json_to_sheet(detailRows), '일자별 상세 내역');
    XLSX.writeFile(wb, `회정교회_출석통계_${startDate}_${endDate}.xlsx`);
    showToast('출석 통계 엑셀 파일이 다운로드되었습니다.');
  };

  return (
    <div className="container-card">
      <h2 style={{ textAlign: 'center', fontSize: 24, marginBottom: 14 }}>📊 통계 및 보고</h2>

      {/* 1~12월 빠른 선택 */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, justifyContent: 'center', marginBottom: 14 }}>
        {Array.from({ length: 12 }).map((_, i) => (
          <button
            key={i + 1}
            type="button"
            className="btn-secondary"
            style={{ padding: '6px 11px', fontSize: 13 }}
            onClick={() => setMonthFilter(i + 1)}
          >
            {i + 1}월
          </button>
        ))}
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, marginBottom: 12 }}>
        <div style={{ flex: '1 1 160px' }}>
          <label style={{ display: 'block', fontSize: 13, fontWeight: 700, color: '#475569', marginBottom: 4 }}>
            시작일
          </label>
          <input type="date" className="form-input" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
        </div>
        <div style={{ flex: '1 1 160px' }}>
          <label style={{ display: 'block', fontSize: 13, fontWeight: 700, color: '#475569', marginBottom: 4 }}>
            종료일
          </label>
          <input type="date" className="form-input" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
        </div>
        <div style={{ flex: '1 1 180px' }}>
          <label style={{ display: 'block', fontSize: 13, fontWeight: 700, color: '#475569', marginBottom: 4 }}>
            소속(그룹) 보기
          </label>
          <select className="form-select" value={selectedGroup} onChange={(e) => setSelectedGroup(e.target.value)}>
            {selectableGroups.map((g) => (
              <option key={g} value={g}>
                {g}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginBottom: 22 }}>
        <button type="button" className="btn-primary" style={{ flex: 2 }} onClick={fetchStats} disabled={loading}>
          {loading ? '조회 중...' : '조회하기'}
        </button>
        <button type="button" className="btn-success" style={{ flex: 1 }} onClick={exportStatsToExcel}>
          📥 엑셀 다운로드
        </button>
      </div>

      {statsData.length === 0 ? (
        <p style={{ textAlign: 'center', color: '#64748b', padding: 24 }}>
          기간과 소그룹을 선택한 뒤 <b>조회하기</b>를 눌러주세요. (차트 막대를 클릭하면 상세 명단이 열립니다)
        </p>
      ) : (
        <div>
          <h3 style={{ fontSize: 18, marginBottom: 10 }}>📅 일자별 출석 인원 (막대 클릭 시 상세 명단)</h3>
          <div style={{ position: 'relative', height: '38vh', minHeight: 260, marginBottom: 32 }}>
            <canvas ref={dailyCanvasRef} />
          </div>

          <h3 style={{ fontSize: 18, marginBottom: 10 }}>👤 개인별 총 출석 횟수 (막대 클릭 시 상세 날짜)</h3>
          <div style={{ position: 'relative', height: '38vh', minHeight: 260 }}>
            <canvas ref={personCanvasRef} />
          </div>
        </div>
      )}

      {/* 상세 출석 팝업 모달 */}
      {modalInfo && (
        <div className="modal-backdrop" onClick={() => setModalInfo(null)}>
          <div className="modal-box" onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
              <h3 style={{ margin: 0, fontSize: 18 }}>{modalInfo.title}</h3>
              <button
                type="button"
                onClick={() => setModalInfo(null)}
                style={{ background: 'none', border: 'none', fontSize: 24, cursor: 'pointer', color: '#64748b' }}
              >
                &times;
              </button>
            </div>
            <div style={{ background: '#f1f5f9', padding: '8px 12px', borderRadius: 6, fontSize: 13, marginBottom: 12 }}>
              {modalInfo.subtitle}
            </div>

            {modalInfo.mode === 'daily' ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                {Array.from(new Set(modalInfo.logs.map((l) => l.meeting_name || '예배')))
                  .sort()
                  .map((mtg) => {
                    const items = modalInfo.logs.filter((l) => (l.meeting_name || '예배') === mtg);
                    return (
                      <div key={mtg} style={{ background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 8, padding: 10 }}>
                        <div style={{ fontWeight: 700, color: '#2563eb', fontSize: 14, marginBottom: 6 }}>
                          📌 {mtg} ({items.length}명)
                        </div>
                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                          {items.map((m, idx) => (
                            <span
                              key={idx}
                              style={{
                                background: '#ffffff',
                                border: '1px solid #cbd5e1',
                                padding: '4px 10px',
                                borderRadius: 14,
                                fontSize: 13,
                              }}
                            >
                              <b>{m.member_name}</b> <span style={{ color: '#64748b', fontSize: 11 }}>({m.group_name})</span>
                            </span>
                          ))}
                        </div>
                      </div>
                    );
                  })}
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {modalInfo.logs.map((r, i) => {
                  const [y, m, d] = r.att_date.split('-').map(Number);
                  const dayName = ['일', '월', '화', '수', '목', '금', '토'][new Date(y, m - 1, d).getDay()] || '';
                  return (
                    <div
                      key={i}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        padding: '8px 12px',
                        background: '#f8fafc',
                        border: '1px solid #e2e8f0',
                        borderRadius: 8,
                      }}
                    >
                      <span>
                        <b style={{ color: '#64748b', marginRight: 6 }}>{i + 1}.</b>
                        <b>{r.att_date}</b> <span style={{ color: '#2563eb', fontSize: 12 }}>({dayName})</span>
                      </span>
                      <span
                        style={{
                          background: '#dbeafe',
                          color: '#1d4ed8',
                          fontSize: 12,
                          fontWeight: 700,
                          padding: '3px 10px',
                          borderRadius: 12,
                        }}
                      >
                        {r.meeting_name}
                      </span>
                    </div>
                  );
                })}
              </div>
            )}

            <div style={{ textAlign: 'right', marginTop: 16 }}>
              <button type="button" className="btn-secondary" onClick={() => setModalInfo(null)}>
                닫기
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
