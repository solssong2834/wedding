#!/usr/bin/env python3
"""종이 청첩장(엽서) 버전들을 만듭니다. 오프린트미 엽서 규격: 작업 104×154mm / 재단 102×152mm / 안전영역 98×148mm.
사용법: python3 tools/make_print.py
결과: print/versions/ 에 버전별 HTML, 인쇄용 PDF, 미리보기 PNG
"""
import re, subprocess
from pathlib import Path
import qrcode

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "print" / "versions"
OUT.mkdir(parents=True, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
URL = "https://solssong2834.github.io/wedding/"
PHOTO = lambda n: f"../photos/{n}.jpeg"  # 인쇄용 원본 사본 (사진/ 번호가 바뀌어도 그대로)

GREETING = [["같은 봄날, 같은 길 위에 선 두 사람이", "평생을 함께 걸어가려 합니다."],
            ["저희의 첫걸음을 축복해 주시면", "더없는 기쁨으로 간직하겠습니다."]]
GREET = "<span class='gap'></span>".join("<br>".join(p) for p in GREETING)
PARENTS = ("<p>최정호 · 이연숙<small>의</small> 장남 <b>락준</b></p>"
           "<p>이동규 · 정현아<small>의</small> 장녀 <b>은송</b></p>")
WHEN = "2027년 5월 5일 수요일 오후 6시"
WHERE = "서울신라호텔 영빈관"
ADDR = "서울 중구 동호로 249"
WAY = "동대입구역 5번 출구 앞<br>무료 셔틀버스 운행<br>등록 하객 6시간 무료 주차"

BASE_MAP = (ROOT / "print" / "map_mini.svg").read_text()


def themed_map(color, bg, ink):
    s = BASE_MAP
    s = s.replace('fill="#f3ede4"', f'fill="{bg}"')
    s = s.replace('fill="#e4e4d4"', f'fill="{color}" fill-opacity=".07"')
    s = s.replace('fill="#e2d8cc"', f'fill="{color}" fill-opacity=".12"')
    s = re.sub(r'stroke="#d6cabd" stroke-width="(\d+)"', lambda m: f'stroke="{color}" stroke-width="{int(m.group(1)) + 6}"', s)
    s = s.replace('stroke="#ffffff"', f'stroke="{bg}"')
    s = s.replace('fill="#9a8f87"', f'fill="{color}" fill-opacity=".75"')
    s = s.replace('fill="#3b3330"', f'fill="{ink}"')
    s = s.replace('#8e2f3a', color).replace('fill="#ef7c1c"', f'fill="{color}"')
    s = s.replace('stroke="#fff" stroke-width="4"', f'stroke="{bg}" stroke-width="4"')
    s = s.replace('<circle cx="0" cy="-27" r="5" fill="#fff"/>', f'<circle cx="0" cy="-27" r="5" fill="{bg}"/>')
    s = re.sub(r'<text (?![^>]*fill="#fff")', f'<text stroke="{bg}" stroke-width="9" stroke-linejoin="round" paint-order="stroke" ', s)
    return s


def qr_png(name, color, bg):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=20, border=1)
    q.add_data(URL)
    q.make(fit=True)
    q.make_image(fill_color=color, back_color=bg).save(OUT / f"qr_{name}.png")
    return f"qr_{name}.png"


def arc_text(cx, cy, r, text, size, color, font, spacing=0.4, pid="arc"):
    """(cx, cy) 를 중심으로 하는 위쪽 반원을 따라 글자 배치. 단위 mm."""
    return (f'<svg class="arc" viewBox="0 0 104 154" style="position:absolute;inset:0;width:104mm;height:154mm;overflow:visible">'
            f'<path id="{pid}" d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}" fill="none"/>'
            f'<text font-family="{font}" font-size="{size}" fill="{color}" letter-spacing="{spacing}" text-anchor="middle">'
            f'<textPath href="#{pid}" startOffset="50%">{text}</textPath></text></svg>')


