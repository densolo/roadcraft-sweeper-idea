"""Builds the surface of the sand in the bucket: 48 sheets (sand_01 to sand_48) as wide as the bucket, 4 cm to 1.92 m long, with a rounded heap 1 m high.
prop_l34_sand_bucket shows the one that fits best, turns and places it every frame, and sets the height of the heap.
All have the texture in its real size, counted from the back: while sand pours out, the texture moves to the edge and is cut off there, not squeezed.
Also 4 handfuls of loose lumps (lumps_1 to lumps_4), which the script lets slide down the sand.
In the sheet's own directions: x left, up = heap, forward = from the back (0) to the front.
usage: blender -b --factory-startup --python build_sand.py -- <output folder>      -> l34_bucket_sand_mod.blend"""
import bpy, bmesh, math, random, sys
from pathlib import Path

OUT = Path(sys.argv[sys.argv.index('--') + 1]); HALF, COLS, ROWS, SHEETS, STEP = 1.615, 20, 14, 48, .04       # SHEETS and STEP also in the script
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.unit_settings.system, S.unit_settings.scale_length = 'METRIC', 1
mat = bpy.data.materials.new('bucket_sand'); triangles = 0


def heap(x, k):                                          # a smooth round mound, lower at the sides. No bumps: they threw jagged shadows
    return max(4 * k * (1 - k), 0) ** .75 * (.35 + .65 * math.cos(x / HALF * 1.25))


for n in range(1, SHEETS + 1):
    long = n * STEP; bm = bmesh.new()
    rows = [(1 - math.cos(math.pi * r / ROWS)) / 2 for r in range(ROWS + 1)]                                    # closer together at both ends, where the mound is steep
    grid = [[bm.verts.new((x, -k * long, heap(x, k))) for k in rows] for x in (-HALF + 2 * HALF * c / COLS for c in range(COLS + 1))]
    for a, b in zip(grid, grid[1:]):
        for i in range(ROWS): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(f'sand_{n:02}'); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.shade_smooth(); triangles += len(me.polygons)
    uv = me.uv_layers.new(name='UVMap').data
    for f in me.polygons:
        for li in f.loop_indices: p = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (p.x / 3, -p.y / 3)
    S.collection.objects.link(bpy.data.objects.new(me.name, me))
random.seed(34)
for n in range(1, 5):
    bm = bmesh.new()
    for i in range(26):                                  # few big ones, many small ones; flattened, partly in the sand
        size = .006 + .020 * random.random() ** 3; at = (random.gauss(0, .16), random.gauss(0, .10), size * .4)
        made = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=size)['verts']
        for v in made: v.co = [c * k * random.uniform(.8, 1.2) + a for c, k, a in zip(v.co, (1, 1.1, .7), at)]
    me = bpy.data.meshes.new(f'lumps_{n}'); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.shade_smooth()
    uv = me.uv_layers.new(name='UVMap').data
    for f in me.polygons:
        for li in f.loop_indices: p = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (p.x / 3 + p.z, -p.y / 3 + n / 5)
    S.collection.objects.link(bpy.data.objects.new(me.name, me))
me = bpy.data.meshes[f'sand_{SHEETS}']
print('SHELL sand sheets', SHEETS, 'average heap', round(sum(v.co.z for v in me.vertices) / len(me.vertices), 2), 'triangles', triangles, 'shown at once', len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'l34_bucket_sand_mod.blend'), compress=False)
