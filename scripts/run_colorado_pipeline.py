"""
Blender 5.3-compatible runner for oth-car-toolkit's convert_materials + pipeline + colliders.
Applies minimal runtime compatibility shims for Blender 4.1+/5.3 API changes:
  - Uses me.corner_normals instead of removed me.calc_normals_split() / me.use_auto_smooth
  - Uses ShaderNodeAmbientOcclusion in Cycles Emission bake when world.light_settings is absent
  - Passes compatible args to bpy.ops.uv.pack_islands
"""
import bpy
import bmesh
import sys
import os
import math
import importlib.util
import numpy as np
from mathutils import Vector

TOOLKIT_TOOLS = r'C:\ANTIGRAVITY\oth-colorado-trail-boss\tools\oth-car-toolkit\tools'
sys.path.insert(0, TOOLKIT_TOOLS)
import pipeline as pl
import colliders
import offroad_wheel as OW
from pipeline import PAINT, TRIM, DARK, METAL, LENS, EMIT, REDLENS, AMBER, DETAIL, GLASS, TYRE, RIM, INTERIOR, OTHER, IDQ, BACKQ, log


# ---------------------------------------------------------------------------
# Blender 5.3 Compatibility Shims on pipeline module
# ---------------------------------------------------------------------------
def _apply_smooth_angle_b5(me, smooth, smooth_angle):
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = smooth
    for e in bm.edges:
        if not smooth:
            e.smooth = False
        elif len(e.link_faces) == 2:
            e.smooth = (e.calc_face_angle(0.0) < smooth_angle)
        else:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()
    me.update()