FONTS = ("https://fonts.googleapis.com/css2?family=Italiana&family=Nanum+Myeongjo:wght@400;700&family=Pinyon+Script"
         "&family=Mrs+Saint+Delafield&family=Jost:wght@300;400&family=Noto+Serif+KR:wght@300;400;600&family=Caveat:wght@500"
         "&family=Gowun+Dodum&family=Playfair+Display:ital,wght@0,400;1,400;1,500&family=Song+Myung&family=Marcellus"
         "&family=Gowun+Batang:wght@400;700&family=Cormorant+Garamond:ital,wght@0,400;1,400;1,500&family=Hahmlet:wght@300;400;600&family=Bodoni+Moda:ital,opsz,wght@0,6..96,400;1,6..96,400&display=swap")


def page(w, h, css, front, back):
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<link href="{FONTS}" rel="stylesheet">
<style>
@page {{ size: {w}mm {h}mm; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ background: #ccc; }}
body {{ word-break: keep-all; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.sheet {{ width: {w}mm; height: {h}mm; position: relative; overflow: hidden; page-break-after: always; }}
@media screen {{ .sheet {{ margin: 8mm auto; }} }}
.gap {{ display: block; height: .7em; }}
small {{ font-size: .82em; opacity: .75; }}
img {{ display: block; }}
.map svg {{ display: block; width: 100%; height: auto; }}
{css}
</style></head><body>
<section class="sheet front">{front}</section>
<section class="sheet back">{back}</section>
</body></html>"""


V = {}

# ── 1. 올리브 아치 (02) ─────────────────────────────────────────
C1, B1 = "#66753a", "#fbfaf4"
V["1_olive_arch"] = (104, 154, f"""
.sheet {{ background: {B1}; color: {C1}; }}
.front .top {{ position: absolute; top: 9.5mm; left: 10mm; right: 10mm; display: flex; justify-content: space-between; font: 300 6.3pt Jost; letter-spacing: .35em; }}
.front .ph {{ position: absolute; top: 36mm; left: 22mm; width: 60mm; height: 74mm; border-radius: 30mm 30mm 0 0; overflow: hidden; }}
.front .ph img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 22%; }}
.front .side {{ position: absolute; top: 73mm; font: 9.4pt "Pinyon Script"; white-space: nowrap; }}
.front .side.l {{ left: 15mm; transform: translate(-50%,-50%) rotate(-90deg); }}
.front .side.r {{ left: 89mm; transform: translate(-50%,-50%) rotate(90deg); }}
.front .date {{ position: absolute; top: 112mm; left: 0; right: 0; text-align: center; font: 31pt Italiana; letter-spacing: .08em; }}
.front .venue {{ position: absolute; top: 129mm; left: 0; right: 0; text-align: center; font: 400 8pt Jost; letter-spacing: .2em; }}
.back .arch {{ position: absolute; inset: 9mm 9mm 9mm; border: .25mm solid {C1}; border-radius: 44mm 44mm 1mm 1mm; padding: 15mm 7mm 5mm; display: flex; flex-direction: column; align-items: center; text-align: center; }}
.back .nm {{ font: 16.5pt Italiana; letter-spacing: .08em; }}
.back .big {{ font: 700 9.6pt/1.6 "Nanum Myeongjo"; color: {C1}; margin-top: 4mm; }}
.back .dt {{ font: 12.5pt Italiana; letter-spacing: .2em; margin-top: 1mm; }}
.back .gr {{ font: 7.4pt/1.85 "Nanum Myeongjo"; color: #444; margin-top: 4mm; }}
.back .pa {{ font: 7.8pt/1.9 "Nanum Myeongjo"; color: #333; margin-top: 3.5mm; }}
.back .pa b {{ color: {C1}; }}
.back .row {{ width: 100%; border-top: .2mm solid {C1}; margin-top: 4mm; padding-top: 3mm; display: flex; gap: 3mm; align-items: center; text-align: left; }}
.back .map {{ width: 29mm; flex: none; }}
.back dl {{ font: 6.8pt/1.6 "Nanum Myeongjo"; color: #333; display: grid; grid-template-columns: 7mm 1fr; row-gap: 1.2mm; }}
.back dt {{ color: {C1}; font-weight: 700; }}
.back .qr {{ margin-top: auto; display: flex; align-items: center; gap: 2.5mm; font: 6.6pt "Nanum Myeongjo"; }}
.back .qr img {{ width: 12mm; height: 12mm; }}
""", f"""
<div class="top"><span>SAVE</span><span>THE</span><span>DATE</span></div>
{arc_text(52, 66, 35, 'RAKJUN <tspan fill="#c9a36a">✦</tspan> EUNSONG', 8.2, C1, 'Italiana', .5)}
<div class="ph"><img src="{PHOTO('02')}"></div>
<p class="side l">We're getting married</p><p class="side r">We're getting married</p>
<p class="date">27 . 05 . 05</p>
<p class="venue">SEOUL SHILLA HOTEL · YEONGBINGWAN</p>
""", f"""
<div class="arch">
  <p class="nm">RAKJUN &amp; EUNSONG</p><p class="dt">05 / 05</p>
  <p class="gr">{GREET}</p>
  <div class="pa">{PARENTS}</div>
  <p class="big">{WHEN}<br>{WHERE}</p>
  <div class="row"><div class="map">{themed_map(C1, B1, '#333')}</div>
    <dl><dt>주소</dt><dd>{ADDR}</dd><dt>교통</dt><dd>{WAY}</dd></dl></div>
  <div class="qr"><img src="{qr_png('1', C1, B1)}"><span>모바일 청첩장<br><small>사진 · 참석 의사 전달</small></span></div>
</div>""")

# ── 2. 필기체 Wedding (19) ──────────────────────────────────────
C2, B2 = "#2b2b2b", "#f5f4f1"
V["2_script_wedding"] = (104, 154, f"""
.sheet {{ background: {B2}; color: {C2}; }}
.front .ph {{ position: absolute; top: 25mm; left: 13mm; right: 13mm; bottom: 27mm; overflow: hidden; }}
.front .ph img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 100%; }}
.front .script {{ position: absolute; top: 6mm; left: 0; right: 0; text-align: center; font: 62pt "Mrs Saint Delafield"; line-height: 1; z-index: 2; }}
.front .cap {{ position: absolute; bottom: 12.5mm; left: 0; right: 0; text-align: center; font: 400 9.6pt Jost; letter-spacing: .16em; color: #666; }}
.back .in {{ position: absolute; inset: 9mm 12mm 10mm; display: flex; flex-direction: column; align-items: center; text-align: center; }}
.back .script {{ font: 40pt/0.9 "Mrs Saint Delafield"; }}
.back .gr {{ font: 300 7.6pt/1.95 "Noto Serif KR"; margin-top: 5mm; }}
.back .sprig {{ width: 4.5mm; margin: 2mm auto 1.5mm; }}
.back .pa {{ font: 300 7.8pt/1.9 "Noto Serif KR"; }}
.back .pa b {{ font-weight: 600; }}
.back .big {{ font: 600 9.4pt/1.6 "Noto Serif KR"; margin-top: 3.5mm; }}
.back .wh {{ font: 300 7pt/1.6 "Noto Serif KR"; margin-top: 2mm; color: #555; }}
.back .row {{ display: flex; gap: 3mm; align-items: center; margin-top: 2.5mm; margin-bottom: 3mm; }}
.back .map {{ width: 24mm; }}
.back .row img {{ width: 13mm; height: 13mm; }}
.back .date {{ margin-top: auto; font: 400 11pt Jost; letter-spacing: .28em; }}
""", f"""
<p class="script">Wedding</p>
<div class="ph"><img src="{PHOTO('19')}"></div>
<p class="cap">Rakjun · Eunsong &nbsp;|&nbsp; 2027.05.05</p>
""", f"""
<div class="in">
  <p class="script">to our guest</p>
  <p class="gr">{GREET}</p>
  <svg class="sprig" viewBox="0 0 20 30"><path d="M10 29 V8 M10 18 C6 16 4 13 4 10 C7 11 9 13 10 16 M10 14 C14 12 16 9 16 6 C13 7 11 9 10 12" fill="none" stroke="{C2}" stroke-width=".8"/><circle cx="10" cy="6" r="2.2" fill="none" stroke="{C2}" stroke-width=".8"/></svg>
  <div class="pa">{PARENTS}</div>
  <p class="big">{WHEN}<br>{WHERE}</p>
  <p class="wh">{ADDR}<br>{WAY}</p>
  <div class="row"><div class="map">{themed_map(C2, B2, C2)}</div><img src="{qr_png('2', C2, B2)}"></div>
  <p class="date">2027 . 05 . 05 · 6 PM</p>
</div>""")

# ── 3. 곰인형 가로형 (26) ───────────────────────────────────────
C3, B3, Q3 = "#d06b4b", "#fffcf7", "#6b4436"
V["3_little_forever"] = (154, 104, f"""
.sheet {{ background: {B3}; color: #4a3a33; }}
.front .ph {{ position: absolute; top: 0; left: 0; right: 0; height: 78mm; overflow: hidden; }}
.front .ph img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 35%; }}
.front .script {{ position: absolute; left: 12mm; top: 80mm; font: 500 21pt Caveat; color: {C3}; }}
.front .info {{ position: absolute; right: 12mm; top: 81.5mm; text-align: right; font: 400 9.6pt/1.6 Jost; letter-spacing: .2em; }}
.front .stamp {{ position: absolute; top: 7mm; right: 9mm; width: 25mm; height: 25mm; }}
.back .l {{ position: absolute; left: 13mm; top: 14mm; font: 400 6.6pt/2 Jost; letter-spacing: .25em; }}
.back .l b {{ display: block; font-weight: 400; font-size: 11.5pt; letter-spacing: .2em; color: {C3}; margin-top: 2mm; line-height: 1.7; }}
.back .r {{ position: absolute; left: 56mm; right: 13mm; top: 12mm; font: 7.8pt/1.95 "Gowun Dodum"; }}
.back .pa {{ margin-top: 3.5mm; color: {C3}; line-height: 1.9; }}
.back .pa small {{ color: #4a3a33; }}
.back .wh {{ margin-top: 3.5mm; font-size: 10pt; line-height: 1.7; color: #2f241f; }}
.back .map {{ position: absolute; left: 13mm; bottom: 11mm; width: 32mm; }}
.back .qr {{ position: absolute; right: 13mm; bottom: 11mm; display: flex; align-items: center; gap: 2.5mm; font: 6.8pt/1.6 "Gowun Dodum"; text-align: right; }}
.back .qr img {{ width: 13mm; height: 13mm; }}
""", f"""
<div class="ph"><img src="{PHOTO('26')}"></div>
<svg class="stamp" viewBox="0 0 50 50"><circle cx="25" cy="25" r="23.5" fill="none" stroke="#fff" stroke-width=".7"/>
<path id="st" d="M25,25 m-18,0 a18,18 0 1,1 36,0 a18,18 0 1,1 -36,0" fill="none"/>
<text font-family="Jost" font-size="4.4" fill="#fff" letter-spacing=".9"><textPath href="#st" textLength="110" lengthAdjust="spacing">SAVE THE DATE · 05.05.2027 ·</textPath></text>
<text x="25" y="27.5" font-family="Caveat" font-size="9" fill="#fff" text-anchor="middle">6pm</text></svg>
<p class="script">two of us, and a little forever</p>
<p class="info">RAKJUN &amp; EUNSONG<br>2027. 05. 05 WED 6PM</p>
""", f"""
<p class="l">THE WEDDING OF<b>RAKJUN<br>+<br>EUNSONG</b></p>
<div class="r"><p>{GREET}</p><div class="pa">{PARENTS}</div><p class="wh">{WHEN}<br>{WHERE}</p></div>
<div class="map">{themed_map(C3, B3, '#4a3a33')}</div>
<div class="qr"><span>{ADDR}<br>{WAY}<br><b style="color:{C3}">모바일 청첩장 →</b></span><img src="{qr_png('3', Q3, B3)}"></div>
""")

# ── 4. 레트로 케이크 가로형 (32) ────────────────────────────────
C4, B4 = "#b8322a", "#fbf1e5"
V["4_happy_wedding_day"] = (154, 104, f"""
.sheet {{ background: {B4}; color: #3d2a25; }}
.front .ph {{ position: absolute; top: 0; bottom: 0; left: 0; width: 98mm; overflow: hidden; }}
.front .ph img {{ width: 100%; height: 100%; object-fit: cover; object-position: 55% center; }}
.front .r {{ position: absolute; left: 98mm; right: 3mm; top: 0; bottom: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; color: {C4}; }}
.front .big {{ font: italic 500 25pt/1 "Playfair Display"; }}
.front .heart {{ font-size: 8.8pt; margin: 3mm 0 2mm; }}
.front .d {{ font: 400 14pt "Playfair Display"; letter-spacing: .12em; }}
.front .s {{ font: 400 7.6pt/1.8 Jost; letter-spacing: .25em; margin-top: 2mm; color: #3d2a25; }}
.front .nm {{ position: absolute; bottom: 8.5mm; font: italic 10.5pt "Playfair Display"; letter-spacing: .08em; }}
.back .frame {{ position: absolute; inset: 7mm; border: .3mm solid {C4}; }}
.back .frame::after {{ content: ""; position: absolute; inset: 1mm; border: .15mm solid {C4}; }}
.back .l {{ position: absolute; left: 13mm; top: 12mm; width: 64mm; font: 7.6pt/1.95 "Song Myung"; }}
.back .l h2 {{ font: 12.1pt "Song Myung"; color: {C4}; font-weight: 400; margin-bottom: 3mm; }}
.back .pa {{ margin-top: 3mm; }}
.back .pa b {{ color: {C4}; font-weight: 400; }}
.back .r {{ position: absolute; left: 84mm; right: 13mm; top: 12mm; bottom: 12mm; display: flex; flex-direction: column; }}
.back .dd {{ font: italic 30pt/1 "Playfair Display"; color: {C4}; }}
.back .dw {{ font: 400 8pt Jost; letter-spacing: .25em; margin-top: 1.5mm; }}
.back .pl {{ font: 11.5pt "Song Myung"; margin-top: 2.5mm; }}
.back .bot {{ margin-top: auto; display: flex; gap: 2.5mm; align-items: flex-end; }}
.back .map {{ width: 30mm; }}
.back .bot p {{ font: 6.3pt/1.6 "Song Myung"; }}
.back .bot img {{ width: 12mm; height: 12mm; margin-bottom: 1.5mm; }}
""", f"""
<div class="ph"><img src="{PHOTO('32')}"></div>
<div class="r"><p class="big">Happy<br>Wedding<br>Day!</p><p class="heart">♥</p>
<p class="d">05 . 05 . 2027</p><p class="s">WEDNESDAY 6 PM<br>SEOUL SHILLA HOTEL</p>
<p class="nm">Rakjun &amp; Eunsong</p></div>
""", f"""
<div class="frame"></div>
<div class="l"><h2>저희 결혼합니다</h2><p>{GREET}</p><div class="pa">{PARENTS}</div></div>
<div class="r"><p class="dd">05.05</p><p class="dw">WEDNESDAY · 6 PM</p><p class="pl">{WHERE}</p>
<div class="bot"><div class="map">{themed_map(C4, B4, '#3d2a25')}</div>
<div><img src="{qr_png('4', C4, B4)}"><p>{ADDR}<br>동대입구역 셔틀버스<br>모바일 청첩장</p></div></div></div>
""")

# ── 5. WE ARE GETTING MARRIED 아치 (34) ─────────────────────────
C5, B5, BB5 = "#6e2c33", "#f1eae3", "#f8f4ef"
V["5_getting_married"] = (104, 154, f"""
.front {{ background: {B5}; color: {C5}; }}
.front .d {{ position: absolute; top: 14mm; left: 0; right: 0; text-align: center; font: 12.5pt Marcellus; letter-spacing: .25em; }}
.front .ph {{ position: absolute; top: 50mm; left: 15mm; right: 15mm; bottom: -3mm; border-radius: 38mm 38mm 0 0; overflow: hidden; }}
.front .ph img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 40%; }}
.back {{ background: {BB5}; color: #3a2d2a; }}
.back .in {{ position: absolute; inset: 11mm 11mm 10mm; display: flex; flex-direction: column; align-items: center; text-align: center; }}
.back .hd {{ display: flex; align-items: center; gap: 3mm; width: 100%; font: 6.8pt/1.3 Marcellus; letter-spacing: .2em; color: {C5}; }}
.back .hd i {{ flex: 1; height: .2mm; background: {C5}; opacity: .6; }}
.back h2 {{ font: 700 12.5pt "Gowun Batang"; margin-top: 4mm; }}
.back .gr {{ font: 7.6pt/1.9 "Gowun Batang"; margin-top: 3mm; }}
.back .pa {{ font: 7.8pt/1.9 "Gowun Batang"; margin-top: 3mm; }}
.back .map {{ width: 34mm; margin-top: 3.5mm; }}
.back .wh {{ font: 11pt Marcellus; letter-spacing: .06em; margin-top: 3mm; color: {C5}; line-height: 1.5; }}
.back .wh span {{ display: block; font: 700 10pt "Gowun Batang"; letter-spacing: 0; }}
.back .ft {{ margin-top: auto; display: flex; align-items: center; gap: 2.5mm; font: 6.6pt/1.6 "Gowun Batang"; text-align: left; color: #6a5b55; }}
.back .ft img {{ width: 12mm; height: 12mm; }}
""", f"""
<p class="d">27 &nbsp;|&nbsp; 05 &nbsp;|&nbsp; 05</p>
{arc_text(52, 88, 42, 'WE ARE GETTING MARRIED!', 6.0, C5, 'Marcellus', .7, 'arc5')}
<div class="ph"><img src="{PHOTO('34')}"></div>
""", f"""
<div class="in">
  <div class="hd"><i></i><span>WEDDING<br>INVITATION</span><i></i></div>
  <h2>저희 결혼합니다</h2>
  <p class="gr">{GREET}</p>
  <div class="pa">{PARENTS}</div>
  <div class="map">{themed_map(C5, BB5, '#3a2d2a')}</div>
  <p class="wh">05.05 WED 18:00 <span>{WHERE}</span></p>
  <div class="ft"><img src="{qr_png('5', C5, BB5)}"><span>{ADDR}<br>{WAY}</span></div>
</div>""")

# ── 6. 매거진 에디토리얼 (39) ───────────────────────────────────
C6, R6, B6 = "#1d1d1d", "#a8262e", "#ffffff"
V["6_editorial"] = (104, 154, f"""
.sheet {{ background: {B6}; color: {C6}; }}
.front .mast {{ position: absolute; top: 9.5mm; left: 0; right: 0; text-align: center; font: 400 19pt "Bodoni Moda"; letter-spacing: .02em; }}
.front .mast i {{ color: {R6}; }}
.front .sub {{ position: absolute; top: 21.5mm; left: 10mm; right: 10mm; display: flex; justify-content: space-between; border-top: .2mm solid {C6}; padding-top: 1.2mm; font: 400 5.9pt Jost; letter-spacing: .3em; }}
.front .ph {{ position: absolute; top: 27mm; left: 0; right: 0; bottom: 27mm; overflow: hidden; }}
.front .ph img {{ width: 100%; height: 100%; object-fit: cover; object-position: center 12%; }}
.front .dd {{ position: absolute; left: 10mm; bottom: 10mm; font: italic 31pt/1 "Bodoni Moda"; color: {R6}; }}
.front .rt {{ position: absolute; right: 10mm; bottom: 10.5mm; text-align: right; font: 400 7.6pt/1.8 Jost; letter-spacing: .22em; }}
.back .in {{ position: absolute; inset: 11mm 10mm 10mm; display: flex; flex-direction: column; }}
.back h2 {{ font: italic 400 16.5pt/1.2 "Bodoni Moda"; }}
.back .v.big {{ font-size: 9.6pt; font-weight: 600; }}
.back .v .pl {{ font-size: 9pt; font-weight: 600; }}
.back h2 i {{ color: {R6}; }}
.back .rule {{ height: .2mm; background: {C6}; margin: 3mm 0 1mm; }}
.back .rw {{ display: grid; grid-template-columns: 17mm 1fr; border-bottom: .15mm solid #d8d8d8; padding: 2.4mm 0; }}
.back .k {{ font: italic 7.8pt "Bodoni Moda"; color: {R6}; }}
.back .v {{ font: 300 7.3pt/1.85 "Noto Serif KR"; }}
.back .v b {{ font-weight: 600; }}
.back .dir {{ display: flex; gap: 2.5mm; align-items: center; }}
.back .map {{ width: 27mm; flex: none; }}
.back .ft {{ margin-top: auto; display: flex; justify-content: space-between; align-items: flex-end; }}
.back .ft p {{ font: 400 5.9pt/1.8 Jost; letter-spacing: .25em; }}
.back .ft img {{ width: 12.5mm; height: 12.5mm; }}
""", f"""
<p class="mast">RAKJUN <i>&amp;</i> EUNSONG</p>
<div class="sub"><span>THE WEDDING ISSUE</span><span>VOL. 2027</span></div>
<div class="ph"><img src="{PHOTO('39')}"></div>
<p class="dd">05.05</p>
<p class="rt">WEDNESDAY 6 PM<br>SEOUL SHILLA HOTEL<br>YEONGBINGWAN</p>
""", f"""
<div class="in">
  <h2>The Wedding of<br>Rakjun <i>&amp;</i> Eunsong</h2>
  <div class="rule"></div>
  <div class="rw"><p class="k">Invitation</p><p class="v">{GREET}</p></div>
  <div class="rw"><p class="k">Family</p><div class="v">{PARENTS}</div></div>
  <div class="rw"><p class="k">Date</p><p class="v big">{WHEN}</p></div>
  <div class="rw"><p class="k">Venue</p><div class="v dir"><div class="map">{themed_map(R6, B6, C6)}</div><p><span class="pl">{WHERE}</span><br>{ADDR}<br>{WAY}</p></div></div>
  <div class="ft"><p>MOBILE INVITATION<br>SCAN THE CODE →</p><img src="{qr_png('6', C6, B6)}"></div>
</div>""")

# ── 7. Save the date (33) — 모바일 첫 화면 이미지로도 사용 ──────
C7, B7 = "#8a2b33", "#f7f1ea"
FRONT7_CSS = """
.s7 {{ position: absolute; inset: 0; background: #e9e1d8; overflow: hidden; }}
.s7 img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center top; }}
.s7 .t {{ position: absolute; left: 0; right: 0; top: {top}; text-align: center; color: {c}; }}
.s7 .k {{ font: 400 {k} Jost; letter-spacing: .42em; }}
.s7 .n {{ font: italic 400 {n}/1.02 "Cormorant Garamond"; margin-top: {gap}; }}
.s7 .n i {{ font-size: .62em; margin: 0 .15em; }}
.s7 .d {{ font: 400 {d} Jost; letter-spacing: .3em; margin-top: {gap}; }}
.s7 .b {{ position: absolute; left: 0; right: 0; bottom: {bot}; text-align: center; color: #fff; font: 400 {b} Hahmlet; letter-spacing: .12em; text-shadow: 0 0 8px rgba(0,0,0,.25); }}
"""
FRONT7 = """<div class="s7"><img src="{src}">
<div class="t"><p class="k">SAVE THE DATE</p><p class="n">Rakjun <i>&amp;</i> Eunsong</p><p class="d">2027. 05. 05 &nbsp;WED &nbsp;6PM</p></div>
<p class="b">서울신라호텔 영빈관</p></div>"""
V["7_save_the_date"] = (104, 154, FRONT7_CSS.format(top="10.5mm", c=C7, k="7pt", n="26pt", gap="1.8mm", d="9pt", bot="9mm", b="10pt") + f"""
.back {{ background: {B7}; color: #3a2d2a; }}
.back .in {{ position: absolute; inset: 11mm 11mm 10mm; display: flex; flex-direction: column; align-items: center; text-align: center; }}
.back .k {{ font: 400 6.8pt Jost; letter-spacing: .42em; color: {C7}; }}
.back .nm {{ font: italic 20pt/1.1 "Cormorant Garamond"; color: {C7}; margin-top: 2mm; }}
.back .gr {{ font: 300 7.6pt/1.95 Hahmlet; margin-top: 5mm; }}
.back .pa {{ font: 300 7.8pt/1.95 Hahmlet; margin-top: 4mm; }}
.back .pa b {{ font-weight: 600; color: {C7}; }}
.back .wh {{ margin-top: 4mm; font: 600 9.8pt/1.65 Hahmlet; }}
.back .wh span {{ display: block; font: 400 6.6pt Jost; letter-spacing: .3em; color: {C7}; }}
.back .row {{ margin-top: auto; width: 100%; border-top: .2mm solid {C7}; padding-top: 3mm; display: flex; align-items: center; gap: 3mm; text-align: left; }}
.back .map {{ width: 28mm; flex: none; }}
.back .row p {{ flex: 1; font: 300 6.8pt/1.65 Hahmlet; }}
.back .row img {{ width: 13mm; height: 13mm; }}
""", FRONT7.format(src=PHOTO("33")), f"""
<div class="in">
  <p class="k">WEDDING INVITATION</p>
  <p class="nm">Rakjun &amp; Eunsong</p>
  <p class="gr">{GREET}</p>
  <div class="pa">{PARENTS}</div>
  <p class="wh"><span>SAVE THE DATE</span>{WHEN}<br>{WHERE}</p>
  <div class="row"><div class="map">{themed_map(C7, B7, '#3a2d2a')}</div>
    <p>{ADDR}<br>{WAY}<br><b style="color:{C7}">모바일 청첩장 →</b></p><img src="{qr_png('7', C7, B7)}"></div>
</div>""")


def mobile_hero():
    """7번 앞면을 휴대폰 화면 비율(1080×1920)로 만들어 images/design/hero.jpg 로 저장."""
    from PIL import Image
    css = FRONT7_CSS.format(top="44px", c=C7, k="9.5px", n="37px", gap="7px", d="10.5px", bot="34px", b="13px")
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet">
<style>* {{ margin:0; padding:0; box-sizing:border-box; }} html,body {{ width:360px; height:640px; overflow:hidden; }}
.sheet {{ position:relative; width:360px; height:640px; }} {css}</style></head>
<body><div class="sheet">{FRONT7.format(src=PHOTO("33"))}</div></body></html>"""
    f = OUT / "mobile_hero.html"
    f.write_text(html, encoding="utf-8")
    png = OUT / "mobile_hero.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--force-device-scale-factor=3", "--window-size=360,640", "--virtual-time-budget=15000",
                    f"--screenshot={png}", f.as_uri()], capture_output=True)
    dest = ROOT / "images" / "design"
    dest.mkdir(exist_ok=True)
    Image.open(png).convert("RGB").crop((0, 0, 1080, 1920)).save(dest / "hero.jpg", quality=86, optimize=True, progressive=True)
    print("완료: images/design/hero.jpg")



def fix_boxes(pdf, w, h):
    """오프린트미 템플릿과 같은 정확한 크기 + 재단선(TrimBox, 1mm) + 안전영역(ArtBox, 3mm) 정보."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    mm = 72 / 25.4
    W, H = w * mm, h * mm
    r, wr = PdfReader(str(pdf)), PdfWriter()
    for pg in r.pages:
        box = RectangleObject([0, 0, W, H])
        pg.mediabox = box; pg.cropbox = box; pg.bleedbox = box
        pg.trimbox = RectangleObject([1 * mm, 1 * mm, W - 1 * mm, H - 1 * mm])
        pg.artbox = RectangleObject([3 * mm, 3 * mm, W - 3 * mm, H - 3 * mm])
        wr.add_page(pg)
    with open(pdf, "wb") as f:
        wr.write(f)


def build():
    from PIL import Image
    fronts = []
    for name, (w, h, css, front, back) in V.items():
        # w×h 는 재단 여백 3mm 포함 크기 (완성 크기는 사방 3mm 작음)
        html = page(w, h, css, front, back)
        f = OUT / f"v{name}.html"
        f.write_text(html, encoding="utf-8")
        pdf = OUT / f"청첩장_v{name}.pdf"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                        "--virtual-time-budget=15000", f"--print-to-pdf={pdf}", f.as_uri()], capture_output=True)
        fix_boxes(pdf, w, h)
        prefix = OUT / f"미리보기_v{name}"
        subprocess.run(["pdftoppm", "-r", "150", "-png", str(pdf), str(prefix)], check=True)
        a, b = Image.open(f"{prefix}-1.png"), Image.open(f"{prefix}-2.png")
        s = Image.new("RGB", (a.width + b.width + 40, max(a.height, b.height)), "#bbb")
        s.paste(a, (0, 0)); s.paste(b, (a.width + 40, 0))
        s.save(OUT / f"미리보기_v{name}.png")
        Path(f"{prefix}-1.png").unlink(); Path(f"{prefix}-2.png").unlink()
        fronts.append(a)
        print("완료:", pdf.name)
    return fronts


if __name__ == "__main__":
    import sys
    if "--hero" not in sys.argv:
        build()
    mobile_hero()
