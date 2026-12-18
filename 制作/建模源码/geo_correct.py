"""Apply two local map repairs in the loaded BJTU exterior, without saving it.

All coordinates are in scene metres, east / north / up. See
sources/校园坐标核验.md and _archive/mapcheck/ for references and validation.
No dependency on GIS packages or network access inside Blender.
"""
import math
from collections import Counter
import bpy
import numpy as np

# Translate authored pivots by the difference in polygon centroids between
# layout.json and the source OSM ways. Keep the original axes and Z datum.
_FIXES = (
    ('外壳 · 交大知行大厦', 343659185, (-514.0, -134.0), (-478.9796, -137.2606)),
    ('外壳 · 嘉园A座', 276202114, (-81.6, -332.1), (-79.7775, -339.8683)),
    ('外壳 · 嘉园B座', 276202115, (-26.0, -348.9), (-24.1811, -356.7367)),
    ('外壳 · 嘉园C座', 276202116, (6.2, -307.7), (8.0302, -315.5429)),
)
_MARKER = 'BJTU_西南片区校正_01'
_GROUND = ('地表 · 秋色', '校园道路', '行人区', '广场', '城市道路',
           '路缘石 · 岗岩', '斑马线 · 车道漆 · 排水箅')
# Taper the hand-drawn south street locally, returning smoothly to the old
# road at x=-104 and +38. Keep the full road width through the bend.
_SLOPE = .23101295896328
_BASE = -373.5 + _SLOPE * 19.6
_DROP = 7.15
_BAND = ((0., 0., 1.), (1/52, 0., 104/52), (-1/67, 0., 38/67),
         (_SLOPE/20.9, -1/20.9, (31+_BASE)/20.9),
         (-_SLOPE/20.9, 1/20.9, (31-_BASE)/20.9))
_WEST = (-575., -200., -420., -73.)
_SOUTH = (-104., -425., 38., -329.)


def _eval(eq, v):
    return eq[0]*v[0] + eq[1]*v[1] + eq[2]


def _split(points, eq):
    """Clip a convex face against an XY half-plane, preserving Z and winding."""
    ds = [_eval(eq, p) for p in points]
    if min(ds) >= -1e-9:
        return points, []
    if max(ds) <= 1e-9:
        return [], points
    plus, minus = [], []
    prev, d0 = points[-1], ds[-1]
    for p, d in zip(points, ds):
        if abs(d) < 1e-9:
            d = 0
        if abs(d0) < 1e-9:
            d0 = 0
        if d*d0 < 0:
            f = d0 / (d0-d)
            q = tuple(x + (y-x)*f for x, y in zip(prev, p))
            plus.append(q)
            minus.append(q)
        if d >= 0:
            plus.append(p)
        if d <= 0:
            minus.append(p)
        prev, d0 = p, d
    return plus, minus


def _bounds(face):
    xs, ys, _ = zip(*face)
    return min(xs), min(ys), max(xs), max(ys)


def _overlap(a, b):
    return a[0] <= b[2] and a[2] >= b[0] and a[1] <= b[3] and a[3] >= b[1]


def _road_cutters(ob):
    """Two coplanar meshes at old tower site. The city street has priority."""
    mesh = ob.data
    verts = [tuple(v.co) for v in mesh.vertices]
    for tri in mesh.loop_triangles:
        q = [verts[i] for i in tri.vertices]
        bbox = _bounds(q)
        if not _overlap(bbox, _WEST):
            continue
        if tri.normal.z < 0:
            q.reverse()
        edges = [(a[1]-b[1], b[0]-a[0], a[0]*b[1]-a[1]*b[0])
                 for a, b in zip(q, q[1:]+q[:1])]
        yield bbox, edges


def _subtract(face, edges):
    remaining, sides = face, []
    for eq in edges:
        remaining, outside = _split(remaining, eq)
        if not remaining:
            return [face]
        if outside:
            sides.append(outside)
    return sides


def _south_faces(face):
    # Insert a vertex wherever the offset gradient changes. Simply moving
    # existing endpoints leaves long straight kerbs crossing the new street.
    core = face
    for eq in _BAND[1:]:
        core, outside = _split(core, eq)
        if outside:
            yield outside
        if not core:
            return
    pieces = [(core, _BAND[0])]
    for limit in _BAND[1:]:
        finer = []
        for q, active in pieces:
            left, right = _split(q, tuple(a-b for a,b in zip(active, limit)))
            if left:
                finer.append((left, limit))
            if right:
                finer.append((right, active))
        pieces = finer
    for q, active in pieces:
        yield [(x, y-_DROP*_eval(active, (x, y)), z) for x,y,z in q]


def _ground_arrays(ob, cutters):
    old = ob.data
    src = [tuple(v.co) for v in old.vertices]
    pts, ids, faces, mats = [], {}, [], []
    # Preserve independent pieces sharing corner coordinates on the original
    # kerb boxes, otherwise their existing bevel modifier would join them.
    duplicates = {p for p,n in Counter(src).items() if n>1}
    def insert(v, index):
        key = index if index is not None else tuple(round(x, 6) for x in v)
        if key not in ids:
            ids[key] = len(pts)
            pts.append(v)
        return ids[key]

    for f in old.polygons:
        raw = [src[i] for i in f.vertices]
        bounds = _bounds(raw)
        out = [raw]
        if _overlap(bounds, _SOUTH):
            if all(any(_eval(eq,p)>0 for p in raw) for eq in _BAND[1:]):
                out = list(_south_faces(raw))
        elif ob.name == '广场' and _overlap(bounds, _WEST):
            for clip_box, edges in cutters:
                if _overlap(bounds, clip_box):
                    out = [part for q in out for part in _subtract(q, edges)]
        duplicate_idx = {v:i for i,v in zip(f.vertices,raw) if v in duplicates}
        for q in out:
            poly = tuple(dict.fromkeys(insert(v, duplicate_idx.get(v)) for v in q))
            if len(poly) >= 3:
                faces.append(poly)
                mats.append(f.material_index)
    return pts, faces, mats


