"""Two local campus corrections in the loaded hero scene. No save or render.

Both shells contain their roof, plant and fenestration in the same mesh.
The northeast building has no mapped outline, so its placement is estimated.
Run from the project root, alongside geo_correct.py.
"""
import math

import bmesh
import bpy
from mathutils import Vector

from geo_correct import _bounds, _overlap, _subtract

_DORM = '外壳 · 19号学生公寓'
_HALL = '外壳 · 学苑公寓9号楼、学苑食堂'
_DONE = 'BJTU_公寓道路校正_01'
# Only the two original plaza islands supporting these residences.
_ISLANDS = ((-366.91, -326.34, -259.70, -239.96),
            (358.25, 278.99, 401.75, 313.01))
# The long southwest wall in the local metric projection of OSM way 276201138.
_DIAGONAL = ((-338.769, -291.341), (-293.821, -314.834))


def _corner(mesh, matrix):
    """Set the two ends of the bevel from the source building contour.

    In the original GLB the two outer walls are x=-33.9 and y=34.
    Split the mesh at the two tangent stations and at the bisector before
    folding the two wall runs onto the measured line. On each side the
    mapping is affine and has positive determinant 1/2. Through the fold
    both sides agree. This avoids gaps between long wall and roof faces.
    """
    inv = matrix.inverted()
    a, b = (inv @ Vector((x, y, 0.0)) for x, y in _DIAGONAL)
    m = (b.y-a.y)/(b.x-a.x)
    u = a.x + (34.-a.y)/m
    v = a.y + (-33.9-a.x)*m
    if not (1.18 < m < 1.19 and -2.81 < u < -2.77 and -2.76 < v < -2.70):
        raise ValueError('Unexpected 19 building frame')
    if not (mesh.materials[11].name.endswith('光伏板') and '6c5232' in mesh.materials[3].name):
        raise ValueError('Unexpected material order in ' + _DORM)
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        for normal in ((1., 0., 0.), (0., 1., 0.), (m, 1., 0.)):
            # Select the faces touching the corner. Avoid extra edges in
            # the two unaffected wings and in independent rooftop panels.
            faces = [f for f in bm.faces if f.material_index not in (3, 11)
                     and any(w.co.x < u for w in f.verts)
                     and any(w.co.y > v for w in f.verts)]
            edges = set(e for f in faces for e in f.edges)
            verts = set(w for f in faces for w in f.verts)
            bmesh.ops.bisect_plane(
                bm, geom=list(verts)+list(edges)+faces, dist=1e-5,
                plane_co=(u,v,0.), plane_no=Vector(normal).normalized(),
                clear_inner=False, clear_outer=False)
        for w in bm.verts:
            if not w.link_faces:
                continue
            material = w.link_faces[0].material_index
            if material == 11:
                # The existing four PV arrays still fit on the new flat roof.
                continue
            if material == 3:
                # Keep the courtyard furniture rigid on the shortened deck.
                w.co.x += 3.2
                w.co.y -= 6.75
                continue
            amt = .5 * min(u-w.co.x, (w.co.y-v)/m)
            if amt > 0:
                w.co.x += amt
                w.co.y -= m*amt
        bm.normal_update()
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.) > .1:
                e.smooth = False
        bm.to_mesh(mesh)
        mesh.update()
    finally:
        bm.free()
    if mesh.validate(verbose=False):
        raise ValueError('Unexpected mesh repair needed after bevel')


def _cutters(road):
    """Collect the real street triangles at the two sites only."""
    verts = [tuple(v.co) for v in road.vertices]
    for tri in road.loop_triangles:
        q = [verts[i] for i in tri.vertices]
        bbox = _bounds(q)
        if not any(_overlap(bbox, island) for island in _ISLANDS):
            continue
        if tri.normal.z < 0:
            q.reverse()
        edges = [(a[1]-b[1], b[0]-a[0], a[0]*b[1]-a[1]*b[0])
                 for a,b in zip(q,q[1:]+q[:1])]
        yield bbox,edges


