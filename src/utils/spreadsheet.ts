import * as XLSX from 'xlsx';
import { AttendanceLog, Member, UserRole } from '../types';
import {
  formatBirthForStorage,
  formatPhoneForStorage,
  getTodayStr,
  normalizeDateStr,
  resolveCanonicalGroup,
} from './format';

const cleanText = (v: unknown): string => String(v ?? '').replace(/\u0000/g, '').trim();

function getCol(row: Record<string, unknown>, keys: string[]): unknown {
  for (const k of Object.keys(row)) {
    const trimmed = k.trim().toLowerCase();
    if (keys.some((cand) => trimmed === cand || trimmed.includes(cand))) {
      return row[k];
    }
  }
  return '';
}

export async function readWorkbookAllSheets(
  file: File
): Promise<{ fileName: string; isCsv: boolean; sheets: Record<string, Record<string, unknown>[]> }> {
  const buf = await file.arrayBuffer();
  const isCsv = file.name.toLowerCase().endsWith('.csv');
  let wb: XLSX.WorkBook;

  if (isCsv) {
    let text = new TextDecoder('utf-8').decode(buf);
    if (text.includes('\uFFFD')) {
      text = new TextDecoder('euc-kr').decode(buf);
    }
    wb = XLSX.read(text, { type: 'string', cellDates: true });
  } else {
    wb = XLSX.read(buf, { type: 'array', cellDates: true });
  }

  const sheets: Record<string, Record<string, unknown>[]> = {};
  wb.SheetNames.forEach((name) => {
    const sheet = wb.Sheets[name];
    sheets[name] = sheet
      ? XLSX.utils.sheet_to_json<Record<string, unknown>>(sheet, { defval: '' })
      : [];
  });

  return { fileName: file.name, isCsv, sheets };
}

/**
 * 업로드된 엑셀(.xlsx/.xls) 또는 CSV 파일을 읽어 원하는 시트(preferredSheetNames)의 행 배열을 반환합니다.
 */
export async function readSpreadsheetRows(
  file: File,
  preferredSheetNames: string[]
): Promise<{ sheetName: string; rows: Record<string, unknown>[] }> {
  const { sheets } = await readWorkbookAllSheets(file);
  const sheetNames = Object.keys(sheets);
  const normalizedPrefs = preferredSheetNames.map((n) => n.trim().toLowerCase());

  const targetSheet =
    sheetNames.find((name) => normalizedPrefs.includes(name.trim().toLowerCase())) ||
    sheetNames.find((name) =>
      normalizedPrefs.some((pref) => name.trim().toLowerCase().includes(pref))
    ) ||
    sheetNames[0];

  return { sheetName: targetSheet, rows: sheets[targetSheet] || [] };
}

export function parseMembersRows(
  rawRows: Record<string, unknown>[],
  existingGroups: string[]
): Omit<Member, 'id'>[] {
  return rawRows
    .map((r) => {
      const name = cleanText(getCol(r, ['이름', 'name']));
      const groupRaw = cleanText(getCol(r, ['소그룹', '구역', '조', 'group']));
      const lunarRaw = cleanText(getCol(r, ['음양', '음/양', '음력', '음', 'lunar']));
      const lunarLower = lunarRaw.toLowerCase();
      const isLunar =
        lunarRaw !== '' &&
        !lunarRaw.includes('양') &&
        lunarLower !== 'x' &&
        lunarLower !== 'n' &&
        lunarLower !== 'no' &&
        lunarLower !== 'false';
      const famRaw = cleanText(getCol(r, ['가족id', '가족', 'famid']));
      const parsedFam = famRaw ? parseInt(famRaw.replace(/[^0-9-]/g, ''), 10) : NaN;
      const safeFamId =
        Number.isInteger(parsedFam) && parsedFam >= 0 && parsedFam <= 2147483647 ? parsedFam : null;

      return {
        name,
        gender: cleanText(getCol(r, ['성별', 'gender'])),
        birth_date: formatBirthForStorage(getCol(r, ['생일', '생년월일', 'birth'])),
        is_lunar: isLunar ? '음력' : '양력',
        phone: formatPhoneForStorage(getCol(r, ['전화번호', '연락처', 'phone'])),
        address: cleanText(getCol(r, ['주소', 'address'])),
        family_id: safeFamId,
        group_name: resolveCanonicalGroup(groupRaw, existingGroups),
        role_note: cleanText(getCol(r, ['직분', '비고', 'role', 'note'])),
      };
    })
    .filter((item) => item.name !== '');
}

export function parseAttendanceRows(rows: Record<string, unknown>[]): AttendanceLog[] {
  return rows
    .map((r) => ({
      att_date: normalizeDateStr(getCol(r, ['날짜', 'att_date', 'date'])),
      meeting_name: cleanText(getCol(r, ['모임명', 'meeting_name', 'meeting'])),
      member_name: cleanText(getCol(r, ['이름', 'member_name', 'name'])),
      group_name: cleanText(getCol(r, ['소그룹', 'group_name', 'group'])),
      status: cleanText(getCol(r, ['출석여부', 'status'])) || '출석',
    }))
    .filter((x) => x.att_date && x.meeting_name && x.member_name);
}

export interface ParsedPrayerRow {
  prayer_date: string;
  member_name: string;
  group_name: string;
  content: string;
  author: string;
}

