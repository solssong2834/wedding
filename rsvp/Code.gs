/**
 * 청첩장 참석 의사(RSVP) 수집 — Google 스프레드시트에 붙여 쓰는 Apps Script
 * 설정 방법은 README.md 의 "RSVP 연결" 참고.
 */
const SHEET = '응답';
const HEADERS = ['접수 시각', '구분', '성함', '참석 여부', '인원', '식사', '연락처', '전하실 말씀'];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sh = ss.getSheetByName(SHEET) || setup_();
    const p = e.parameter || {};
    const clean = (v, n) => {
      let s = String(v || '').slice(0, n || 300);
      if (/^[=+\-@]/.test(s)) s = "'" + s; // 수식 주입 방지
      return s;
    };
    sh.appendRow([
      new Date(), clean(p.side, 10), clean(p.name, 30), clean(p.attend, 10),
      Number(p.count) || 0, clean(p.meal, 10), clean(p.phone, 20), clean(p.message, 300),
    ]);
    return ContentService.createTextOutput(JSON.stringify({ ok: true })).setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return ContentService.createTextOutput('RSVP endpoint OK');
}

/** 처음 한 번 실행: '응답' 시트와 '요약' 시트를 만듭니다. */
function setup_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET);
  if (!sh) sh = ss.insertSheet(SHEET);
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEADERS);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold');
    sh.getRange('A:A').setNumberFormat('yyyy-mm-dd hh:mm');
  }
  if (!ss.getSheetByName('요약')) {
    const s = ss.insertSheet('요약');
    const r = "'" + SHEET + "'";
    s.getRange('A1:D1').setValues([['', '신랑측', '신부측', '합계']]).setFontWeight('bold');
    s.getRange('A2:A5').setValues([['참석 인원'], ['식사 인원'], ['참석 응답 수'], ['불참 응답 수']]);
    ['B', 'C'].forEach((col, i) => {
      const side = i === 0 ? '신랑측' : '신부측';
      s.getRange(col + '2').setFormula(`=SUMIFS(${r}!E:E,${r}!B:B,"${side}",${r}!D:D,"참석")`);
      s.getRange(col + '3').setFormula(`=SUMIFS(${r}!E:E,${r}!B:B,"${side}",${r}!D:D,"참석",${r}!F:F,"예정")`);
      s.getRange(col + '4').setFormula(`=COUNTIFS(${r}!B:B,"${side}",${r}!D:D,"참석")`);
      s.getRange(col + '5').setFormula(`=COUNTIFS(${r}!B:B,"${side}",${r}!D:D,"불참")`);
    });
    for (let row = 2; row <= 5; row++) s.getRange('D' + row).setFormula(`=B${row}+C${row}`);
  }
  return sh;
}

/** 편집기에서 ▶ 실행 버튼으로 한 번 실행하세요 (권한 승인용). */
function setup() {
  setup_();
}
