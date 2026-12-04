#!/usr/bin/env python3
"""배포 주소를 청첩장에 등록하고 QR 코드를 만듭니다.

사용법:  python3 tools/set_url.py https://아이디.github.io/wedding/
결과:
  - config.js 의 siteUrl, index.html 의 링크 미리보기(og:url, og:image)를 주소로 채움
  - qr/qr.png (인쇄용 고해상도), qr/qr.svg (확대해도 깨지지 않음), qr/qr_card.png (안내 문구 포함)
필요: pip3 install "qrcode[pil]"
"""
import re, sys
from pathlib import Path
import qrcode
import qrcode.image.svg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
INK = "#3b3330"


def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith("http"):
        sys.exit("사용법: python3 tools/set_url.py https://주소/")
    url = sys.argv[1].strip()
    if not url.endswith("/") and not url.endswith(".html"):
        url += "/"

    cfg = ROOT / "config.js"
    cfg.write_text(re.sub(r'siteUrl:\s*"[^"]*"', f'siteUrl: "{url}"', cfg.read_text(encoding="utf-8"), count=1), encoding="utf-8")
    base = url.rsplit("/", 1)[0] + "/"
    html = ROOT / "index.html"
    h = html.read_text(encoding="utf-8")
    h = re.sub(r'(<meta property="og:url" content=")[^"]*"', rf'\g<1>{url}"', h)
    h = re.sub(r'(<meta property="og:image" content=")[^"]*"', rf'\g<1>{base}images/og.jpg"', h)
    html.write_text(h, encoding="utf-8")

    out = ROOT / "qr"
    out.mkdir(exist_ok=True)
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=24, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    png = qr.make_image(fill_color=INK, back_color="white").convert("RGB")
    png.save(out / "qr.png")
    qr.make_image(image_factory=qrcode.image.svg.SvgPathImage).save(str(out / "qr.svg"))
    card(png, out / "qr_card.png")
    print("주소 등록 완료:", url)
    print("QR 저장:", out / "qr.png", "/ qr.svg / qr_card.png")


def font(size):
    for f in ["/System/Library/Fonts/AppleSDGothicNeo.ttc", "/System/Library/Fonts/Supplemental/AppleGothic.ttf",
              "C:/Windows/Fonts/malgun.ttf", "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"]:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def card(qr_img, path):
    W, H = 1200, 1500
    c = Image.new("RGB", (W, H), "#faf7f2")
    d = ImageDraw.Draw(c)
    q = qr_img.resize((760, 760), Image.NEAREST)
    c.paste(q, ((W - 760) // 2, 330))
    def center(y, text, size, color=INK):
        f = font(size)
        w = d.textlength(text, font=f)
        d.text(((W - w) / 2, y), text, font=f, fill=color)
    center(120, "최락준 ♥ 이은송", 64)
    center(220, "2027. 05. 05  WED  PM 6:00", 38, "#8e2f3a")
    center(1140, "서울신라호텔 영빈관", 44)
    center(1230, "QR을 찍으면 모바일 청첩장으로 연결됩니다", 32, "#8a7f78")
    c.save(path)


if __name__ == "__main__":
    main()