export function parsePrayerRows(rows: Record<string, unknown>[]): ParsedPrayerRow[] {
  const today = getTodayStr();
  return rows
    .map((r) => ({
      prayer_date: normalizeDateStr(getCol(r, ['날짜', 'prayer_date', 'date'])) || today,
      member_name: cleanText(getCol(r, ['이름', '대상자', 'member_name', 'name'])),
      group_name: cleanText(getCol(r, ['소그룹', 'group_name', 'group'])),
      content: cleanText(getCol(r, ['내용', '기도제목', 'content'])),
      author: cleanText(getCol(r, ['작성자', 'author'])),
    }))
    .filter((x) => x.member_name && x.content);
}

export interface ParsedReportRow {
  report_date: string;
  author: string;
  content: string;
  reply: string;
}

export function parseReportRows(rows: Record<string, unknown>[]): ParsedReportRow[] {
  const today = getTodayStr();
  return rows
    .map((r) => ({
      report_date: normalizeDateStr(getCol(r, ['날짜', 'report_date', 'date'])) || today,
      author: cleanText(getCol(r, ['작성자', 'author'])) || '작성자',
      content: cleanText(getCol(r, ['내용', 'content'])),
      reply: cleanText(getCol(r, ['답변', '피드백', 'reply'])),
    }))
    .filter((x) => x.content);
}

export interface ParsedNoticeRow {
  notice_date: string;
  content: string;
  author: string;
}

export function parseNoticeRows(rows: Record<string, unknown>[]): ParsedNoticeRow[] {
  const today = getTodayStr();
  return rows
    .map((r) => ({
      notice_date: normalizeDateStr(getCol(r, ['날짜', 'notice_date', 'date'])) || today,
      content: cleanText(getCol(r, ['내용', 'content'])),
      author: cleanText(getCol(r, ['작성자', 'author'])) || '관리자',
    }))
    .filter((x) => x.content);
}

export interface ParsedUserRow {
  name: string;
  role: UserRole;
  assigned_groups: string;
}

export function parseUserRows(rows: Record<string, unknown>[]): ParsedUserRow[] {
  return rows
    .map((r) => {
      const rawRole = cleanText(getCol(r, ['역할', '권한', 'role'])).toLowerCase();
      let role: UserRole = 'leader';
      if (rawRole === 'admin' || rawRole.includes('관리')) role = 'admin';
      else if (rawRole === 'viewer' || rawRole.includes('열람') || rawRole.includes('뷰어')) role = 'viewer';

      return {
        name: cleanText(getCol(r, ['이름', 'name'])),
        role,
        assigned_groups: cleanText(getCol(r, ['담당소그룹', '소그룹', 'assigned_groups', 'group'])),
      };
    })
    .filter((x) => x.name);
}

export interface DetectedWorkbookData {
  members: Omit<Member, 'id'>[];
  attendance: AttendanceLog[];
  prayers: ParsedPrayerRow[];
  reports: ParsedReportRow[];
  notices: ParsedNoticeRow[];
  users: ParsedUserRow[];
  matchedSheets: Record<string, string>;
}

function findMatchingSheet(
  sheets: Record<string, Record<string, unknown>[]>,
  candidates: string[]
): string | null {
  const names = Object.keys(sheets);
  const lowerCands = candidates.map((c) => c.toLowerCase());
  return (
    names.find((n) => lowerCands.includes(n.trim().toLowerCase())) ||
    names.find((n) => lowerCands.some((c) => n.trim().toLowerCase().includes(c))) ||
    null
  );
}

export function detectAllSheetsFromWorkbook(
  sheets: Record<string, Record<string, unknown>[]>,
  existingGroups: string[]
): DetectedWorkbookData {
  const matchedSheets: Record<string, string> = {};

  const memSheet = findMatchingSheet(sheets, ['members', '명단']);
  const attSheet = findMatchingSheet(sheets, ['attendance_log', 'attendance', '출석']);
  const praySheet = findMatchingSheet(sheets, ['prayer_log', 'prayer', '기도']);
  const repSheet = findMatchingSheet(sheets, ['reports', 'report', '사역', '보고']);
  const notSheet = findMatchingSheet(sheets, ['notices', 'notice', '공지']);
  const userSheet = findMatchingSheet(sheets, ['users', 'user', '사용자', '교사']);

  if (memSheet) matchedSheets.members = memSheet;
  if (attSheet) matchedSheets.attendance = attSheet;
  if (praySheet) matchedSheets.prayers = praySheet;
  if (repSheet) matchedSheets.reports = repSheet;
  if (notSheet) matchedSheets.notices = notSheet;
  if (userSheet) matchedSheets.users = userSheet;

  return {
    members: memSheet ? parseMembersRows(sheets[memSheet], existingGroups) : [],
    attendance: attSheet ? parseAttendanceRows(sheets[attSheet]) : [],
    prayers: praySheet ? parsePrayerRows(sheets[praySheet]) : [],
    reports: repSheet ? parseReportRows(sheets[repSheet]) : [],
    notices: notSheet ? parseNoticeRows(sheets[notSheet]) : [],
    users: userSheet ? parseUserRows(sheets[userSheet]) : [],
    matchedSheets,
  };
}
