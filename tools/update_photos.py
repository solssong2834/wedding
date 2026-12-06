#!/usr/bin/env python3
"""사진/ 폴더의 원본을 웹용으로 줄여 images/ 에 넣고, 갤러리 목록(images/gallery.js)을 다시 만듭니다.

사용법:  python3 tools/update_photos.py
- 사진을 추가/삭제/교체하려면 사진/ 폴더만 바꾸고 이 스크립트를 다시 실행하세요.
- 갤러리 순서 = 파일 이름 순서. 순서를 바꾸고 싶으면 파일 이름 앞에 01_, 02_ 처럼 붙이세요.
"""
import json, re, sys
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "사진"
OUT = ROOT / "images"
THUMB = OUT / "thumb"
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


def web_name(p: Path) -> str:
    return re.sub(r"\s+", "_", p.stem) + ".jpg"


def save(im, path, long_side, quality):
    im = im.copy()
    im.thumbnail((long_side, long_side), Image.LANCZOS)
    im.save(path, "JPEG", quality=quality, optimize=True, progressive=True)


def sig(p: Path) -> str:
    st = p.stat()
    return f"{p.relative_to(SRC)}|{st.st_size}|{st.st_mtime_ns}"


def main():
    OUT.mkdir(exist_ok=True)
    man_path = OUT / ".sources.json"
    try:
        manifest = json.loads(man_path.read_text(encoding="utf-8"))
    except Exception:
        manifest = {}
    THUMB.mkdir(exist_ok=True)
    srcs = sorted(p for p in SRC.iterdir() if p.suffix.lower() in EXTS)
    if not srcs:
        sys.exit("사진/ 폴더에 사진이 없습니다.")
    names, gallery, extras = set(), [], []
    for p in srcs:
        name = web_name(p)
        names.add(name)
        big, small = OUT / name, THUMB / name
        if not big.exists() or not small.exists() or manifest.get(name) != sig(p):
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            save(im, big, 1800, 82)
            save(im, small, 700, 78)
            manifest[name] = sig(p)
            print("  변환:", name)
        with Image.open(big) as im:
            gallery.append({"src": name, "w": im.width, "h": im.height})
    # 사진/대표/ : 갤러리에는 안 나오고 표지·신랑·신부 등에만 쓰는 사진
    extra = SRC / "대표"
    if extra.is_dir():
        for p in sorted(x for x in extra.iterdir() if x.suffix.lower() in EXTS):
            name = web_name(p)
            names.add(name)
            extras.append(name)
            big = OUT / name
            if not big.exists() or not (THUMB / name).exists() or manifest.get(name) != sig(p):
                im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
                save(im, big, 1800, 82)
                save(im, THUMB / name, 700, 78)
                manifest[name] = sig(p)
                print("  변환(대표):", name)
    # 사진/ 에서 지운 사진은 images/ 에서도 정리
    for d in (OUT, THUMB):
        for f in d.glob("*.jpg"):
            if f.name not in names and f.name != "og.jpg":
                f.unlink()
                manifest.pop(f.name, None)
                print("  삭제:", f.name)
    man_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=0), encoding="utf-8")
    (OUT / "gallery.js").write_text(
        "// 자동 생성 파일 — tools/update_photos.py 가 만듭니다. 직접 고치지 마세요.\n"
        "window.GALLERY = " + json.dumps(gallery, ensure_ascii=False, indent=1) + ";\n"
        "// 사진/대표/ (갤러리에는 안 나오는 표지·신랑·신부 등)\n"
        "window.EXTRA_PHOTOS = " + json.dumps(extras, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    make_og(names)
    stamp_version()
    if (ROOT / "b" / "variant.js").exists():
        sys.path.insert(0, str(ROOT / "tools"))
        import make_variant
        make_variant.main()
    print(f"완료: 사진 {len(gallery)}장")


def stamp_version():
    """휴대폰에 예전 파일이 남아 섞이지 않도록 index.html 의 파일 주소에 버전 번호를 붙입니다."""
    import time
    html = ROOT / "index.html"
    v = time.strftime("%Y%m%d%H%M")
    s = re.sub(r'((?:src|href)="(?:config\.js|app\.js|style\.css|images/gallery\.js))(?:\?v=\w+)?"',
               rf'\1?v={v}"', html.read_text(encoding="utf-8"))
    html.write_text(s, encoding="utf-8")


def make_og(names):
    """카카오톡/문자 링크 미리보기용 대표 이미지 (images/og.jpg)."""
    cfg = (ROOT / "config.js").read_text(encoding="utf-8")
    m = re.search(r'cover:\s*"([^"]+)"', cfg)
    cover = m.group(1) if m and m.group(1) in names else sorted(names)[0]
    if not m or m.group(1) not in names:
        print(f"  주의: config.js 의 cover 사진을 찾지 못해 {cover} 를 대표사진으로 씁니다.")
    im = Image.open(OUT / cover)
    w, h = im.size
    tw, th = 800, 1000  # 4:5 세로형 (카카오톡 미리보기에서 잘 보임)
    scale = max(tw / w, th / h)
    im = im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
    left = (im.width - tw) // 2
    top = max(0, int((im.height - th) * 0.25))
    im.crop((left, top, left + tw, top + th)).save(OUT / "og.jpg", "JPEG", quality=85)


if __name__ == "__main__":
    main()
