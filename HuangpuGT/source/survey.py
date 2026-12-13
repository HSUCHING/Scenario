"""Extract Yan'an Elevated Road from a Geofabrik Shanghai snapshot. See docs/ROUTE.md."""
from pathlib import Path
import hashlib
import json
import re
import sys

import numpy as np
import osmium
import pyproj
import shapely as geo

ROOT = Path(__file__).resolve().parents[1]
PBF = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tools/survey/shanghai.pbf"
DIGEST = "7bc3555c8d0df513d0428df2b99532dc8aa854eeb5fba87611d96be490ec1b40"
ORIGIN = [121.4836270, 31.2336483]
SOURCE = "https://download.geofabrik.de/asia/china/shanghai/shanghai-261212.osm.pbf"
PROJECT = pyproj.Transformer.from_crs(
    "EPSG:4326", f"+proj=aeqd +lon_0={ORIGIN[0]} +lat_0={ORIGIN[1]} +ellps=WGS84 +units=m",
    always_xy=True)
NAME = "延安高架路"
ROADS = {"trunk", "motorway", "primary", "secondary", "tertiary", "residential", "unclassified"}


def ways(*keys):
    return (osmium.FileProcessor(str(PBF)).with_locations()
            .with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
            .with_filter(osmium.filter.KeyFilter(*keys)))


def coords(w):
    points = np.array([(n.lon, n.lat) for n in w.nodes])
    x, y = PROJECT.transform(*points.T)
    return np.column_stack((x, -y))


def integer(t, key):
    value = t.get(key, "")
    return int(value) if re.fullmatch(r"-?\d+", value) else 0


def road(w):
    t = w.tags
    return dict(id=w.id, name=t.get("name", ""), type=t["highway"],
                lanes=integer(t, "lanes"), layer=integer(t, "layer"),
                bridge=t.get("bridge", "no") != "no", tunnel=t.get("tunnel", "no") != "no")


def mainlines():
    links = {}
    for w in ways("highway"):
        if w.tags.get("name") == NAME and w.tags["highway"] in ("motorway", "trunk"):
            assert w.tags.get("oneway") == "yes" and w.nodes[0].ref not in links, w.id
            links[w.nodes[0].ref] = (w.nodes[-1].ref, road(w), coords(w))
    starts = set(links) - {link[0] for link in links.values()}
    assert starts == {677797898, 832432220}
    for direction, node in [("west", 677797898), ("east", 832432220)]:
        sections, points = [], []
        while node in links:
            node, data, path = links.pop(node)
            if points:
                assert np.array_equal(points[-1], path[0])
                points.pop()
            data["start"] = len(points)
            points.extend(path)
            data["end"] = len(points) - 1
            sections.append(data)
        yield direction, np.array(points), sections
    assert not links


def sample(raw, sections):
    # Smooth corners from sparse OSM vertices with a symmetric low-pass filter.
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(raw, axis=0), axis=1))]
    assert np.all(np.diff(s) > 0)
    d = np.linspace(0, s[-1], round(s[-1]/4) + 1)
    for section in sections:
        for key in ("start", "end"):
            section[key] = int(np.argmin(abs(d - s[section[key]])))
        assert section["start"] < section["end"]
    kernel = np.exp(-.5 * (np.arange(-12, 13) / 3.5)**2)
    def smooth(values):
        line = np.interp(d, s, values)
        reflected = np.pad(line, 12, mode="reflect", reflect_type="odd")
        return np.convolve(reflected, kernel / kernel.sum(), mode="valid")
    points = np.column_stack([smooth(a) for a in raw.T]).round(3)
    steps = np.diff(points, axis=0)
    lengths = np.linalg.norm(steps, axis=1)
    turns = np.diff(np.unwrap(np.arctan2(steps[:, 1], steps[:, 0])))
    error = geo.hausdorff_distance(geo.LineString(raw), geo.LineString(points))
    print(f"{len(raw)} nodes, {len(points)} samples, {s[-1]:.2f} m -> {sum(lengths):.2f} m,"
          f" max deviation {error:.2f} m, max turn {np.degrees(abs(turns).max()):.2f}°")
    assert lengths.min() > 3.9 and lengths.max() < 4.1 and error < 4
    return points


def surroundings(center):
    buildings, roads = [], []
    area = center.buffer(500)
    street_area = center.buffer(250)
    geo.prepare(area)
    geo.prepare(street_area)
    for w in ways("building", "highway"):
        t = w.tags
        b = t.get("building", "no") != "no" and w.is_closed() and len(w.nodes) >= 4
        r = t.get("highway", "").removesuffix("_link") in ROADS and t.get("name") != NAME
        if not (b or r) or len(w.nodes) < 2 or not w.nodes[0].location.valid():
            continue
        if not (121.32 < w.nodes[0].lon < 121.51 and 31.16 < w.nodes[0].lat < 31.26):
            continue
        if not all(n.location.valid() for n in w.nodes):
            continue
        xy = coords(w).round(2)
        if b:
            poly = geo.Polygon(xy)
            if area.intersects(poly) and poly.is_valid and poly.area >= 10:
                h = re.fullmatch(r"(\d+(?:\.\d+)?)\s*m?", t.get("height", "").strip())
                buildings.append(dict(id=w.id, type=t["building"], name=t.get("name", ""), h=float(h[1]) if h else 0,
                                      levels=integer(t, "building:levels"), p=xy[:-1].tolist()))
        elif r:
            line = geo.LineString(xy)
            if not street_area.intersects(line):
                continue
            for segment in geo.get_parts(street_area.intersection(line)):
                if segment.length > 1:
                    roads.append(dict(**road(w), p=geo.get_coordinates(segment).round(2).tolist()))
    print(len(buildings), "buildings", sum(b["h"] > 0 for b in buildings), "heights",
          sum(b["levels"] > 0 for b in buildings), "levels", len(roads), "roads")
    return buildings, roads


if __name__ == "__main__":
    if hashlib.sha256(PBF.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected " + SOURCE)
    data = dict(attribution="© OpenStreetMap contributors · https://www.openstreetmap.org/copyright",
                license="https://opendatacommons.org/licenses/odbl/1-0/", source=SOURCE, origin=ORIGIN)
    lines = []
    for key, raw, sections in mainlines():
        print(key, len(sections))
        path = sample(raw, sections)
        lines.append(geo.LineString(path))
        data[key], data[key + "_segments"] = path.tolist(), sections
    assert lines[0].disjoint(lines[1]) and all(line.is_simple for line in lines)
    data["buildings"], data["roads"] = surroundings(geo.MultiLineString(lines))
    (ROOT / "game/yanan.json").write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
        encoding="utf-8")