def _island(face):
    x0,y0,x1,y1 = _bounds(face)
    return any(a <= x0 and b <= y0 and c >= x1 and d >= y1
               for a,b,c,d in _ISLANDS)


def _plaza(mesh, road):
    """Remove duplicate grade-level surfaces exposed by the two corrections."""
    cuts = list(_cutters(road))
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        original = list(bm.faces)
        shared, replace = {}, []
        for f in original:
            q = [tuple(w.co) for w in f.verts]
            if not _island(q):
                continue
            box = _bounds(q)
            pieces = [q]
            for bounds, edges in cuts:
                if _overlap(box, bounds):
                    pieces = [r for part in pieces for r in _subtract(part, edges)]
            if pieces == [q]:
                continue
            replace.append((f,pieces,f.material_index))
            for w in f.verts:
                shared[tuple(round(x, 5) for x in w.co)] = w
        if not replace:
            raise ValueError('No original plaza intersections found')
        for f, pieces, mi in replace:
            bm.faces.remove(f)
            for q in pieces:
                corners = []
                for pos in q:
                    key = tuple(round(x,5) for x in pos)
                    if key not in shared:
                        shared[key] = bm.verts.new(pos)
                    w = shared[key]
                    if w not in corners:
                        corners.append(w)
                if len(corners)>2:
                    new = bm.faces.new(corners)
                    new.material_index = mi
        for e in list(bm.edges):
            if not e.link_faces and any(w in shared.values() for w in e.verts):
                bm.edges.remove(e)
        for w in shared.values():
            if w.is_valid and not w.link_edges:
                bm.verts.remove(w)
        bm.normal_update()
        bm.to_mesh(mesh)
        mesh.update()
    finally:
        bm.free()
    if mesh.validate(verbose=False):
        raise ValueError('Unexpected mesh repair needed in plaza')


def build():
    """Apply once in memory. No trees or road objects need to be moved."""
    objs = bpy.context.scene.objects
    dorm, hall = objs[_DORM], objs[_HALL]
    plaza, road = objs['广场'], objs['城市道路']
    if dorm.get(_DONE):
        if not hall.get(_DONE) or not plaza.get(_DONE):
            raise ValueError('Incomplete earlier residence correction')
        print('[residence] already applied')
        return
    for ob, ident, loc, faces in (
        (dorm, 'dorm_19', (-305.5014,-281.8679,0.), 38446),
        (hall, 'xueyuan_9', (380.,296.,0.), 6252)):
        if (ob.parent or ob.children or ob.get('arch_id') != ident or
                math.dist(ob.location,loc)>.002 or len(ob.data.polygons)!=faces
                or ob.data.shape_keys or ob.animation_data):
            raise ValueError('Unexpected original shell in '+ob.name)
    if (not plaza.matrix_world.is_identity or not road.matrix_world.is_identity
            or plaza.data.uv_layers or plaza.data.shape_keys):
        raise ValueError('Plaza or street data changed')
    # Work on private copies until both geometry operations pass validation.
    dm, pm = dorm.data.copy(), plaza.data.copy()
    try:
        _corner(dm, dorm.matrix_world)
        _plaza(pm, road.data)
    except Exception:
        bpy.data.meshes.remove(dm)
        bpy.data.meshes.remove(pm)
        raise
    dorm.data = dm
    plaza.data = pm
    hall['校正前位置_m'] = list(hall.location)
    hall.location.xy = (393.,299.)
    hall['位置参考'] = '按交大东路东侧退界和学苑餐厅点位推定，OSM node 1678269115'
    dorm['西南翼参考'] = 'OSM way 276201138 西南外墙折线，同步外墙、屋面及庭院'
    for ob in dorm,hall,plaza:
        ob[_DONE] = True
    bpy.context.view_layer.update()
    print('[residence] southwest corner fitted, northeast shell translated, two plaza edges trimmed')
