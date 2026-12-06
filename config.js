/* =========================================================
 *  청첩장 설정 파일 — 문구·정보는 모두 여기서 고치면 됩니다.
 *  (따옴표 "" 안의 글자만 바꾸세요)
 * ========================================================= */
window.WEDDING = {
  // 배포 후 실제 주소 (QR·카카오톡 미리보기용). tools/set_url.py 가 자동으로 채워줍니다.
  siteUrl: "https://solssong2834.github.io/wedding/",

  groom: {
    name: "최락준", first: "락준",
    order: "장남",
    father: "최정호", mother: "이연숙",
    phone: "010-6688-2769",
    fatherPhone: "010-8769-2769", motherPhone: "010-9666-2769",
  },
  bride: {
    name: "이은송", first: "은송",
    order: "장녀",
    father: "이동규", mother: "정현아",
    phone: "010-6379-9716", fatherPhone: "010-2708-1470", motherPhone: "010-4753-8480",
  },

  date: "2027-05-05T18:00:00+09:00",
  dateText: "2027년 5월 5일 수요일 오후 6시",

  venue: {
    name: "서울신라호텔",
    hall: "영빈관",
    address: "서울 중구 동호로 249 (장충동2가)",
    tel: "02-2230-3320",
    lat: 37.5559,
    lng: 127.0057,
    // 교통 안내 — 호텔에 최종 확인 후 수정하세요
    transport: [
      { title: "지하철 · 셔틀버스", body: "3호선 동대입구역 5번 출구 앞 (CU 맞은편)\n무료 셔틀버스 호텔 ⇄ 동대입구역\n09:30 ~ 22:00 · 5~10분 간격 수시 운행" },
      { title: "자가용 · 주차", body: "내비게이션 ‘서울신라호텔’ 검색\n신라호텔 광장주차장 또는 호텔 부설주차장 이용\n등록 하객 6시간 무료 주차\n주차장 입구에서 호텔 현관까지 서비스 차량 운행" },
    ],
  },

  greeting: {
    title: "소중한 분들을 초대합니다",
    body:
`서로 다른 계절을 걸어온 두 사람이
같은 봄날, 같은 길 위에 섰습니다.

함께 웃는 날은 더 환하게,
힘든 날은 서로의 쉼이 되어
오래도록 곁을 지키겠습니다.

저희의 첫걸음을 축복해 주시면
더없는 기쁨으로 간직하겠습니다.`,
  },

  // 사진 설정 — 파일 이름은 images/ 폴더 기준 (tools/update_photos.py 실행 시 생성)
  // 첫 화면 디자인
  //   "card"   = 종이 청첩장 7번 디자인 이미지 (images/design/hero.jpg, tools/make_print.py 로 생성)
  //   "script" = 필기체 Wedding + 13번 사진
  //   "photo"  = 표지 사진(cover) 전체 화면 + 이름
  heroStyle: "photo",

  photos: {
    // cover·groom·bride·ending 은 사진/대표/ 폴더의 파일 (갤러리에는 안 나옴)
    heroScript: "13.jpg",
    cover: "cover.jpg",
    groom: "groom.jpg",
    bride: "bride.jpg",
    ending: "ending.jpg",
  },

  // 마음 전하실 곳 — 계좌를 채우면 섹션이 나타납니다
  accounts: {
    groom: [
      { role: "신랑", name: "최락준", bank: "신한은행", number: "110-344-635406" },
    ],
    bride: [
      { role: "신부", name: "이은송", bank: "신한은행", number: "110-526-220093" },
      { role: "신부 아버지", name: "이동규", bank: "하나은행", number: "319-890433-91407" },
      { role: "신부 어머니", name: "정현아", bank: "하나은행", number: "739-910010-27808" },
    ],
  },

  rsvp: {
    // Google Apps Script 웹앱 주소 (rsvp/README 참고). 비워두면 제출 시 안내만 뜹니다.
    endpoint: "https://script.google.com/macros/s/AKfycbykImwRJMWyJcz5MoBWC-9H1sCH4n4dnw5BJqIyGmEp_IsUYwyiiENFlQ2h2aci0svaFg/exec",
    deadline: "2027년 4월 20일",
  },

  // 첫 진입 모션: 왁스 씰 봉투를 터치하면 첫 화면 카드가 나와 펼쳐짐 (false 로 끄기)
  intro: true,
  // 봉투를 열 때 배경음악 자동 재생 (휴대폰은 터치가 있어야 소리 재생이 허용됨)
  bgmOnOpen: true,

  // 배경음악 (선택): 파일을 music/ 폴더에 넣고 경로 입력. 예: "music/bgm.mp3"
  bgm: "music/bgm.mp3",

  // 카카오톡 공유 버튼 (선택): Kakao Developers JavaScript 키
  kakaoKey: "",
};
