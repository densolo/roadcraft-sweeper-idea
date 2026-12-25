"""Builds a complete loader bucket for the L-34 (it takes the place of the game's blade), and preview pictures.
Coordinates are the blade bone's own: x left, u up along the blade, f the way the blade faces. The bone's origin is the joint at the arms.
usage: blender -b --factory-startup --python build_bucket.py -- <output folder>      -> l34_bucket_mod.blend"""
import bpy, bmesh, math, sys
from pathlib import Path
from mathutils import Vector

HERE, OUT = Path(__file__).parent, Path(sys.argv[sys.argv.index('--') + 1])
EDGE = (-1.22, 1.42)                     # the cutting edge; prop_l34_sand_bucket uses this with FORWARD added
HALF, WALL, SHEET = 1.62, .03, .03       # inner half width, thickness of the side plates and of the floor and back
# inside of floor and back, seen from the side: floor, round heel, back, forward-leaning top
INSIDE = [(-1.19, 1.28), (-1.035, .55), (-1.01, .40), (-.94, .27), (-.83, .18), (-.68, .13), (-.50, .12), (.12, .16), (.30, .22), (.60, .46)]
FRONT = [(.56, .56), (.38, .76), (.10, .96), (-.22, 1.12), (-.56, 1.24), (-.90, 1.32), (-1.17, 1.36)]      # curved open edge of the side plates
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.unit_settings.system, S.unit_settings.scale_length = 'METRIC', 1
FORWARD = .15                            # everything but the joints sits this much further out, or the arm ends stick through the back wall
at = lambda x, p: Vector((x, -p[1] - (FORWARD if p[1] > .05 else 0), p[0]))
V = lambda p: Vector(p)
mats = {n: bpy.data.materials.new(n) for n in ('shell_paint', 'shell_steel', 'shell_worn')}
mats['shell_paint'].diffuse_color, mats['shell_steel'].diffuse_color, mats['shell_worn'].diffuse_color = (.62, .45, .05, 1), (.13, .12, .11, 1), (.40, .30, .08, 1)
bm = bmesh.new()


def prism(poly, x0, x1, m, bevel=.006):
    """A side-view outline (u, f) stretched from x0 to x1."""
    b = bmesh.new(); a = [b.verts.new(at(x0, p)) for p in poly]; c = [b.verts.new(at(x1, p)) for p in poly]; n = len(poly)
    b.faces.new(a); b.faces.new(c)
    for i in range(n): b.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
    done(b, m, bevel)


def done(b, m, bevel):
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:])      # before rounding, or faces get lost
    if bevel: bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); bmesh.ops.triangulate(b, faces=b.faces[:])
    for f in b.faces: f.material_index = m
    me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)


def strip(p, q, w, side):
    """A flat bar along p-q, w thick, on the side given by +1 / -1."""
    d = (V(q) - V(p)).normalized(); n = Vector((-d.y, d.x)) * w * side
    return [p, q, tuple(V(q) + n), tuple(V(p) + n)]


def disc(p, r, x0, x1, m):
    prism([(p[0] + r * math.cos(a), p[1] + r * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], x0, x1, m, .004)


def offset(line, w):
    """The line moved sideways by w (to the outside of the bucket)."""
    r = []
    for i, p in enumerate(line):
        d = (V(line[min(i + 1, len(line) - 1)]) - V(line[max(i - 1, 0)])).normalized(); r.append(tuple(V(p) + Vector((-d.y, d.x)) * -w))
    return r


def band(line, w, x0, x1, m):
    """A bent plate: the line, w thick, from x0 to x1. One piece per section keeps every outline convex."""
    o = offset(line, w); b = bmesh.new()
    g = [[b.verts.new(at(x, p)) for p in l] for x in (x0, x1) for l in (line, o)]; n = len(line)
    for i in range(n - 1):
        for q in ((g[0][i], g[0][i + 1], g[2][i + 1], g[2][i]), (g[1][i], g[1][i + 1], g[3][i + 1], g[3][i]), (g[0][i], g[0][i + 1], g[1][i + 1], g[1][i]), (g[2][i], g[2][i + 1], g[3][i + 1], g[3][i])): b.faces.new(q)
    for i in (0, n - 1): b.faces.new((g[0][i], g[2][i], g[3][i], g[1][i]))
    done(b, m, 0)


W = HALF + WALL
band(INSIDE, SHEET, -HALF - .004, HALF + .004, 0)                                                         # floor, heel and back in one sheet
for s in (1, -1):
    X = lambda a, b: sorted((s * a, s * b))
    prism(offset(INSIDE, SHEET + .012) + FRONT, *X(HALF, W), 0, .005)                                     # side plate
    band(FRONT, -.15, *X(W - .004, W + .018), 0)                                                          # second plate along its open edge
    prism([(-1.20, 1.37), (-.96, 1.345), (-.93, 1.20), (-1.15, 1.08)], *X(W + .01, W + .036), 0)          # corner plate with bolts
    for q, r in (((-1.03, 1.29), .028), ((-1.12, 1.20), .028), ((-.10, 1.00), .03)): disc(q, r, *X(W, W + .05), 1)
fd = (V(EDGE) - V(INSIDE[1])).normalized(); up = Vector((fd.y, -fd.x))                                    # along the floor, and up from it
if up.x < 0: up = -up
P = lambda a, h: tuple(V(EDGE) + fd * a + up * h)
for x0, x1 in ((-W - .05, -.004), (.004, W + .05)): prism([P(0, 0), P(-.09, .045), P(-.34, .045), P(-.34, -.012), P(-.02, -.012)], x0, x1, 2, .004)      # cutting edge in two halves
for i in range(8):                                                                                        # its bolts
    x = -W + .22 + i * (2 * W - .44) / 7; prism([P(-.24, .04), P(-.18, .04), P(-.18, .072), P(-.24, .072)], x - .03, x + .03, 1, .008)
# spill guard: a raised middle part on the top edge, narrower at the top
top, lean = V(INSIDE[-1]), (V(INSIDE[-1]) - V(INSIDE[-2])).normalized()
def slab(a, b, wa, wb, thick, m=0):
    n = Vector((lean.y, -lean.x)) * thick; b_ = bmesh.new()
    r = [b_.verts.new(at(x, tuple(V(q) + k * n))) for q, w in ((a, wa), (b, wb)) for k in (0, 1) for x in (-w, w)]
    for f in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)): b_.faces.new([r[k] for k in f])
    done(b_, m, .004)
