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


def main():
    car = read_model("car.glb")
    for node in ("Vantage", "WheelFL", "WheelFR", "WheelRL", "WheelRR", "Steering"):
        require(car.count(node) == 1, "missing or duplicate " + node)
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
