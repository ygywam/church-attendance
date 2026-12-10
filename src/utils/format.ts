import KoreanLunarCalendar from 'korean-lunar-calendar';

export const MEETING_CONFIG = {
  adult: ['주일 1부', '주일 2부', '주일 오후', '소그룹 모임'],
  youth: ['중고등부', '주일 1부', '주일 2부', '주일 오후'],
  young: ['청년부', '주일 1부', '주일 2부', '주일 오후'],
  kids: ['주일학교'],
  wednesday: ['수요예배'],
  friday: ['금요철야'],
} as const;

export function getTodayStr(): string {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, '0');
  const d = String(now.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

export function normalizeDateStr(val: unknown): string {
  if (!val) return '';
  if (val instanceof Date && !Number.isNaN(val.getTime())) {
    const y = val.getFullYear();
    const m = String(val.getMonth() + 1).padStart(2, '0');
    const d = String(val.getDate()).padStart(2, '0');
    return `${y}-${m}-${d}`;
  }
  const s = String(val)
    .trim()
    .replace(/\.\s*/g, '-')
    .replace(/\//g, '-')
    .replace(/-$/, '');
  const parts = s.split('-');
  if (parts.length === 3) {
    const y = parts[0];
    const m = parts[1].padStart(2, '0');
    const d = parts[2].padStart(2, '0');
    return `${y}-${m}-${d}`;
  }
  return s;
}

// 소그룹명에서 앞의 번호/조 접두어(예: "⑤조 ", "5조 ") 제거
export function extractGroupCoreName(name: string): string {
  if (!name) return '';
  const s = String(name).trim();
  const stripped = s.replace(/^[①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮0-9]+\s*조?\s*/, '').trim();
  return stripped || s;
}

export function isGroupMatch(g1: string, g2: string): boolean {
  const a = String(g1 || '').trim();
  const b = String(g2 || '').trim();
  if (!a || !b) return false;
  if (a === b) return true;
  if (a.replace(/\s+/g, '') === b.replace(/\s+/g, '')) return true;
  const ca = extractGroupCoreName(a).replace(/\s+/g, '');
  const cb = extractGroupCoreName(b).replace(/\s+/g, '');
  return Boolean(ca && cb && ca === cb);
}

// 약칭("화평")이나 공백 차이 입력을 정식 소그룹명("⑤조 화평")으로 변환
export function resolveCanonicalGroup(inputGroup: string, existingGroups: string[]): string {
  const clean = String(inputGroup || '').trim();
  if (!clean || existingGroups.length === 0) return clean;
  const exact = existingGroups.find((g) => g === clean);
  if (exact) return exact;

  const cleanNoSpace = clean.replace(/\s+/g, '');
  const noSpaceMatch = existingGroups.find((g) => g.replace(/\s+/g, '') === cleanNoSpace);
  if (noSpaceMatch) return noSpaceMatch;

  const targetCore = extractGroupCoreName(clean).replace(/\s+/g, '');
  if (targetCore) {
    const coreMatch = existingGroups.find(
      (g) => extractGroupCoreName(g).replace(/\s+/g, '') === targetCore
    );
    if (coreMatch) return coreMatch;
  }
  return clean;
}

export function getMeetingsForGroup(grp: string, dayOfWeek: number): string[] {
  if (dayOfWeek === 3) return [...MEETING_CONFIG.wednesday];
  if (dayOfWeek === 5) return [...MEETING_CONFIG.friday];
  if (dayOfWeek === 0) {
    if (grp === '주일학교') return [...MEETING_CONFIG.kids];
    if (grp === '중고등부') return [...MEETING_CONFIG.youth];
    if (grp === '청년부') return [...MEETING_CONFIG.young];
    return [...MEETING_CONFIG.adult];
  }
  return [];
}

// 생일 6자리/8자리 -> "YYYY. M. D" 정규화
export function formatBirthForStorage(raw: unknown): string {
  if (!raw) return '';
  if (raw instanceof Date && !Number.isNaN(raw.getTime())) {
    return `${raw.getFullYear()}. ${raw.getMonth() + 1}. ${raw.getDate()}`;
  }
  const s = String(raw).trim();
  const nums = s.replace(/[^0-9]/g, '');
  if (nums.length === 6) {
    const yy = parseInt(nums.substring(0, 2), 10);
    const mm = parseInt(nums.substring(2, 4), 10);
    const dd = parseInt(nums.substring(4, 6), 10);
    const fullYear = yy <= 30 ? 2000 + yy : 1900 + yy;
    return `${fullYear}. ${mm}. ${dd}`;
  }
  if (nums.length === 8) {
    const fullYear = parseInt(nums.substring(0, 4), 10);
    const mm = parseInt(nums.substring(4, 6), 10);
    const dd = parseInt(nums.substring(6, 8), 10);
    return `${fullYear}. ${mm}. ${dd}`;
  }
  return s;
}

// 전화번호 앞자리 0 보존 및 하이픈 포맷
export function formatPhoneForStorage(raw: unknown): string {
  if (!raw) return '';
  let nums = String(raw).replace(/[^0-9]/g, '');
  if (nums.length === 10 && nums.startsWith('10')) {
    nums = '0' + nums;
  }
  if (nums.length === 11) {
    return `${nums.substring(0, 3)}-${nums.substring(3, 7)}-${nums.substring(7, 11)}`;
  }
  if (nums.length === 10) {
    return `${nums.substring(0, 3)}-${nums.substring(3, 6)}-${nums.substring(6, 10)}`;
  }
  return String(raw).trim();
}

export function extractDateNumbers(str: string): number[] {
  if (!str) return [];
  const matches = str.match(/\d+/g);
  return matches ? matches.map((n) => parseInt(n, 10)) : [];
}

export interface BirthdayEntry {
  dateNum: number;
  name: string;
  group: string;
  isLunar: boolean;
}

export function computeMonthlyBirthdays(
  members: Array<{ name: string; birth_date: string; is_lunar: string; group_name: string }>,
  year: number,
  month: number
): BirthdayEntry[] {
  const converter = new KoreanLunarCalendar();
  const result: BirthdayEntry[] = [];

  for (const m of members) {
    const rawBirth = m.birth_date;
    if (!rawBirth) continue;

    let bMonth = 0;
    let bDay = 0;
    const parts = extractDateNumbers(String(rawBirth));
    if (parts.length >= 3) {
      bMonth = parts[1];
      bDay = parts[2];
    } else if (parts.length === 2) {
      bMonth = parts[0];
      bDay = parts[1];
    } else if (parts.length === 1 && String(parts[0]).length >= 4) {
      const s = String(parts[0]);
      if (s.length === 4) {
        bMonth = parseInt(s.substring(0, 2), 10);
        bDay = parseInt(s.substring(2, 4), 10);
      } else if (s.length === 6) {
        bMonth = parseInt(s.substring(2, 4), 10);
        bDay = parseInt(s.substring(4, 6), 10);
      } else if (s.length === 8) {
        bMonth = parseInt(s.substring(4, 6), 10);
        bDay = parseInt(s.substring(6, 8), 10);
      }
    }
    if (bMonth === 0 || bDay === 0) continue;

    const isLunar = String(m.is_lunar || '').includes('음');

    if (isLunar) {
      for (const y of [year - 1, year, year + 1]) {
        try {
          converter.setLunarDate(y, bMonth, bDay, false);
          const solar = converter.getSolarCalendar();
          if (solar.year === year && solar.month === month) {
            result.push({
              dateNum: solar.day,
              name: m.name || '이름없음',
              group: m.group_name || '',
              isLunar: true,
            });
            break;
          }
        } catch {
          // 잘못된 음력 날짜는 무시
        }
      }
    } else if (bMonth === month) {
      result.push({
        dateNum: bDay,
        name: m.name || '이름없음',
        group: m.group_name || '',
        isLunar: false,
      });
    }
  }

  return result;
}

export function getErrorMessage(err: unknown, fallback = '알 수 없는 오류'): string {
  if (!err) return fallback;
  if (err instanceof Error && err.message) return err.message;
  if (typeof err === 'object') {
    const e = err as { message?: string; details?: string; hint?: string; code?: string };
    const parts = [e.message, e.details, e.hint].filter(Boolean);
    if (parts.length > 0) return parts.join(' / ');
    if (e.code) return `코드: ${e.code}`;
  }
  return String(err) || fallback;
}
