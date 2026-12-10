import * as XLSX from 'xlsx';

/**
 * 업로드된 엑셀(.xlsx/.xls) 또는 CSV 파일을 읽어 원하는 시트(preferredSheetNames)의 행 배열을 반환합니다.
 * - CSV 파일은 UTF-8(BOM 없음 포함)로 먼저 디코딩하고, 깨진 문자(\uFFFD)가 있으면 EUC-KR로 자동 재디코딩합니다.
 */
export async function readSpreadsheetRows(
  file: File,
  preferredSheetNames: string[]
): Promise<{ sheetName: string; rows: Record<string, unknown>[] }> {
  const buf = await file.arrayBuffer();
  let wb: XLSX.WorkBook;

  if (file.name.toLowerCase().endsWith('.csv')) {
    let text = new TextDecoder('utf-8').decode(buf);
    if (text.includes('\uFFFD')) {
      text = new TextDecoder('euc-kr').decode(buf);
    }
    wb = XLSX.read(text, { type: 'string', cellDates: true });
  } else {
    wb = XLSX.read(buf, { type: 'array', cellDates: true });
  }

  const normalizedPrefs = preferredSheetNames.map((n) => n.trim().toLowerCase());
  let targetSheet =
    wb.SheetNames.find((name) => normalizedPrefs.includes(name.trim().toLowerCase())) ||
    wb.SheetNames.find((name) =>
      normalizedPrefs.some((pref) => name.trim().toLowerCase().includes(pref))
    ) ||
    wb.SheetNames[0];

  const sheet = wb.Sheets[targetSheet];
  const rows = sheet
    ? XLSX.utils.sheet_to_json<Record<string, unknown>>(sheet, { defval: '' })
    : [];

  return { sheetName: targetSheet, rows };
}
