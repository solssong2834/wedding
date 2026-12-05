#!/usr/bin/env python3
"""비교용 B안 모바일 청첩장(b/index.html)을 index.html 에서 만들어 냅니다.

사용법:  python3 tools/make_variant.py
- 내용(이름·사진·계좌 등)은 A안과 똑같이 config.js 를 쓰고, b/variant.js 의 값만 덮어씁니다.
- index.html 을 고친 뒤에는 이 스크립트를 다시 실행하세요. (update_photos.py 가 자동으로 실행합니다)
- 주소: <사이트 주소>/b/
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Italiana&family=Pinyon+Script'
         '&family=Nanum+Myeongjo:wght@400;700&display=swap" rel="stylesheet">')


def main():
    s = (ROOT / "index.html").read_text(encoding="utf-8")
    s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">', 1)
    s = s.replace('<link rel="stylesheet"', FONTS + '\n<link rel="stylesheet"', 1)
    m = re.search(r'<script src="config\.js[^"]*"></script>', s)
    s = s[: m.end()] + '\n<script src="b/variant.js"></script>' + s[m.end():]
    s = re.sub(r'(<meta property="og:url" content="[^"]*?)/?(")', r"\1/b/\2", s, count=1)
    s = s.replace('<meta name="theme-color" content="#faf7f2">', '<meta name="theme-color" content="#fbfaf4">')
    out = ROOT / "b" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(s, encoding="utf-8")
    print("만듦:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
