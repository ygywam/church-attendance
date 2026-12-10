export type UserRole = 'admin' | 'leader' | 'viewer';

export interface AppUser {
  id: number;
  username: string;
  name: string;
  role: UserRole;
  assigned_groups: string;
  groups: string[]; // 정규화된 담당 소그룹 배열
}

export interface Member {
  id: number;
  name: string;
  gender: string;
  birth_date: string;
  is_lunar: string; // '양력' | '음력'
  phone: string;
  address: string;
  family_id: number | null;
  group_name: string;
  role_note: string;
  created_at?: string;
}

export interface AttendanceLog {
  id?: number;
  att_date: string; // YYYY-MM-DD
  meeting_name: string;
  member_name: string;
  group_name: string;
  status: string;
}

export interface PrayerLog {
  id: number;
  prayer_date: string;
  member_name: string;
  group_name: string;
  content: string;
  author: string;
  created_at?: string;
}

export interface ReportItem {
  id: number;
  report_date: string;
  author: string;
  content: string;
  reply: string;
  created_at?: string;
}

export interface NoticeItem {
  id: number;
  notice_date: string;
  content: string;
  author: string;
}

export type TabId =
  | 'home'
  | 'attendance'
  | 'prayer'
  | 'report'
  | 'members'
  | 'stats'
  | 'manual'
  | 'devlog'
  | 'admin';

export type SortOption = '지속출석순' | '미출석순' | '이름순' | '가족ID순';
