/// <reference types="vite/client" />

declare module 'korean-lunar-calendar' {
  export default class KoreanLunarCalendar {
    setLunarDate(year: number, month: number, day: number, isIntercalation?: boolean): void;
    getSolarCalendar(): { year: number; month: number; day: number };
  }
}
