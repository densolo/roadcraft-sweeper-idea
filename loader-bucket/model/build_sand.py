"""Builds the sand that lies in the bucket when it is full. One part per twelfth of a full load (bucket_sand_1 to _12); the script shows one of them.
Every part is the full side view cut parallel to its open side, so it always lies on the floor and the back.
Same coordinates as build_bucket.py: x left, u up, f forward (FORWARD already added here).
usage: blender -b --factory-startup --python build_sand.py -- <output folder>      -> l34_bucket_sand_mod.blend"""
import bpy, bmesh, math, sys
from pathlib import Path
from mathutils import Vector, noise

OUT = Path(sys.argv[sys.argv.index('--') + 1]); HALF, FORWARD, COLS = 1.615, .15, 30
# just inside the floor, heel and back of build_bucket.py, from the lip to the top
UNDER = [(-1.20, 1.37), (-1.175, 1.25), (-1.022, .55), (-.995, .41), (-.93, .285), (-.822, .195), (-.68, .145), (-.50, .135), (.115, .175), (.29, .235), (.44, .355)]
OVER = [(.44, .355), (.40, .54), (.18, .76), (-.10, .93), (-.42, 1.08), (-.76, 1.20), (-1.02, 1.29), (-1.20, 1.37)]       # open side, a little inside the side plates
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.unit_settings.system, S.unit_settings.scale_length = 'METRIC', 1


def fine(line, step):
    r = [Vector(line[0])]
    for a, b in zip(line, line[1:]):
        a, b = Vector(a), Vector(b); n = max(1, round((b - a).length / step)); r += [a.lerp(b, i / n) for i in range(1, n + 1)]
    return r


LEVELS = 12; LIP, TOP = Vector(UNDER[0]), Vector(UNDER[-1]); along = (TOP - LIP).normalized(); outward = Vector((-along.y, along.x))
if outward.y < 0: outward = -outward
area = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


def cut(line, c):                                        # the part of a line that lies inside the cut
    r = []; d = lambda p: Vector(p).dot(outward) - c
    for a, b in zip(line, line[1:]):
        if d(a) <= 0: r.append(Vector(a))
        if d(a) * d(b) < 0: r.append(Vector(a).lerp(Vector(b), d(a) / (d(a) - d(b))))
    if d(line[-1]) <= 0: r.append(Vector(line[-1]))
    return r


def side(share):                                         # under: floor and back; top: open surface from the back to the front
    whole = area([Vector(p) for p in UNDER + OVER[1:-1]]); low, high = -5, 5
    for _ in range(50):
        c = (low + high) / 2; u, o = cut(UNDER, c), cut(OVER, c); full = u + [p for p in o if (p - u[-1]).length > 1e-6 and (p - u[0]).length > 1e-6]
        if len(full) > 2 and area(full) > share * whole: high = c
        else: low = c
    c = 5 if share == 1 else high; u, o = cut(UNDER, c), cut(OVER, c)
    return u, [u[-1]] + [p for p in o if (p - u[-1]).length > 1e-6 and (p - u[0]).length > 1e-6] + [u[0]]


sand = bpy.data.materials.new('bucket_sand'); vols = []
for level in range(1, LEVELS + 1):
    under, top = side(level / LEVELS); top = fine(top, .09); ring = under + top[1:-1]; nu = len(under); rough = min(1, (level / LEVELS) ** .5)
    bm = bmesh.new(); grid = []
    for c in range(COLS + 1):
        x = -HALF + 2 * HALF * c / COLS; row = []
        for i, p in enumerate(ring):
            q = p.copy()
            if i >= nu:                                  # uneven surface with a low heap in the middle, flat at its ends
                k = (i - nu + 1) / (len(top) - 1); end = math.sin(math.pi * k) ** .5 * rough
                q += outward * end * (.07 * math.cos(x / HALF * 1.45) - .03 + .05 * noise.noise(Vector((x * 1.9, k * 4, 3))) + .025 * noise.noise(Vector((x * 6, k * 13, 7))))
            row.append(bm.verts.new((x, -q.y - FORWARD, q.x)))
        grid.append(row)
    n = len(ring)
    for a, b in zip(grid, grid[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    for r in (grid[0], grid[-1]): bm.faces.new(r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); vols.append(round(bm.calc_volume(), 2))
    me = bpy.data.meshes.new(f'bucket_sand_{level}'); bm.to_mesh(me); bm.free(); me.materials.append(sand); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50))
    uv = me.uv_layers.new(name='UVMap').data
    for f in me.polygons:
        for li in f.loop_indices: p = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (p.x / 3, (p.z - p.y) / 4.2)
    S.collection.objects.link(bpy.data.objects.new(f'bucket_sand_{level}', me))
print('SHELL sand volumes', vols, 'triangles', sum(len(o.data.polygons) for o in S.objects))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'l34_bucket_sand_mod.blend'), compress=False)
