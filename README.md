# 최락준 ♥ 이은송 모바일 청첩장

## 폴더 구성
| 파일/폴더 | 내용 |
|---|---|
| `index.html`, `style.css`, `app.js` | 청첩장 페이지 (보통 고칠 일 없음) |
| **`config.js`** | **문구·이름·연락처·계좌·교통 안내 등 모든 내용** ← 여기만 고치면 됩니다 |
| `사진/` | 원본 사진 (인터넷에 올리지 않음) |
| `images/` | 웹용으로 줄인 사진 (자동 생성) |
| `tools/update_photos.py` | 사진 갱신 도구 |
| `tools/set_url.py` | 배포 주소 등록 + QR 코드 생성 도구 |
| `rsvp/Code.gs` | 참석 의사를 구글 시트로 받는 코드 |

---

## 1. 미리 보기 (내 컴퓨터)
```bash
cd ~/Downloads/청첩장
python3 -m http.server 8000
```
브라우저에서 http://localhost:8000 열기.

## 2. 사진 바꾸기 / 추가하기
1. `사진/` 폴더에 사진을 넣거나 빼거나 교체합니다.
2. 터미널에서 실행:
   ```bash
   python3 tools/update_photos.py
   ```
3. 갤러리 순서는 **파일 이름 순**입니다. 순서를 정하려면 이름 앞에 `01_`, `02_` 를 붙이세요.
4. 표지·신랑·신부·마지막 사진은 `config.js` 의 `photos:` 에서 파일 이름으로 지정합니다
   (`images/` 폴더에 생긴 이름, 공백은 `_` 로 바뀜).
5. 바뀐 파일을 GitHub에 다시 올리면 끝 (아래 3-4). **주소와 QR은 그대로 유지됩니다.**

## 3. 인터넷에 올리기 — GitHub Pages (무료, 기한 없음)
1. https://github.com 가입 → 우측 상단 **+ → New repository**
   - 이름: `wedding` (원하는 이름) / **Public** 선택 → Create
2. **uploading an existing file** 클릭 → 아래 파일·폴더를 끌어다 놓기
   - `index.html`, `style.css`, `app.js`, `config.js`, `images` 폴더
   - (`사진/` 원본 폴더는 올리지 마세요 — 용량이 크고 필요 없음)
   - **Commit changes**
3. 저장소의 **Settings → Pages** → Branch: `main` / `/ (root)` → Save
   1~2분 뒤 주소가 생깁니다: `https://아이디.github.io/wedding/`
4. 이후 수정할 때는 같은 방식으로 바뀐 파일만 다시 업로드하면 덮어써집니다.

## 4. 주소 등록 + QR 코드 만들기 (배포 후 1회)
```bash
pip3 install "qrcode[pil]"        # 처음 한 번만
python3 tools/set_url.py https://아이디.github.io/wedding/
```
- `qr/qr.png` — 인쇄용 QR (종이 청첩장, 답례품 등)
- `qr/qr.svg` — 확대해도 깨지지 않는 QR (인쇄소 전달용)
- `qr/qr_card.png` — 이름·날짜가 들어간 QR 카드
- 이 명령은 카카오톡 링크 미리보기 정보도 함께 채웁니다 → `index.html`, `config.js` 를 GitHub에 다시 올려주세요.

## 5. 참석 의사(RSVP) 연결 — 구글 시트로 받기
1. https://sheets.new 로 새 구글 스프레드시트 생성 (이름: 청첩장 RSVP)
2. 메뉴 **확장 프로그램 → Apps Script**
3. 기존 코드를 지우고 `rsvp/Code.gs` 내용을 전부 붙여넣기 → 저장
4. 위쪽 함수 선택에서 `setup` 선택 → **▶ 실행** → 권한 승인
   ("확인되지 않은 앱" 경고 → 고급 → 이동 → 허용. 본인이 만든 코드라 안전합니다)
5. **배포 → 새 배포** → 유형: **웹 앱**
   - 실행 사용자: **나**
   - 액세스 권한: **모든 사용자**
   - 배포 → 나오는 **웹 앱 URL** 복사 (`https://script.google.com/macros/s/.../exec`)
6. `config.js` 의 `rsvp.endpoint: ""` 따옴표 안에 붙여넣고 GitHub에 다시 업로드.
- 응답은 `응답` 시트에 쌓이고, `요약` 시트에서 신랑측/신부측 참석·식사 인원이 자동 합산됩니다.
- 같은 분이 두 번 보내면 두 줄로 들어오니, 최종 집계 때 중복만 지워주세요.

## 6. 선택 기능
- **연락하기**: `config.js` 에 전화번호(`phone`, `fatherPhone`, `motherPhone`)를 넣으면 버튼이 나타납니다.
- **계좌번호**: `accounts` 에 넣으면 "마음 전하실 곳" 섹션이 나타납니다.
- **배경음악**: `music/bgm.mp3` 를 넣고 `bgm: "music/bgm.mp3"` (저작권 없는 음원 사용).
- **카카오톡 공유 버튼**: https://developers.kakao.com 에서 앱 생성 → JavaScript 키를 `kakaoKey` 에,
  플랫폼 → Web 사이트 도메인에 `https://아이디.github.io` 등록.
  (키가 없어도 "링크 공유하기"로 카톡 전송 가능하고, 대표사진 미리보기도 나옵니다.)
- **장남/장녀 표기**: `groom.order`, `bride.order` 에서 수정.