slab(top - lean * .06, top + lean * .24, 1.05, .72, .03); slab(top + lean * .23, top + lean * .23 + Vector((.02, .13)), .72, .70, .03)
prism([(.585, .43), (.625, .46), (.60, .52), (.56, .49)], -W, W, 0, .004)                                 # stiff top edge
for x in (-1.25, -.80, .80, 1.25): prism([(.20, .15), (.56, .395), (.52, .33), (.24, .10)], x - .012, x + .012, 0, .003)      # gussets behind the leaning top
band([(-.42, .092), (-.34, .092), (-.30, .096)], .02, -W, W, 0)                                           # weld seam across the back
for x in (-.62, -.42, .42, .62):                                                                          # lugs for the lift arms
    prism([(.16, .15), (-.60, .10), (-.72, .10), (-.66, -.02), (-.20, -.10), (.04, -.10), (.12, -.02)], x - .02, x + .02, 0, .004)
for s in (1, -1): disc((-.04, -.02), .055, *sorted((s * .38, s * .66)), 1)
for x in (-.10, .10): prism([(.30, .185), (.12, .135), (-.30, .10), (-.10, -.06), (.24, -.12), (.36, -.04)], x - .02, x + .02, 0, .004)    # lug for the tilt cylinder
disc((.24, -.03), .05, -.14, .14, 1)
bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:])
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-8], context='FACES')
me = bpy.data.meshes.new('l34_bucket_shell'); bm.to_mesh(me); bm.free()
for m in mats.values(): me.materials.append(m)
me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(32))
uv = me.uv_layers.new(name='UVMap').data
for f in me.polygons:                    # flat projection; the game's worn paint is cleaner near the top of its picture
    ax = max(range(3), key=lambda i: abs(f.normal[i]))
    for li in f.loop_indices:
        p = me.vertices[me.loops[li].vertex_index].co; a, b = (p.y, p.z) if ax == 0 else (p.x, p.z) if ax == 1 else (p.x, p.y)
        uv[li].uv = (a * .30, .74 + .13 * b)
o = bpy.data.objects.new('l34_bucket_shell', me); S.collection.objects.link(o)
xs = [[v.co[i] for v in me.vertices] for i in range(3)]
print('SHELL triangles', len(me.polygons), 'size', [(round(min(a), 2), round(max(a), 2)) for a in xs])
# the game's importer keeps only one material per object, so every material becomes an object of its own
bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
parts = [q for q in S.objects if q.type == 'MESH']
for q in parts:
    used = q.data.materials[q.data.polygons[0].material_index]; n = len(q.data.polygons); q.data.materials.clear(); q.data.materials.append(used); q.data.polygons.foreach_set('material_index', [0] * n)
    q.name = q.data.name = 'l34_' + used.name; print('SHELL part', q.name, n)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'l34_bucket_mod.blend'), compress=False)

# ---- pictures: with a simple stand-in for the game's blade, tilted as in carrying (55 degrees)
S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.light, S.display.shading.color_type, S.display.shading.show_cavity = 'STUDIO', 'MATERIAL', True
S.display.shading.show_shadows = S.display.shading.show_backface_culling = True; S.render.resolution_x, S.render.resolution_y = 900, 640; S.render.image_settings.file_format = 'JPEG'
S.world = bpy.data.worlds.new('w'); S.world.color = (.75, .8, .85); S.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam
for name, tilt, pos in (('bucket_carry', 50, (3.6, -5.2, 2.6)), ('bucket_side', 0, (7, -.8, .0)), ('bucket_dig', 0, (4.0, -5.4, 2.2)), ('bucket_back', 0, (3.6, 4.6, 1.8))):
    for q in parts: q.rotation_euler = (math.radians(-tilt), 0, 0)
    bpy.context.view_layer.update(); c = o.matrix_world @ Vector((0, -.6, -.3)); cam.location = pos
    cam.rotation_euler = (c - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = str(HERE / 'media' / (name + '.jpg')); bpy.ops.render.render(write_still=True)