def _shape_centre(centre, tower):
    """Replace the rectangular proxy's intrusive west edge with a bevel.

    In the reference the west wall runs along the diagonal tower. The
    transverse shape is kept affine at every station, leaving the opposite
    edge fixed. Apply the same map to the independently authored rooftop.
    """
    ax, ay, _ = centre.location
    tx, ty, _ = tower.location
    a = centre.matrix_world.to_euler().z + math.pi
    b = tower.matrix_world.to_euler().z
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    for ob in [centre, *centre.children]:
        if ob.type != 'MESH':
            continue
        mesh = ob.data
        if mesh.users > 1:
            mesh = ob.data = mesh.copy()
        m = np.asarray(ob.matrix_world)
        coords = np.empty(3*len(mesh.vertices), dtype='f')
        mesh.vertices.foreach_get('co',coords)
        w = coords.reshape(-1,3) @ m[:3,:3].T + m[:3,3]
        x, y = w[:,0], w[:,1]
        u, v = ca*(x-ax)+sa*(y-ay), -sa*(x-ax)+ca*(y-ay)
        sx, sy = ax-47.78*ca-sa*v, ay-47.78*sa+ca*v
        dist = -sb*(sx-tx)+cb*(sy-ty)
        weight = np.clip((47.78-u)/95.56, 0., 1.)
        off = weight*np.maximum(0., (13.05-dist)/math.sin(a-b))
        x += ca*off
        y += sa*off
        local = (w-m[:3,3]) @ np.linalg.inv(m[:3,:3]).T
        mesh.vertices.foreach_set('co',local.astype('f').ravel())
        mesh.update()
    centre['西翼轮廓'] = '参考 OSM way 1205709513 的斜边收分，同步屋面，预留两楼间隙'


def _replant(objects, tower):
    tx, ty, _ = tower.location
    a = tower.matrix_world.to_euler().z
    ca, sa = math.cos(a), math.sin(a)
    # Keep the seven trees on the narrow grass strip. Shorter crowns at entry.
    moved = ('槐远.524','槐远.535','松远.240','槐远.598','松远.239','槭远.284','银杏远.347')
    for pos, name in enumerate(moved):
        ob = objects.get(name)
        if ob is None or ob.parent:
            continue
        x, y = -48 + 12*pos, -14.35
        ob['移植前位置_m'] = list(ob.location)
        ob.location.x = tx + ca*x - sa*y
        ob.location.y = ty + sa*x + ca*y
    # Compact specimens next to the two facades. Preserve shared tree meshes
    # and trunk contact at grade. Scale only the individual instances.
    for name, ratio in (('榆远.156', .61), ('槭远.167', .8), ('榆远.006', .64),
                        ('槐远.007', .7), ('槐远.008', .64), ('银杏远.062', .69)):
        ob = objects.get(name)
        if ob is not None and not ob.parent:
            ob.scale.x *= ratio
            ob.scale.y *= ratio
            ob.scale.z *= math.sqrt(ratio)


def _street_props(objects):
    moved = 0
    for ob in objects:
        if ob.parent or ob.animation_data or ob.hide_render:
            continue
        x,y,_ = ob.location
        if not (-104 < x < 38 and -425 < y < -329):
            continue
        if not any(c.name.startswith(('街景','林 |','学子','F | 林下')) for c in ob.users_collection):
            continue
        offset = min(_eval(eq,(x,y)) for eq in _BAND)
        if offset > 0:
            ob.location.y -= _DROP*offset
            moved += 1
    return moved


def build():
    """Correct the current loaded scene in place. Safe to call repeatedly."""
    objects = bpy.context.scene.objects
    tower = objects[_FIXES[0][0]]
    if tower.get(_MARKER):
        print('[geo_correct] already applied')
        return
    centre = objects['外壳 · 学生活动中心']
    for name, _, old, _ in _FIXES:
        ob = objects[name]
        if ob.parent or math.dist(ob.location[:2], old) > .02:
            raise ValueError('Unexpected source pivot for ' + name)
    for name in _GROUND:
        ob = objects[name]
        if not ob.matrix_world.is_identity or len(ob.data.uv_layers) or ob.data.shape_keys:
            raise ValueError('Ground mesh space, shape keys or UV changed for '+name)
    cutters = list(_road_cutters(objects['城市道路']))
    replacement = [(objects[n], _ground_arrays(objects[n], cutters)) for n in _GROUND]
    for ob, (pts, faces, mats) in replacement:
        data = ob.data
        if data.users > 1:
            data = ob.data = data.copy()
        data.clear_geometry()
        data.from_pydata(pts, [], faces)
        if len(data.materials) > 1:
            data.polygons.foreach_set('material_index',np.asarray(mats,dtype=np.int32))
        data.update()
    for name, way, old, new in _FIXES:
        ob = objects[name]
        ob['校正前位置_m'] = list(ob.location)
        ob['位置参考'] = 'OpenStreetMap way ' + str(way) + ' · 本地米制平面'
        ob.location.xy = new
    _shape_centre(centre, tower)
    _replant(objects, tower)
    moved = _street_props(objects)
    tower[_MARKER] = True
    bpy.context.view_layer.update()
    print('[geo_correct] 4 pivots, activity centre & roof, 7 ground layers, west trees and',
          moved, 'street instances')
