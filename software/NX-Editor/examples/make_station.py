"""Medium through station for the NX editor: double track both ways, 5 platform tracks, a branch, a siding.
Loosely after Alkmaar; not the real track plan."""
import json, sys

W, H = 44, 10
tiles = {}
addr = [0]

def put(x, y, type_, rot=0, **kw):
    assert (x, y) not in tiles, (x, y)
    t = {"x": x, "y": y, "type": type_, "rot": rot}
    if type_ in ("turnoutL", "turnoutR"):
        addr[0] += 1
        t["addr1"] = addr[0]
    t.update(kw)
    tiles[(x, y)] = t

def run(y, x0, x1):                       # straight track from x0 to x1 where nothing is placed yet
    for x in range(x0, x1 + 1):
        if (x, y) not in tiles:
            put(x, y, "straight")

# ── switches, west to east (addresses follow this order) ──
put(4, 4, "turnoutR", 0); put(5, 5, "turnoutR", 4)      # crossover 4 -> 5
put(7, 5, "turnoutL", 0); put(8, 4, "turnoutL", 4)      # crossover 5 -> 4
put(10, 4, "turnoutL", 0); put(11, 3, "curve", 4)       # track 1
put(10, 5, "turnoutR", 0); put(11, 6, "curve", 1)       # track 4
put(13, 6, "turnoutR", 0); put(14, 7, "curve", 1)       # track 5
put(14, 3, "turnoutL", 0); put(15, 2, "curve", 4)       # siding
put(27, 6, "turnoutR", 0); put(28, 7, "turnoutR", 4)    # crossover track 4 -> branch
put(30, 3, "curve", 5); put(31, 4, "turnoutR", 4)       # track 1 back into main line A
put(30, 6, "curve", 0); put(31, 5, "turnoutL", 4)       # track 4 back into main line B
put(34, 4, "turnoutR", 0); put(35, 5, "turnoutR", 4)    # crossover 4 -> 5
put(37, 5, "turnoutL", 0); put(38, 4, "turnoutL", 4)    # crossover 5 -> 4

# ── buttons and buffer stops ──
for y, b in ((4, 1), (5, 2)):                           # west: line from Heiloo (A, B)
    put(0, y, "end", 4); put(1, y, "button", button=b)
for y, b in ((3, 3), (4, 4), (5, 5), (6, 6), (7, 7)):    # platform tracks 1-5
    put(21, y, "button", button=b)
for y, b in ((4, 8), (5, 9), (7, 10)):                  # east: Den Helder (A, B) and the branch
    put(42, y, "button", button=b); put(43, y, "end", 0)
put(23, 2, "button", button=11); put(24, 2, "end", 0)    # siding

# ── plain track ──
run(4, 2, 41); run(5, 2, 41)
run(3, 12, 29); run(6, 12, 29); run(7, 15, 41); run(2, 16, 22)

# ── check: every connection point meets a matching one ──
DX = [0, 1, 1, 1, 0, -1, -1, -1]; DY = [-1, -1, 0, 1, 1, 1, 0, -1]
PATHS = {"straight": [(6, 2)], "curve": [(6, 1)], "button": [(6, 2)], "turnoutL": [(6, 2), (6, 1)],
         "turnoutR": [(6, 2), (6, 3)], "end": []}
def ends(t):
    e = {(d + t["rot"]) % 8 for p in PATHS[t["type"]] for d in p}
    if t["type"] == "end": e.add((6 + t["rot"]) % 8)
    return e
bad = []
for (x, y), t in tiles.items():
    assert 0 <= x < W and 0 <= y < H
    for d in ends(t):
        n = tiles.get((x + DX[d], y + DY[d]))
        if not n or (d + 4) % 8 not in ends(n):
            bad.append((x, y, t["type"], d))
assert not bad, bad

plan = {"format": "nx-editor", "version": 1, "grid": {"w": W, "h": H},
        "tiles": sorted(tiles.values(), key=lambda t: (t["y"], t["x"])), "routes": [], "suppressed": []}
out = sys.argv[1] if len(sys.argv) > 1 else __file__.replace("make_station.py", "station-middelgroot.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(plan, f, indent=1, ensure_ascii=False)
    f.write("\n")
print(len(tiles), "tiles,", addr[0], "turnouts")
