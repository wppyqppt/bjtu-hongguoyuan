"""Xiangyang courtyard. Apply after residence.build() in the existing exterior.
All coordinates refer to the existing metric project XY basis. No render or file I/O.

The school lists the Marxism college office in Xiangyang Building 2.
https://mkszyxy.bjtu.edu.cn/xygk/gljg/index.htm
OSM node 14074228232 lies inside building 950001442 inside site 917379043.
The axis and outline of the northern and western rows are visible on
https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/18/99287/215785
Only the OSM data archived locally was used to determine the coordinates.
"""
import math

import bpy
import bmesh
import numpy as np

from geo_correct import _bounds, _overlap, _subtract

_OFFICE = '外壳 · 马克思主义学院与向阳办公区'
_WEST = '外壳 · 西北区 · 宿舍与老建筑'
_CONTEXT = '街坊 · 5'
_ORIGIN = (-57.25876, 207.87532)
_MARK = 'BJTU_向阳办公区校正_01'
# A single dark-tile paving island at the previous location. The actual
# road remains untouched and its triangles clip the coplanar paving.
_COURT = (-50.15, 195.94, -9.72, 224.06)


def _region(mesh, expected):
    # The two source meshes are in world space. Each has one detached
    # component at the Xiangyang site and no geometry crossing this window.
    xyz = np.empty((len(mesh.vertices), 3), dtype='f')
    mesh.vertices.foreach_get('co', xyz.ravel())
    active = ((xyz[:,0] > -103) & (xyz[:,0] < -30)
              & (xyz[:,1] > 194) & (xyz[:,1] < 232))
    edges = np.empty((len(mesh.edges), 2), dtype='i')
    mesh.edges.foreach_get('vertices', edges.ravel())
    if active.sum() != expected or not np.all(active[edges[:,0]] == active[edges[:,1]]):
        raise ValueError('Unexpected Xiangyang block or connected geometry')
    return xyz, active


def _retire_proxy(mesh):
    # Remove only the generic duplicate extruded over the detailed office.
    _, inside = _region(mesh, 784)
    count = len(mesh.polygons)
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        verts = [v for v in bm.verts if inside[v.index]]
        bmesh.ops.delete(bm, geom=verts, context='VERTS')
        if len(bm.faces) != count-231:
            raise ValueError('Unexpected proxy geometry')
        bm.to_mesh(mesh)
        mesh.update()
    finally:
        bm.free()


def _western_row(mesh):
    # Reuse the intersecting background wing on the real north-south row
    # to the west, OSM 950001441. The existing height, length, UV islands
    # and window spacing along the facade stay intact. Fit only the depth.
    # The offset along the row leaves room for tree crowns at the south
    # end and the neighbouring building at the north end.
    xyz, inside = _region(mesh, 1752)
    a = math.radians(12.5)
    b = math.radians(101.78533563)
    u = np.array([math.cos(a), math.sin(a)])
    v = np.array([math.cos(b), math.sin(b)])
    w = np.array([-v[1], v[0]])
    loc = xyz[inside, :2].astype('d')
    centre = (loc.min(0)+loc.max(0))*.5
    longitudinal = (loc-centre) @ u
    transverse = (loc-centre) @ np.array([-u[1],u[0]])
    if abs(np.ptp(longitudinal)-44.60) > .01 or abs(np.ptp(transverse)-18.60) > .01:
        raise ValueError('Changed secondary building footprint')
    dest = np.array([-97.69431228,213.59110027]) - 2.52*v - 1.50*w
    xyz[inside,:2] = (dest + longitudinal[:,None]*v +
                      (11.20/18.60)*transverse[:,None]*w)
    mesh.vertices.foreach_set('co', xyz.ravel())
    mesh.update()