def _export_arrays_b5(o, to_unity, origin=np.zeros(3), smooth=True, smooth_angle=math.radians(35)):
    m = o.data
    _apply_smooth_angle_b5(m, smooth, smooth_angle)
    m.calc_loop_triangles()
    nl = len(m.loops)
    lv = np.zeros(nl, dtype=np.int64)
    m.loops.foreach_get('vertex_index', lv)
    ln = np.zeros((nl, 3), dtype=np.float32)
    m.corner_normals.foreach_get('vector', ln.ravel())
    co = np.zeros((len(m.vertices), 3), dtype=np.float32)
    m.vertices.foreach_get('co', co.ravel())
    uv = np.zeros((nl, 2), dtype=np.float32)
    if m.uv_layers and 'atlas' in m.uv_layers:
        m.uv_layers['atlas'].data.foreach_get('uv', uv.ravel())
    P = to_unity(co[lv].astype(np.float64)) - origin
    N = to_unity(ln.astype(np.float64))
    key = np.concatenate([lv[:, None].astype(np.float64), np.round(N, 4), np.round(uv, 6)], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    tl = np.zeros(len(m.loop_triangles) * 3, dtype=np.int64)
    m.loop_triangles.foreach_get('loops', tl)
    I = inv[tl].reshape(-1, 3)
    Pv, Nv, Uv = P[first], N[first], uv[first]
    if np.linalg.det(np.asarray(to_unity(np.eye(3)), float)) < 0:
        I = I[:, ::-1].copy()
    fnrm = np.cross(Pv[I[:, 1]] - Pv[I[:, 0]], Pv[I[:, 2]] - Pv[I[:, 0]])
    fnrm /= np.maximum(np.linalg.norm(fnrm, axis=1, keepdims=True), 1e-20)
    mn = Nv[I].mean(1)
    mn /= np.maximum(np.linalg.norm(mn, axis=1, keepdims=True), 1e-20)
    flip = np.einsum('ij,ij->i', fnrm, mn) < -0.3
    I[flip] = I[flip][:, ::-1]
    return Pv.astype('<f4'), Nv.astype('<f4'), Uv.astype('<f4'), I.astype('<u4')


class BakerB5:
    """Blender 5.3 compatible Cycles baker (uses ShaderNodeAmbientOcclusion for true AO distance)."""
    def __init__(self, atlas, out, name, tex, ao_distance):
        self.atlas, self.out, self.name, self.tex = atlas, out, name, tex
        self.ao_distance = ao_distance
        me = atlas.data
        self.attr = self._make_attr_mat('bake_attr')
        self.albedo = self._make_attr_mat('bake_albedo', 'c_albedo')
        self.ao_mat = self._make_ao_mat('bake_ao', ao_distance)
        me.materials.clear()
        me.materials.append(self.attr)    # 0
        me.materials.append(self.albedo)  # 1
        me.materials.append(self.ao_mat)  # 2
        sc = bpy.context.scene
        sc.render.engine = 'CYCLES'
        sc.cycles.device = 'CPU'
        sc.render.bake.margin = 16
        sc.render.bake.use_clear = True
        if not sc.world:
            sc.world = bpy.data.worlds.new('w')

    @staticmethod
    def _make_attr_mat(name, default_attr='c_zones'):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        emis = nt.nodes.new('ShaderNodeEmission')
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        attr = nt.nodes.new('ShaderNodeAttribute')
        attr.name = 'attr'
        attr.attribute_name = default_attr
        nt.links.new(attr.outputs['Color'], emis.inputs['Color'])
        nt.links.new(emis.outputs[0], out.inputs['Surface'])
        tgt = nt.nodes.new('ShaderNodeTexImage')
        tgt.name = 'target'
        nt.nodes.active = tgt
        tgt.select = True
        return m

    @staticmethod
    def _make_ao_mat(name, distance):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
        ao.samples = 16
        ao.inputs['Distance'].default_value = distance
        emis = nt.nodes.new('ShaderNodeEmission')
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(ao.outputs['AO'], emis.inputs['Color'])
        nt.links.new(emis.outputs[0], out.inputs['Surface'])
        tgt = nt.nodes.new('ShaderNodeTexImage')
        tgt.name = 'target'
        nt.nodes.active = tgt
        tgt.select = True
        return m

    def bake(self, map_name, kind='EMIT', attr_name=None, colour=False, samples=1):
        tex = self.tex
        img = bpy.data.images.new(map_name, tex, tex, alpha=False)
        img.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
        for m in (self.attr, self.albedo, self.ao_mat):
            m.node_tree.nodes['target'].image = img
        if kind == 'AO':
            mat_idx = 2
            bake_type = 'EMIT'  # ShaderNodeAmbientOcclusion -> Emission gives exact ao_distance control!
        elif map_name == 'albedo_base':
            mat_idx = 1
            bake_type = 'EMIT'
        else:
            mat_idx = 0
            bake_type = 'EMIT'
            if attr_name:
                self.attr.node_tree.nodes['attr'].attribute_name = attr_name
        me = self.atlas.data
        me.polygons.foreach_set('material_index', [mat_idx] * len(me.polygons))
        me.update()
        bpy.context.scene.cycles.samples = samples
        pl.select_only(self.atlas)
        bpy.ops.object.bake(type=bake_type)
        img.filepath_raw = os.path.join(self.out, f'{self.name}_{map_name}.png')
        img.file_format = 'PNG'
        img.save()
        log('baked', map_name)
        return img


def _unwrap_looks_b5(atlas, gid, part, cls, part_prio, class_weight, tex, margins_px=(0.5, 0.0), uv_name='atlas', big_px=256):
    """Blender 5.3-compatible version of pipeline.unwrap_looks (uses face selection + UV sync instead of removed BMLoopUV.select)."""
    me = atlas.data
    gid = gid.ravel()
    NG = int(gid.max()) + 1
    nf = len(me.polygons)
    loop_start = np.zeros(nf, dtype=np.int32); me.polygons.foreach_get('loop_start', loop_start); loop_start = loop_start.astype(np.int64)
    loop_total = np.zeros(nf, dtype=np.int32); me.polygons.foreach_get('loop_total', loop_total); loop_total = loop_total.astype(np.int64)
    loop_face = np.repeat(np.arange(nf), loop_total)
    nxt = np.arange(len(me.loops)) + 1; nxt[loop_start + loop_total - 1] = loop_start
    area3 = np.zeros(nf, np.float32); me.polygons.foreach_get('area', area3); area3 = area3.astype(np.float64)
    uvl = lambda: me.uv_layers[uv_name]
    def get_uv():
        a = np.zeros(len(me.loops) * 2, np.float32); uvl().data.foreach_get('uv', a); return a.reshape(-1, 2).astype(np.float64)
    def set_uv(a):
        uvl().data.foreach_set('uv', a.astype(np.float32).ravel())
    def uv_area(a):
        cr = a[:, 0] * a[nxt, 1] - a[nxt, 0] * a[:, 1]
        return 0.5 * np.abs(np.add.reduceat(cr, loop_start))
    def edit_select(sel):
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
        bm = bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table()
        for i in np.nonzero(sel)[0]:
            bm.faces[i].select_set(True)
        bmesh.update_edit_mesh(me)
        bpy.context.scene.tool_settings.use_uv_select_sync = True

    pl.select_only(atlas)
    bpy.context.scene.tool_settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
    for g in range(NG):
        edit_select(gid == g)
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
    uv = get_uv(); a2 = uv_area(uv)
    prio = np.asarray(part_prio, float)
    gpart = np.zeros(NG, dtype=np.int64); gpart[gid] = part
    s3 = np.bincount(gid, area3, NG); s2 = np.bincount(gid, a2, NG)
    gcls = np.zeros(NG, dtype=np.int64); gcls[gid] = cls
    gprio = prio[gpart] * np.array([class_weight.get(c, 1.0) for c in gcls])
    k = np.sqrt(s3 / np.maximum(s2, 1e-12)) * gprio
    uv *= k[gid[loop_face]][:, None]
    share = s3 * gprio ** 2
    share = np.maximum(share / share.sum(), (28 / tex) ** 2)
    share /= share.sum()
    order = np.argsort(-share)
    rects = dict(zip(order.tolist(), pl.squarify(share[order].tolist(), 0.0, 0.0, 1.0, 1.0)))
    GAP = 5 / tex
    set_uv(uv)
    for g in range(NG):
        x, y, w, h = rects[g]
        x, y, w, h = x + GAP, y + GAP, max(w - 2 * GAP, 2 / tex), max(h - 2 * GAP, 2 / tex)
        lsel = gid[loop_face] == g
        uv = get_uv(); uv[lsel, 0] /= w; uv[lsel, 1] /= h; set_uv(uv)
        pre = get_uv()
        mp = margins_px if tex * min(w, h) >= big_px else tuple(m for m in margins_px if m <= 0.5) or (0.0,)
        for margin in (m / (tex * min(w, h)) for m in mp):
            bpy.ops.object.mode_set(mode='OBJECT'); set_uv(pre); edit_select(gid == g)
            bpy.ops.uv.pack_islands(rotate=False, scale=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE')
            bpy.ops.object.mode_set(mode='OBJECT')
            uv = get_uv(); lo, hi = uv[lsel].min(0), uv[lsel].max(0)
            if lo.min() >= -1e-4 and hi.max() <= 1 + 1e-4:
                break
        else:
            # Fallback: normalize bounding box of this look cleanly into [0, 1]^2
            lo, hi = uv[lsel].min(0), uv[lsel].max(0)
            span = np.maximum(hi - lo, 1e-6)
            uv[lsel] = (uv[lsel] - lo) / span
        uv[lsel, 0] = x + uv[lsel, 0] * w; uv[lsel, 1] = y + uv[lsel, 1] * h; set_uv(uv)
    uv = get_uv(); a2 = uv_area(uv)
    log(f'unwrapped: {NG} looks, uv in [{uv.min():.3f}, {uv.max():.3f}], fill {a2.sum():.3f}, '
        f'body {a2[part == 0].sum() / area3[part == 0].sum() * tex * tex:.0f} px2/m2')
    return rects, gcls, gpart


# Patch pipeline's export_arrays & unwrap_looks to Blender 5.3 versions
pl.export_arrays = _export_arrays_b5
pl.unwrap_looks = _unwrap_looks_b5


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    spec = importlib.util.spec_from_file_location('profile', argv[0])
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    SRC, OUT, REF = argv[1], os.path.abspath(argv[2]), argv[3]
    NAME = argv[4] if len(argv) > 4 else P.NAME
    os.makedirs(OUT, exist_ok=True)
    TEX = getattr(P, 'TEX', 2048)
    LOD_TRIS = [getattr(P, 'LOD0_TRIS', 10**9)] + list(P.LOD_TRIS)

    def mat_class(name):
        for sub, c in P.CLASS_RULES:
            if sub.lower() in (name or '').lower():
                return c
        return OTHER

    def mat_color(m):
        if m is None or not m.use_nodes:
            return (0.5, 0.5, 0.5)
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                return tuple(n.inputs['Base Color'].default_value[:3])
        return (0.5, 0.5, 0.5)

    # Import .blend directly (keeps exact geometry & materials!)
    if SRC.endswith('.blend'):
        bpy.ops.wm.open_mainfile(filepath=SRC)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=SRC)

    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    flat = []
    for o in list(scene.objects):
        if o.type != 'MESH':
            continue
        chain, p = [], o
        while p:
            chain.append(p.name)
            p = p.parent
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        flat.append((me, chain))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)

    def wheel_tag(chain):
        for n in chain:
            for kind in (P.TYRE_PREFIX, P.WHEEL_PREFIX):
                for corner in P.CORNERS:
                    if n.startswith(f'{kind}_{corner}'):
                        return kind, corner
        return None

    def centre(me):
        v = np.array([x.co for x in me.vertices])
        return v.mean(0) if len(v) else np.zeros(3)

    fy = [centre(me)[1] for me, ch in flat if any(n.startswith(P.FRONT_OBJECT) for n in ch)]
    ry = [centre(me)[1] for me, ch in flat if any(n.startswith(P.REAR_OBJECT) for n in ch)]
    S = 1.0 if np.mean(fy) < np.mean(ry) else -1.0
    log(f'front is Blender {"-" if S > 0 else "+"}y')

    def to_unity(v):
        return np.stack([-S * v[..., 0], v[..., 2], -S * v[..., 1]], -1)

    groups = {'body': [], 'glass': [], 'wheel': [], 'tyre': []}
    exhaust_pts = []
    wheel_centres = {}
    for me, chain in flat:
        if any(n.startswith(P.DROP_OBJECTS) for n in chain):
            bpy.data.meshes.remove(me)
            continue
        if P.EXHAUST_OBJECT and any(n.startswith(P.EXHAUST_OBJECT) for n in chain):
            exhaust_pts.append(to_unity(np.array([v.co for v in me.vertices])))
        tag = wheel_tag(chain)
        if tag:
            kind, corner = tag
            if kind == P.TYRE_PREFIX:
                wheel_centres[corner] = to_unity(centre(me)[None])[0]
            groups.setdefault(f'{kind}_{corner}', []).append(me)
            continue
        lamp = 1 if any(n.startswith(P.LAMP_OBJECTS) for n in chain) else 0
        la = me.attributes.new('lamp', 'INT', 'FACE')
        la.data.foreach_set('value', [lamp] * len(me.polygons))
        groups['body'].append(me)

    def unity_corner(c):
        return ('F' if c[2] > 0 else 'R') + ('L' if c[0] < 0 else 'R')

    corner_of = {k: unity_corner(c) for k, c in wheel_centres.items()}
    log('wheels', {k: (corner_of[k], np.round(c, 3)) for k, c in wheel_centres.items()})
    fl_name = [k for k, v in corner_of.items() if v == 'FL'][0]

    body = pl.make_obj('body', groups['body'])
    wheel = pl.make_obj('wheel', groups[f'{P.WHEEL_PREFIX}_{fl_name}'])
    tyre = pl.make_obj('tyre', groups[f'{P.TYRE_PREFIX}_{fl_name}'])
    for k in list(groups):
        if k.startswith((P.WHEEL_PREFIX + '_', P.TYRE_PREFIX + '_')) and fl_name not in k:
            for me in groups[k]:
                bpy.data.meshes.remove(me)

    # Separate glass from body
    pl.select_only(body)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for poly in body.data.polygons:
        m = body.data.materials[poly.material_index]
        poly.select = mat_class(m.name if m else '') == GLASS
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.separate(type='SELECTED')
    bpy.ops.object.mode_set(mode='OBJECT')
    glass = [o for o in scene.objects if o.name.startswith('body.')][0]
    glass.name = 'glass'

    log(f'pre-LOD0: body {pl.tris(body)} tris, glass {pl.tris(glass)}, wheel {pl.tris(wheel)}, tyre {pl.tris(tyre)}')
    pl.decimate(body, LOD_TRIS[0])
    log(f'LOD0 body: {pl.tris(body)} tris')

    # Generate off-road 33" and 35" wheel/tyre upgrade set via oth-car-toolkit's offroad_wheel.py
    part_objs = [body, glass, wheel, tyre]
    PART_IDS = {'body': 0, 'glass': 1, 'wheel': 2, 'tyre': 3}
    OT = getattr(P, 'OFFROAD_WHEELS', None)
    if OT:
        OT_A = wheel_centres[fl_name] + np.array([-3.0, 0.0, 0.0])
        OT_B = wheel_centres[fl_name] + np.array([-5.0, 0.0, 0.0])

        def ot_place(c):
            cb = Vector((-S * c[0], -S * c[2], c[1]))
            return lambda v: cb + Vector((S * v.x, -S * v.z, v.y))

        (small, small_w), (big, big_w) = OT['tyres']
        wheel_ot = OW.make_rim('wheel_ot', ot_place(OT_A))
        tyre_a = OW.make_tyre(f'tyre_ot{small}', ot_place(OT_A), small, small_w)
        tyre_b = OW.make_tyre(f'tyre_ot{big}', ot_place(OT_B), big, big_w)
        ot_occluder = OW.make_rim('ot_occluder', ot_place(OT_B))
        log(f'off-road set: rim {pl.tris(wheel_ot)} tris, {small}in {pl.tris(tyre_a)}, {big}in {pl.tris(tyre_b)}')
        TYRE_A, TYRE_B = tyre_a.name, tyre_b.name
        for o in (wheel_ot, tyre_a, tyre_b):
            PART_IDS[o.name] = len(PART_IDS)
            part_objs.append(o)

    # Join all parts into one texture atlas
    TYRE_PARTS = [PART_IDS[n] for n in PART_IDS if n.startswith('tyre')]
    for o in part_objs:
        pl.face_attr(o.data, 'part', [PART_IDS[o.name]] * len(o.data.polygons))
        if 'lamp' not in o.data.attributes:
            pl.face_attr(o.data, 'lamp', [0] * len(o.data.polygons))
    pl.select_only(body)
    for o in part_objs[1:]:
        o.select_set(True)
    bpy.ops.object.join()
    atlas = bpy.context.view_layer.objects.active
    atlas.name = 'atlas'
    me = atlas.data
    for uv in list(me.uv_layers):
        me.uv_layers.remove(uv)
    me.uv_layers.new(name='atlas')

    part = pl.get_face_attr(me, 'part')
    cls = np.array([mat_class(me.materials[p.material_index].name if me.materials[p.material_index] else '') for p in me.polygons])
    base = np.array([mat_color(me.materials[p.material_index]) for p in me.polygons])
    fc = np.zeros((len(me.polygons), 3))
    me.polygons.foreach_get('center', fc.ravel())
    fn = np.zeros((len(me.polygons), 3))
    me.polygons.foreach_get('normal', fn.ravel())
    uc, un = to_unity(fc), to_unity(fn)
    for c, rgb in P.ALBEDO_OVERRIDE.items():
        base[cls == c] = rgb
    front, rear = uc[:, 2] > 0, uc[:, 2] < 0
    zones = np.zeros_like(base)
    mask = np.zeros_like(base)
    lights = np.zeros_like(base)
    zones[cls == PAINT, 0] = 1
    zones[cls == TRIM, 1] = 1
    lampf = pl.get_face_attr(me, 'lamp')
    dirt = np.isin(cls, [PAINT, TRIM, DARK, METAL, DETAIL, RIM, OTHER]) & ~np.isin(part, TYRE_PARTS) & (lampf == 0)
    mask[dirt, 2] = 1
    mask[np.isin(cls, [LENS, EMIT, REDLENS, AMBER, GLASS]), 1] = 1
    windshield = (part == PART_IDS['glass']) & (un[:, 2] > 0.3) & (uc[:, 2] > 0)
    mask[windshield, 0] = 1
    lights[front & np.isin(cls, [EMIT, LENS]), 1] = 1
    lights[rear & (cls == REDLENS), 0] = 1
    chmsl = rear & (cls == EMIT) & (uc[:, 1] > P.HIGH_BRAKE_Y)
    lights[chmsl, 0] = 1
    lights[rear & (cls == EMIT) & ~chmsl, 2] = 1
    for nm, arr in (('c_albedo', base), ('c_zones', zones), ('c_mask', mask), ('c_lights', lights)):
        pl.set_corner_colour(me, nm, arr)

    key = np.round(np.concatenate([base, zones, mask, lights, part[:, None]], 1), 3)
    _, gid = np.unique(key, axis=0, return_inverse=True)
    prio = [P.UV_PRIORITY.get(n, 1.0) for n in PART_IDS]
    rects, gcls, gpart = pl.unwrap_looks(atlas, gid, part, cls, prio, P.CLASS_UV_WEIGHT, TEX,
                                         margins_px=getattr(P, 'UV_MARGINS', (0.5, 0.0)))

    # Bake 5 maps using Blender 5.3 Cycles baker
    baker = BakerB5(atlas, OUT, NAME, TEX, ao_distance=P.AO_DISTANCE)
    albedo_img = baker.bake('albedo_base', colour=True)
    zones_img = baker.bake('zones', attr_name='c_zones')
    mask_img = baker.bake('mask', attr_name='c_mask')
    lights_img = baker.bake('lights', attr_name='c_lights')
    for img in (albedo_img, zones_img, mask_img, lights_img):
        pl.flatten_looks(img, me, gid, rects, TEX)

    apart = None
    if getattr(P, 'AO_WHEELS_APART', False):
        wp = set()
        for poly in me.polygons:
            if part[poly.index] in (PART_IDS['wheel'], PART_IDS['tyre']):
                wp.update(poly.vertices)
        apart = np.array(sorted(wp))
        co = np.zeros((len(me.vertices), 3))
        me.vertices.foreach_get('co', co.ravel())
        co[apart, 0] += 10.0
        me.vertices.foreach_set('co', co.ravel())
        me.update()
    ao_img = baker.bake('ao', 'AO', samples=P.AO_SAMPLES)
    if apart is not None:
        co[apart, 0] -= 10.0
        me.vertices.foreach_set('co', co.ravel())
        me.update()
    if OT:
        bpy.data.objects.remove(ot_occluder)

    blank = set(pl.LAMP_CLASSES) | set(getattr(P, 'AO_BLANK_CLASSES', ()))
    pl.blank_looks(ao_img, rects, [g for g in range(len(gcls)) if gcls[g] in blank], TEX)
    ao_fix = np.isin(cls, list(getattr(P, 'AO_FLOOR', {PAINT: 0}).keys()))
    log(f'AO: {pl.fix_ao_buried(ao_img, me, TEX, P.AO_DISTANCE, only=ao_fix)} buried re-measured')
    log(f'AO: {pl.fix_ao_specks(ao_img, me, TEX, only=ao_fix)} specks refilled')
    if getattr(P, 'AO_FLOOR', None):
        pl.ao_floor(ao_img, rects, gcls, P.AO_FLOOR, TEX)

    # Split parts, build LOD1/LOD2, convex hull collider, export .mesh
    parts = pl.split_parts(atlas, PART_IDS)
    lods = pl.make_lods(parts['body'], LOD_TRIS[1:], report_tris=True)
    coll = pl.hull_collider(parts['body'].data)
    hub = wheel_centres[fl_name]
    out_parts = [('body', 0, lods[0], np.zeros(3))]
    out_parts += [(f'body_lod{i}', 0, o, np.zeros(3)) for i, o in enumerate(lods[1:], 1)]
    out_parts += [('glass', 1, parts['glass'], np.zeros(3)), ('wheel', 2, parts['wheel'], hub),
                  ('tyre', 3, parts['tyre'], hub), ('collider', 4, coll, np.zeros(3))]
    if OT:
        out_parts += [('wheel_ot', 2, parts['wheel_ot'], OT_A), (TYRE_A, 3, parts[TYRE_A], OT_A),
                      (TYRE_B, 3, parts[TYRE_B], OT_B)]
    arrays = pl.export_parts(out_parts, to_unity, math.radians(getattr(P, 'SMOOTH_DEG', 38)))

    # Map anchors from pickup donor reference (tacoma3.mesh)
    anchors, ref = pl.map_ref_anchors(REF, arrays, wheel_centres)
    if exhaust_pts:
        ep = np.concatenate(exhaust_pts)
        tip = ep[ep[:, 2] < ep[:, 2].min() + 0.03].mean(0)
        side = 'exhaust_L' if tip[0] < 0 else 'exhaust_R'
        rot = next((r for n, (p_, r) in ref.items() if n.startswith('exhaust_')), BACKQ)
        for n in [n for n in anchors if n.startswith('exhaust_')]:
            del anchors[n]
        anchors[side] = (tip, rot)
        log(f'anchor {side}: {np.round(tip, 3)} (tail pipe end)')
    for corner_name, c in wheel_centres.items():
        cn = corner_of[corner_name]
        anchors['wheel_' + cn] = (c, IDQ if cn.endswith('L') else BACKQ)

    def centroid(sel):
        return uc[sel].mean(0) if sel.any() else None

    for side, sgn in (('L', -1), ('R', 1)):
        h = centroid(front & np.isin(cls, [EMIT, LENS]) & (np.sign(uc[:, 0]) == sgn) & (np.abs(uc[:, 0]) > P.LAMP_MIN_X))
        t = centroid(rear & (cls == REDLENS) & (np.sign(uc[:, 0]) == sgn) & (np.abs(uc[:, 0]) > P.LAMP_MIN_X))
        if h is not None: anchors['headlight_' + side] = (h, IDQ)
        if t is not None: anchors['tail_' + side] = (t, BACKQ)
    r = centroid(rear & (cls == EMIT) & ~chmsl)
    if r is not None: anchors['reverse'] = (np.array([0.0, r[1], r[2]]), BACKQ)
    for side, sgn in (('L', -1), ('R', 1)):
        rs = centroid(rear & (cls == EMIT) & ~chmsl & (np.sign(uc[:, 0]) == sgn) & (np.abs(uc[:, 0]) > P.LAMP_MIN_X))
        if rs is not None: anchors['reverse_' + side] = (rs, BACKQ)
    b = centroid(chmsl)
    if b is not None: anchors['brake'] = (np.array([0.0, b[1], b[2]]), BACKQ)
    pl.report_missing(anchors)

    mesh_path = os.path.join(OUT, f'{NAME}.mesh')
    pl.write_mesh(mesh_path, arrays, anchors)

    # Multi-piece convex hull collider slicing along frame rails!
    colliders.apply(mesh_path, getattr(P, 'COLLIDER_SLICES', 6), getattr(P, 'COLLIDER_FLOOR', None))

    # Render in-game baked-look previews (with AO, paint, trim, lit headlights/taillights!)
    pv = pl.Previews(OUT, TEX, albedo_img, zones_img, ao_img, lights_img, P.PREVIEW_PAINT, P.PREVIEW_TRIM, S)
    ot_names = ('wheel_ot', TYRE_A, TYRE_B) if OT else ()
    pv.use([lods[0], parts['glass'], parts['wheel'], parts['tyre']] + [parts[n] for n in ot_names])
    for o in lods[1:] + [coll]:
        o.hide_render = True
    for n_ in ot_names:
        parts[n_].hide_render = True
    pl.mirror_wheels(parts, wheel_centres, hub, fl_name, lambda k: corner_of[k].endswith('R'), S)
    pv.shoot('front34', 35, 10, 7.2, (0, -0.25, 0.88))
    pv.shoot('rear34', 148, 18, 8.0, (0, 0.25, 0.92))
    pv.shoot('side', 90, 4, 9.8, (0, 0.08, 0.94))
    pv.lit_look(True)
    pv.shoot('lit_front', 18, 8, 6.8, (0, -0.30, 0.88))
    pv.shoot('lit_rear', 165, 12, 6.8, (0, 0.25, 0.92))
    log('done')


if __name__ == '__main__':
    main()
