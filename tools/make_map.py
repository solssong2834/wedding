#!/usr/bin/env python3
"""OpenStreetMap 데이터로 종이 청첩장용 약도(SVG)를 만듭니다.
사용법: python3 tools/make_map.py osm.json bld.json print/map.svg
(osm.json / bld.json 은 Overpass API 에서 받은 도로·건물 데이터)
"""
import json, math, sys

osm, bld, out = sys.argv[1:4]
els = json.load(open(osm))["elements"] + json.load(open(bld))["elements"]

# 보여줄 범위 (위도/경도)
LAT0, LAT1 = 37.5541, 37.5606
LON0, LON1 = 127.0012, 127.0102
W = 600
K = W / ((LON1 - LON0) * math.cos(math.radians(37.557)))
H = round((LAT1 - LAT0) * K)


def xy(lat, lon):
    return ((lon - LON0) * math.cos(math.radians(37.557)) * K, (LAT1 - lat) * K)


def path(geom, close=False):
    pts = [xy(p["lat"], p["lon"]) for p in geom]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return d + ("Z" if close else "")


INK, SUB, ACC = "#3b3330", "#9a8f87", "#8e2f3a"
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Gowun Batang, serif">',
       f'<rect width="{W}" height="{H}" fill="#f3ede4"/>']

parks, roads, hotel, arena = [], {}, None, None
for e in els:
    t = e.get("tags", {})
    if e["type"] != "way" or "geometry" not in e:
        continue
    if t.get("leisure") == "park":
        parks.append(e)
    elif t.get("highway") in ("trunk", "primary", "secondary", "tertiary"):
        roads.setdefault(t.get("name", ""), []).append(e)
    elif t.get("name") == "서울신라호텔":
        hotel = e
    elif t.get("name") == "장충체육관":
        arena = e

for e in parks:
    svg.append(f'<path d="{path(e["geometry"], True)}" fill="#e4e4d4" stroke="none"/>')
if arena:
    svg.append(f'<path d="{path(arena["geometry"], True)}" fill="#e2d8cc"/>')
if hotel:
    pass

for name, ways in roads.items():
    wdt = 14 if ways[0]["tags"]["highway"] in ("trunk", "primary") else 9
    for e in ways:
        svg.append(f'<path d="{path(e["geometry"])}" fill="none" stroke="#d6cabd" stroke-width="{wdt + 2}" stroke-linecap="round" stroke-linejoin="round"/>')
for name, ways in roads.items():
    wdt = 14 if ways[0]["tags"]["highway"] in ("trunk", "primary") else 9
    for e in ways:
        svg.append(f'<path d="{path(e["geometry"])}" fill="none" stroke="#ffffff" stroke-width="{wdt}" stroke-linecap="round" stroke-linejoin="round"/>')

# 도로 이름: 지정한 위치에서 가장 가까운 도로 방향으로
LABELS = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
for name, (lat, lon) in LABELS.items():
    lx, ly = xy(lat, lon)
    best = None
    for e in roads.get(name, []):
        g = [xy(p["lat"], p["lon"]) for p in e["geometry"]]
        for a, b in zip(g, g[1:]):
            d = math.dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (lx, ly))
            if best is None or d < best[0]:
                best = (d, a, b)
    _, (x1, y1), (x2, y2) = best
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    svg.append(f'<text x="{lx:.1f}" y="{ly:.1f}" transform="rotate({ang:.1f} {lx:.1f} {ly:.1f})" font-size="24" fill="{SUB}" text-anchor="middle" dy="-17">{name}</text>')

# 역
sx, sy = xy(37.5590607, 127.005727)
svg.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="17" fill="#ef7c1c" stroke="#fff" stroke-width="3"/>'
           f'<text x="{sx:.1f}" y="{sy + 7:.1f}" font-size="20" font-family="Arial, sans-serif" font-weight="700" fill="#fff" text-anchor="middle">3</text>'
           f'<text x="{sx - 24:.1f}" y="{sy - 4:.1f}" font-size="27" fill="{INK}" text-anchor="end">동대입구역</text>')
# 장충체육관
if arena:
    g = arena["geometry"]
    ax, ay = xy(sum(p["lat"] for p in g) / len(g), sum(p["lon"] for p in g) / len(g))
    svg.append(f'<text x="{ax:.1f}" y="{ay + 5:.1f}" font-size="21" fill="{SUB}" text-anchor="middle">장충체육관</text>')
# 호텔 표시
hx, hy = xy(37.55599, 127.00514)
svg.append(f'<g transform="translate({hx:.1f},{hy:.1f}) scale(1.5)">'
           f'<path d="M0,0 C-11,-15 -13,-21 -13,-27 A13,13 0 1 1 13,-27 C13,-21 11,-15 0,0Z" fill="{ACC}"/>'
           f'<circle cx="0" cy="-27" r="5" fill="#fff"/></g>'
           f'<text x="{hx + 26:.1f}" y="{hy - 30:.1f}" font-size="29" font-weight="700" fill="{ACC}">서울신라호텔</text>'
           f'<text x="{hx + 26:.1f}" y="{hy + 3:.1f}" font-size="25" fill="{ACC}">영빈관</text>')
svg.append(f'<text x="{W - 8}" y="{H - 8}" font-size="13" fill="{SUB}" text-anchor="end" font-family="Arial, sans-serif">© OpenStreetMap contributors</text>')
svg.append("</svg>")
open(out, "w").write("\n".join(svg))
print(out, W, H)