def _trim(plaza, street):
    # Exactly three old plaza triangles cover part of the mapped street.
    verts = [tuple(v.co) for v in street.vertices]
    cuts = []
    for tri in street.loop_triangles:
        q = [verts[i] for i in tri.vertices]
        if not _overlap(_bounds(q), _COURT):
            continue
        if tri.normal.z < 0:
            q.reverse()
        cuts.append([(a[1]-b[1], b[0]-a[0], a[0]*b[1]-a[1]*b[0])
                     for a,b in zip(q,q[1:]+q[:1])])
    bm = bmesh.new()
    try:
        bm.from_mesh(plaza)
        pending, shared = [], {}
        for f in bm.faces:
            poly = [tuple(v.co) for v in f.verts]
            x0,y0,x1,y1 = _bounds(poly)
            if not (_COURT[0]<=x0 and _COURT[1]<=y0 and x1<=_COURT[2] and y1<=_COURT[3]):
                continue
            pieces = [poly]
            for edges in cuts:
                pieces = [sub for piece in pieces for sub in _subtract(piece, edges)]
            pending.append((f,pieces,f.material_index))
            for v in f.verts:
                shared[tuple(round(x,6) for x in v.co)] = v
        if len(pending)!=3 or not cuts:
            raise ValueError('Unexpected Xiangyang plaza')
        for f,pieces,index in pending:
            bm.faces.remove(f)
            for poly in pieces:
                corners = []
                for pos in poly:
                    key = tuple(round(x,6) for x in pos)
                    if key not in shared:
                        shared[key] = bm.verts.new(pos)
                    v = shared[key]
                    if v not in corners:
                        corners.append(v)
                if len(corners) >= 3:
                    bm.faces.new(corners).material_index = index
        touched = set(shared.values())
        for e in list(bm.edges):
            if not e.link_faces and all(v in touched for v in e.verts):
                bm.edges.remove(e)
        for v in touched:
            if v.is_valid and not v.link_edges:
                bm.verts.remove(v)
        bm.normal_update()
        bm.to_mesh(plaza)
        plaza.update()
    finally:
        bm.free()


def build():
    """Apply once in memory. Stage and validate each change on a private copy."""
    objects = bpy.context.scene.objects
    office, context, west = [objects[k] for k in (_OFFICE, _CONTEXT, _WEST)]
    plaza, street = objects['广场'], objects['城市道路']
    if office.get(_MARK):
        if not all(ob.get(_MARK) for ob in (context, west, plaza)):
            raise ValueError('Incomplete earlier Xiangyang placement')
        return office
    if (office.parent or office.children or office.animation_data or
        office.get('arch_id') != 'xiangyang_office' or
        math.dist(office.location, (-28.00896,210.04214,0.))>.002):
        raise ValueError('Unexpected office transform')
    for ob in (context, west, plaza, street):
        if not ob.matrix_world.is_identity or ob.data.shape_keys or ob.animation_data:
            raise ValueError('Unexpected coordinate space or rig: '+ob.name)
    if plaza.data.uv_layers or context.data.uv_layers:
        raise ValueError('Unexpected UVs on grade or generic street mesh')
    cm, wm, pm = (ob.data.copy() for ob in (context, west, plaza))
    try:
        _retire_proxy(cm)
        _western_row(wm)
        _trim(pm, street.data)
        if any(d.validate(verbose=False) for d in (cm,wm,pm)):
            raise ValueError('Unexpected geometry repair required')
    except Exception:
        for d in (cm, wm, pm):
            bpy.data.meshes.remove(d)
        raise
    context.data, west.data, plaza.data = cm, wm, pm
    office['校正前位置_m'] = list(office.location)
    office.location.xy = _ORIGIN
    office['位置参考'] = 'OSM 950001442 轮廓质心。学院节点 14074228232 位于其内，向阳办公区范围 917379043。'
    office['学院参考'] = 'https://mkszyxy.bjtu.edu.cn/xygk/gljg/index.htm'
    west['向阳西侧参考'] = 'OSM 950001441，依长轴重排，进深按可用范围收窄，端部留空。'
    context['向阳片区'] = '950001442 远景体量已由独立的学院外壳替代'
    for ob in (office, context, west, plaza):
        ob[_MARK] = True
    bpy.context.view_layer.update()
    print('[sunny] Xiangyang office, western row, duplicate block and paving corrected')
    return office
