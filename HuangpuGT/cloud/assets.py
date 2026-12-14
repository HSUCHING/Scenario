"""Fast offline checks of the shared model and replay contracts. Python 3.9+."""
import csv
import json
import math
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_model(name):
    path = ROOT / "game" / name
    with path.open("rb") as handle:
        magic, version, length, size, kind = struct.unpack("<4sIII4s", handle.read(20))
        require((magic, version, kind) == (b"glTF", 2, b"JSON"), name)
        require(length == path.stat().st_size and size < length - 20, name + " length")
        data = json.loads(handle.read(size))
        packed, kind = struct.unpack("<I4s", handle.read(8))
        require(kind == b"BIN\0" and handle.tell() + packed == length, name + " binary")
        require(len(data["buffers"]) == 1 and 0 <= packed - data["buffers"][0]["byteLength"] <= 3, name)
        for key in ("images", "buffers"):
            require(all("uri" not in entry for entry in data.get(key, [])), name + " external URI")
        for view in data["bufferViews"]:
            require(view.get("byteOffset", 0) + view["byteLength"] <= packed, name + " buffer bounds")
    triangles = sum(data["accessors"][piece["indices"]]["count"] // 3
                    for mesh in data["meshes"] for piece in mesh["primitives"])
    if name == "Driver.glb":
        images = {i["name"] for i in data["images"]}
        require(all(any(term in name for name in images) for term in ("skin", "chestnut", "iris")), "portrait textures")
        head = next(m for m in data["meshes"] if m["name"] == "DriverHead")
        require(head["extras"]["targetNames"] == ["Blink"], "eye animation")
        require(all("TEXCOORD_0" in p["attributes"] for m in data["meshes"] for p in m["primitives"]), "driver UV")
        arms = next(m for m in data["meshes"] if m["name"] == "DriverArms")
        require(arms["extras"]["targetNames"] == ["SteerLeft", "SteerRight"], "hand morphs")
        require(all(len(p["targets"]) == 2 for p in arms["primitives"]), "arm primitives")
    print(name, len(data["meshes"]), "meshes,", triangles, "triangles before instancing")
    return [node.get("name", "") for node in data["nodes"]]


def read_replay(name, columns):
    with (ROOT / "film" / "frames" / name).open(newline="") as handle:
        rows = [list(map(float, row)) for row in csv.reader(handle)]
    require(len(rows) == 1800, name + " frame count")
    for frame, row in enumerate(rows):
        require(len(row) == columns and row[0] == frame and all(map(math.isfinite, row)),
                f"{name} frame {frame}")
    return rows


def check_expansion():
    for model in ("HSBC.glb", "Customs.glb"):
        require(len(read_model(model)) > 0, model)
    nodes = read_model("Driver.glb")
    for part in ["DriverHead", "DriverBody", "DriverArms"]:
        require(nodes.count(part) == 1, part)
    require(not list((ROOT/"game").glob("*.ogg")), "unexpected music in active game")
    require((ROOT/"game/DriveSound.gd").is_file(), "missing road audio generator")
    road = json.loads((ROOT / "game/yanan.json").read_text(encoding="utf-8"))
    for direction, expected in (("west", 13580.59), ("east", 13613.78)):
        line = road[direction]
        steps = [math.dist(a, b) for a, b in zip(line, line[1:])]
        require(all(3.9 < d < 4.1 for d in steps), direction + " discontinuity")
        require(abs(sum(steps) - expected) < 0.1, direction + " scale")
        sections = road[direction + "_segments"]
        pos = 0
        for section in sections:
            require(pos == section["start"] < section["end"], direction + " segments")
            pos = section["end"]
        require(pos == len(line)-1, direction + " end")
    plants = json.loads((ROOT / "game/avenues.json").read_text())
    require(len(plants) > 0 and all(len(t) == 4 and all(map(math.isfinite, t)) for t in plants), "plant data")
    print("PASS driver morphs, driving audio, two Yan'an carriageways and", len(plants), "roadside trees")


def main():
    check_expansion()
    car = read_model("car.glb")
    for node in ("Vantage", "WheelFL", "WheelFR", "WheelRL", "WheelRR", "Steering"):
        require(car.count(node) == 1, "missing or duplicate " + node)
    west = read_model("Wukang.glb")
    for detail in ("West wing", "Rounded bow", "Huaihai arcade", "Shopfront", "Wukang cross street", "Huaihai Road"):
        require(any(name.startswith(detail) for name in west), "missing Wukang " + detail)
    east = read_model("Pudong.glb")
    for landmark in ("Oriental Pearl", "Shanghai Tower", "Jin Mao", "SWFC", "River", "Background"):
        require(any(name.startswith(landmark) for name in east), "missing skyline element " + landmark)
    city = read_model("Bund.glb")
    for part in ("leaf", "bark"):
        require(sum(part in name for name in city) == 209, "tree count " + part)
    require((ROOT / "game" / "day.hdr").stat().st_size > 1024, "sky")
    motion = read_replay("motion.csv", 5)
    views = read_replay("views.csv", 15)
    cuts = [i for i, row in enumerate(motion) if i == 0 or row[4] != motion[i - 1][4]]
    require(cuts == [0, 192, 324, 456, 618, 801, 954, 1158, 1362, 1560], "shot boundaries")
    for i, view in enumerate(views):
        require(abs(math.hypot(*view[4:7]) - 1) < .0001 and 0 < view[7] < 180, f"camera {i}")
    print("PASS vehicle nodes, 209 trees, sky, 1800 replay samples and 10 cuts")


if __name__ == "__main__":
    main()
