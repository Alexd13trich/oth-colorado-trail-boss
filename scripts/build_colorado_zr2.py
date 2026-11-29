"""
Showroom-grade v4 procedural 2026 Chevrolet Colorado Trail Boss for Over the Hill.

Refined against orthographic 4-view blueprint + Trail Boss side & rear-3/4 reference photos
at exact 0.9709x donor-wheelbase proportional scale (WHEELBASE = 3.240m for Car_Burro axles):
  1. True Blueprint Proportions & Lifted Trail Boss Stance:
     - Overall Length: 5.258m (5,416mm * 0.9709) with balanced front/rear overhangs (0.92m / 1.095m)
     - Overall Width: 1.930m excl. mirrors (1,983mm * 0.9709), 2.090m incl. mirrors (2,144mm * 0.9709)
     - Overall Height: 1.925m roof / 1.970m shark-fin (2,028mm * 0.9709)
     - True 5-ft Short Box (1.57m outer / ~1.48m inner floor) with compact sculpted wheelhouse humps
     - Authentic 2" lifted Trail Boss stance, tucked painted rocker & sculpted lower door crease
  2. Squared-Off Chevy Trail Boss Trapezoidal Wheel Arches & Wide-Stance Flares:
     - Exact superellipse flat-top trapezoidal arch curve shared across body skin, matte-black
       Trail Boss flares, and curved wheel-well liners -> 0 light leaks, 0 hits on 33"/35" tires
  3. Authentic Crew Cab Greenhouse & Hood Power Dome:
     - Raised central hood power dome with twin sculpted longitudinal character creases
     - Sleek tapered roof, slimmed crisp C-pillar, pronounced rear window upward beltline kink,
       clean door-mounted squared Trail Boss mirrors, watertight unified greenhouse glass
  4. Sculpted Tailgate, Wraparound Taillights & Matte-Black CornerStep Rear Bumper:
     - Zero X=0 mirror/subsurf center pinch artifacts (open center-plane topology)
     - Recessed horizontal tailgate stamping channel with body-colored 3D CHEVROLET relief,
       upper tailgate spoiler lip, and recessed handle/camera bezel
     - Contoured wraparound vertical taillights with smoked housing & lower clear reverse lens
     - Matte-black wraparound rear bumper with deep CornerStep pockets, trapezoidal license plate
       recess, and Class III tow hitch receiver

Coordinate convention (matches oth-car-toolkit convert_materials.py):
    Blender -Y = Front (Unity +Z)
    Blender +Y = Rear  (Unity -Z)
    Blender +X = Left  (Unity -X, driver side)
    Blender -X = Right (Unity +X, passenger side)
    Blender +Z = Up    (Unity +Y), Z = 0 is ground contact under stock 32" tires.
"""

import bpy
import bmesh
import math
import os
import sys
from mathutils import Vector, Matrix


# ---------------------------------------------------------------------------
# True-to-Life 2026 Chevy Colorado ZR2 Wide-Body Off-Road Flagship Dimensions
# Deltas vs. locked Trail Boss baseline (WHEELBASE = 3.240m unchanged):
#   - Overall Length: -0.013m shorter (high-clearance cut-away front & rear bumpers)
#   - Body Width excl. mirrors: wide aggressive ZR2 fender flares (1.983m real / 1.930m scaled)
#   - Ground Clearance / Ride Height: +0.031m (+1.22 in) lift over Trail Boss (+3.0 in over base)
#   - Overall Height: +0.050m (+1.97 in) taller (+0.031m body lift + taller ZR2 roof/shark-fin)
#   - Front/rear track width: wheel hubs moved outward by +0.0013m (0.05 in) per side
#   - Tires: LT285/70R17 MT (radius 0.415m, width 0.285m) on 17x8.0" beadlock-capable wheels
# ---------------------------------------------------------------------------
WHEELBASE = 3.240
Y_FRONT_AXLE = -1.675
Y_REAR_AXLE = Y_FRONT_AXLE + WHEELBASE  # +1.565
TRACK_HALF = 0.825 + 0.0013             # 0.8263 m (outward by +0.0013m / +0.05 in per side!)
STOCK_TYRE_R = 0.415                    # LT285/70R17 MT exact radius (0.831m OD)
STOCK_TYRE_D = STOCK_TYRE_R * 2.0       # 0.830 m
STOCK_TYRE_W = 0.285                    # 285mm exact width (11.22 in)
HUB_Z = STOCK_TYRE_R                    # 0.415 m
DZ_BODY = +0.031                        # Raise chassis/body ride height by +1.22 in (+0.031m)

# Squared-off trapezoidal ZR2 wheel arches: extra clearance for 33"/35" MT tires + visible DSSV dampers!
FRONT_ARCH_R_Y = 0.512
FRONT_ARCH_TOP = 1.032
FRONT_ARCH_INNER_X = 0.415

REAR_ARCH_R_Y = 0.495
REAR_ARCH_TOP = 1.032
REAR_ARCH_INNER_X = 0.600

# Longitudinal Blueprint Stations (trimmed -0.013m overall via cut-away high-clearance bumpers!)
Y_NOSE = -2.585         # +7mm shorter front overhang (38.3 deg approach angle cut-away)
Y_HOOD_FRONT = -2.512
Y_COWL = -1.190
Y_WS_TOP = -0.455
Y_B_PILLAR = 0.020
Y_ROOF_REAR = 0.865
Y_CAB_BACK = 0.955
Y_BED_START = 0.985
Y_BED_END = 2.555
Y_REAR_BUMP = 2.654     # -6mm shorter rear overhang (25.1 deg departure angle cut-away -> -0.013m total!)

# Vertical Blueprint Stations (true 2" lifted Trail Boss stance & scaled 1.97m overall height!)
Z_SILL = 0.435          # Authentic 2" lifted Trail Boss rocker height (clears 0.430 collider floor)
Z_BELT = 1.280          # Tall modern 3rd-gen Colorado athletic beltline
Z_BED_TOP = 1.340       # Crisp high bedside rail matching rear beltline upsweep
Z_ROOF_EDGE = 1.870     # Sleek roof shoulder matching scaled 2,028mm overall height!
Z_ROOF_CROWN = 1.925    # Gently crowned roof center (+ shark-fin -> 1.972m vs 1.969m target!)
Z_BED_FLOOR = 0.835     # Clears donor rigged axles cleanly underneath


# ---------------------------------------------------------------------------
# Materials (mapped cleanly to oth-car-toolkit CLASS_RULES - DO NOT RENAME!)
# ---------------------------------------------------------------------------
MAT_SPECS = {
    'mat_body':           ((0.028, 0.032, 0.038), 0.16, 0.30), # Gloss Black preview (PAINT zone)
    'mat_trim':           ((0.048, 0.050, 0.056), 0.72, 0.05), # Molded Charcoal/Matte-Black Trail Boss fascia & flares (TRIM)
    'mat_dark':           ((0.014, 0.015, 0.018), 0.84, 0.05), # Deep matte black seals, grille mesh, liners, seams (DARK)
    'mat_metal':          ((0.58, 0.60, 0.64),    0.24, 0.88), # Satin silver skid valence, headlamp reflector bowls, badges (METAL)
    'mat_tow_red':        ((0.72, 0.024, 0.024),  0.30, 0.20), # Red TRAIL BOSS accent / front tow hooks (DETAIL)
    'mat_glass':          ((0.020, 0.032, 0.048), 0.04, 0.18), # Glossy dark-tinted curved automotive glass (GLASS)
    'mat_headlight_emit': ((0.96, 0.97, 1.00),    0.08, 0.0),  # Crisp LED DRL & headlamps (EMIT)
    'mat_fog_emit':       ((0.92, 0.95, 1.00),    0.12, 0.0),  # Fog emitters (EMIT)
    'mat_redlens':        ((0.74, 0.018, 0.018),  0.12, 0.0),  # Tail/brake red LED lenses (REDLENS)
    'mat_chmsl_emit':     ((0.86, 0.03, 0.03),    0.12, 0.0),  # 3rd brake lamp (EMIT above HIGH_BRAKE_Y)
    'mat_reverse_emit':   ((0.94, 0.94, 0.96),    0.12, 0.0),  # Reverse lamps (EMIT rear)
    'mat_amber':          ((0.94, 0.36, 0.015),   0.14, 0.0),  # Colorado amber inner & outer corner markers (AMBER)
    'mat_dssv_gold':      ((0.78, 0.54, 0.12),    0.26, 0.85), # Anodized gold Multimatic DSSV spool-valve damper reservoirs
    'mat_rim_black':      ((0.018, 0.020, 0.024), 0.22, 0.72), # Satin-black 17" ZR2 beadlock-capable alloy wheels (RIM)
    'mat_tyre':           ((0.026, 0.027, 0.030), 0.86, 0.0),  # LT285/70R17 Mud-Terrain rubber (TYRE)
}

MAT_CACHE = {}


def get_mat(name):
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    rgb, rough, metal = MAT_SPECS[name]
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (*rgb, 1.0)
        bsdf.inputs['Roughness'].default_value = rough
        bsdf.inputs['Metallic'].default_value = metal
    m.diffuse_color = (rgb[0] ** (1 / 2.2), rgb[1] ** (1 / 2.2), rgb[2] ** (1 / 2.2), 1.0)
    MAT_CACHE[name] = m
    return m


# ---------------------------------------------------------------------------
# Unified Parametric Automotive Surface Equations
# (Guarantees 100% watertight seams between doors, pillars, rubber seals, and glass!)
# ---------------------------------------------------------------------------
def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def arch_height_norm(u):
    """Chevy Trail Boss squared-off trapezoidal wheel arch normalized height h(u) for u = |dy|/ry in [0, 1]."""
    u = abs(u)
    if u >= 1.0:
        return 0.0
    return (1.0 - (u ** 5.0)) ** (1.0 / 2.8)


def arch_cutout_z(y, yc, ry, z_top, z_sill):
    """Squared-off trapezoidal Colorado Trail Boss wheel arch cutout height."""
    dy = abs(y - yc)
    if dy >= ry:
        return z_sill
    return z_sill + (z_top - z_sill) * arch_height_norm(dy / ry)


def front_plan_bow(x, amount=0.115):
    nx = min(1.0, abs(x) / 0.90)
    return amount * (nx ** 2.2)


def belt_z_at(y):
    """Exact beltline height along Crew Cab with signature crisp Colorado rear-door upward kink!"""
    if y <= Y_COWL:
        return Z_BELT + 0.012
    if y >= Y_CAB_BACK:
        return Z_BELT + 0.060
    # Flat level sill across front door & front half of rear door, then crisp upward kink to bed rail!
    if y > 0.36:
        kick = 0.060 * smoothstep((y - 0.36) / (0.80 - 0.36))
    else:
        kick = 0.0
    return Z_BELT + kick


def roof_half_width_at(y):
    """Gently tapered Crew Cab roof half-width (matching blueprint top-down taper)."""
    t = max(0.0, min(1.0, (y - Y_WS_TOP) / (Y_CAB_BACK - Y_WS_TOP)))
    # Widest around B-pillar (t~0.35), tapering gently toward windshield & cab rear
    return 0.652 + 0.036 * math.sin((t ** 0.85) * math.pi)


def roof_z_at(y, x):
    """Exact gently crowned roof surface height at (x, y)."""
    t = max(0.0, min(1.0, (y - Y_WS_TOP) / (Y_CAB_BACK - Y_WS_TOP)))
    z_arch = Z_ROOF_CROWN - 0.024 * ((t - 0.40) * 2.0) ** 2
    w_roof = roof_half_width_at(y)
    u = min(1.0, abs(x) / max(w_roof, 0.1))
    return z_arch - 0.050 * (u ** 2.2)


def cab_side_x(y, v):
    """
    Unified curved greenhouse tumblehome surface for v in [0=beltline .. 1=roof edge].
    Used identically by A-pillars, B-pillars, C-pillars, window seals, and side glass!
    """
    t_len = max(0.0, min(1.0, (y - Y_COWL) / (Y_CAB_BACK - Y_COWL)))
    x_belt = 0.840 + 0.010 * math.sin(t_len * math.pi)
    x_roof = roof_half_width_at(max(Y_WS_TOP, min(Y_CAB_BACK, y))) + 0.005
    # Smooth convex tumblehome curve
    return x_belt + (x_roof - x_belt) * (v ** 1.08) + 0.020 * math.sin(v * math.pi)


def cab_side_z(y, v):
    """Unified vertical interpolation from beltline (v=0) up to roof cant rail (v=1)."""
    zb = belt_z_at(y)
    y_clamped = max(Y_WS_TOP, min(Y_CAB_BACK, y))
    zr = roof_z_at(y_clamped, roof_half_width_at(y_clamped))
    return zb + (zr - zb) * v


def body_outer_x_at(y, z=None):
    """
    Exact painted body outer X contour at (y, z).
    Scaled to 0.9709x Trail Boss width: painted body ~1.79-1.83m, Trail Boss flares ~1.93m!
    """
    if y < -1.92:
        t_f = (-1.92 - y) / (-1.92 - (-2.42))
        x_taper = -0.068 * (max(0.0, t_f) ** 1.75)
    elif y > 2.04:
        t_r = (y - 2.04) / (Y_BED_END - 2.04)
        x_taper = -0.044 * (max(0.0, t_r) ** 1.8)
    else:
        x_taper = 0.0
    # Muscular Trail Boss front & rear fender haunches visible in overhead blueprint
    haunch = (0.026 * math.exp(-((y - Y_FRONT_AXLE) / 0.42) ** 2) +
              0.028 * math.exp(-((y - Y_REAR_AXLE) / 0.44) ** 2))
    x_mid = 0.888 + haunch + x_taper
    if z is None or z >= 0.80:
        return x_mid
    # Lower body side tucks cleanly inward from x_mid (z>=0.80) down to tucked painted rocker (z=Z_SILL)!
    x_low = 0.822 + haunch * 0.30 + x_taper
    t_z = smoothstep((z - Z_SILL) / (0.80 - Z_SILL))
    return x_low + (x_mid - x_low) * t_z


def windshield_pt(u_x, v_t, inset=0.0):
    """
    Sleek 2026 Colorado pickup windshield surface:
      u_x in [-1..+1] across width, v_t in [0=cowl .. 1=roof brow header].
    """
    vc = max(0.0, min(1.0, v_t))
    half_w = 0.715 + (0.618 - 0.715) * (vc ** 1.05)
    x = u_x * half_w
    bow = 0.044 * (abs(u_x) ** 2.0) * (1.0 - 0.16 * v_t)
    y = (Y_COWL + 0.022) + ((Y_WS_TOP + 0.042) - (Y_COWL + 0.022)) * v_t + bow + inset
    z0 = Z_BELT + 0.052 - 0.012 * (abs(u_x) ** 2)
    z1 = roof_z_at(Y_WS_TOP + 0.042, abs(x)) - 0.052  # crisp 5.2cm painted curved roof brow header
    z = z0 + (z1 - z0) * v_t + 0.012 * math.sin(v_t * math.pi) - inset * 0.30
    return (x, y, z)


def make_mesh_object(name, bm, mat_names, smooth_deg=40.0, subsurf=0, mirror_x=False,
                     weld_dist=1e-4, recalc_normals=False):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld_dist)
    if recalc_normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mn in mat_names:
        me.materials.append(get_mat(mn))

    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj

    if mirror_x:
        m = obj.modifiers.new('Mirror', 'MIRROR')
        m.use_axis = (True, False, False)
        m.use_clip = True
        m.merge_threshold = 0.004
        bpy.ops.object.modifier_apply(modifier=m.name)

    if subsurf > 0:
        s = obj.modifiers.new('Subsurf', 'SUBSURF')
        s.levels = subsurf
        s.render_levels = subsurf
        bpy.ops.object.modifier_apply(modifier=s.name)

    rad = math.radians(smooth_deg)
    bm2 = bmesh.new()
    bm2.from_mesh(obj.data)
    for f in bm2.faces:
        f.smooth = True
    for e in bm2.edges:
        if len(e.link_faces) == 2:
            e.smooth = (e.calc_face_angle(0.0) < rad)
        else:
            e.smooth = False
    bm2.to_mesh(obj.data)
    bm2.free()
    obj.data.update()
    return obj


class AutoPartBuilder:
    def __init__(self, mat_names):
        self.bm = bmesh.new()
        self.mats = list(mat_names)
        self.crease_layer = self.bm.edges.layers.float.new('crease_edge')

    def mi(self, mat_name):
        if mat_name not in self.mats:
            self.mats.append(mat_name)
        return self.mats.index(mat_name)

    def add_grid(self, grid, mat_name, outward_hint=Vector((0, 0, 1)),
                 crease_rows=(), crease_cols=(), crease_val=0.85):
        mi = self.mi(mat_name)
        vgrid = [[self.bm.verts.new(p) for p in row] for row in grid]
        nr, nc = len(vgrid), len(vgrid[0])
        for r in range(nr - 1):
            for c in range(nc - 1):
                vs = [vgrid[r][c], vgrid[r][c + 1], vgrid[r + 1][c + 1], vgrid[r + 1][c]]
                e1 = vs[1].co - vs[0].co
                e2 = vs[3].co - vs[0].co
                n = e1.cross(e2)
                ctr = (vs[0].co + vs[1].co + vs[2].co + vs[3].co) * 0.25
                hint = outward_hint(ctr) if callable(outward_hint) else outward_hint
                if n.dot(hint) < 0:
                    vs = list(reversed(vs))
                try:
                    f = self.bm.faces.new(vs)
                    f.material_index = mi
                except ValueError:
                    pass
        for r in crease_rows:
            if 0 <= r < nr:
                for c in range(nc - 1):
                    e = self.bm.edges.get((vgrid[r][c], vgrid[r][c + 1]))
                    if e:
                        e[self.crease_layer] = crease_val
        for c in crease_cols:
            if 0 <= c < nc:
                for r in range(nr - 1):
                    e = self.bm.edges.get((vgrid[r][c], vgrid[r + 1][c]))
                    if e:
                        e[self.crease_layer] = crease_val
        return vgrid

    def add_loft(self, rings, mat_name, close_ends=True, close_start=None, close_end=None,
                 crease_ends=0.8, crease_idx=(), crease_val=0.75, mirror_x=False):
        if close_start is None:
            close_start = close_ends
        if close_end is None:
            close_end = close_ends
        sides = (1, -1) if mirror_x else (1,)
        mi = self.mi(mat_name)
        for sx in sides:
            tmp = bmesh.new()
            cl = tmp.edges.layers.float.new('crease_edge')
            vrings = []
            for ring in rings:
                pts = [(sx * p[0], p[1], p[2]) for p in ring]
                if sx < 0:
                    pts = list(reversed(pts))
                vrings.append([tmp.verts.new(p) for p in pts])
            n = len(vrings[0])
            for r in range(len(vrings) - 1):
                a, b = vrings[r], vrings[r + 1]
                for i in range(n):
                    j = (i + 1) % n
                    try:
                        tmp.faces.new([a[i], a[j], b[j], b[i]])
                    except ValueError:
                        pass
            if close_start:
                try: tmp.faces.new(list(reversed(vrings[0])))
                except ValueError: pass
            if close_end:
                try: tmp.faces.new(vrings[-1])
                except ValueError: pass
            if crease_ends > 0:
                if close_start:
                    for i in range(n):
                        e = tmp.edges.get((vrings[0][i], vrings[0][(i + 1) % n]))
                        if e: e[cl] = crease_ends
                if close_end:
                    for i in range(n):
                        e = tmp.edges.get((vrings[-1][i], vrings[-1][(i + 1) % n]))
                        if e: e[cl] = crease_ends
            for idx in crease_idx:
                ci = idx if sx > 0 else (n - 1 - idx)
                for r in range(len(vrings) - 1):
                    e = tmp.edges.get((vrings[r][ci], vrings[r + 1][ci]))
                    if e: e[cl] = crease_val
            bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
            self._merge_tmp(tmp, mi, cl)

    def add_box(self, x0, x1, y0, y1, z0, z1, mat_name, bevel=0.0, segs=1, mirror_x=False,
                crease=0.0, open_x0=False):
        sides = (1, -1) if mirror_x else (1,)
        mi = self.mi(mat_name)
        for sx in sides:
            ax0, ax1 = (x0, x1) if sx > 0 else (-x1, -x0)
            if ax0 > ax1: ax0, ax1 = ax1, ax0
            if y0 > y1: y0, y1 = y1, y0
            if z0 > z1: z0, z1 = z1, z0
            cx, cy, cz = 0.5 * (ax0 + ax1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
            dx, dy, dz = max(ax1 - ax0, 1e-4), max(y1 - y0, 1e-4), max(z1 - z0, 1e-4)
            tmp = bmesh.new()
            cl = tmp.edges.layers.float.new('crease_edge')
            bmesh.ops.create_cube(tmp, size=1.0)
            bmesh.ops.scale(tmp, vec=(dx, dy, dz), verts=tmp.verts)
            bmesh.ops.translate(tmp, vec=(cx, cy, cz), verts=tmp.verts)
            if open_x0:
                # Delete X=0 mirror-plane cap face BEFORE beveling so subsurf stays 100% seamless across X=0!
                del_f = [f for f in tmp.faces if all(abs(v.co.x) < 1e-4 for v in f.verts)]
                if del_f:
                    bmesh.ops.delete(tmp, geom=del_f, context='FACES_ONLY')
            if bevel > 0.0:
                b = min(bevel, dx * 0.42, dy * 0.42, dz * 0.42)
                bev_edges = [e for e in tmp.edges if not (open_x0 and all(abs(v.co.x) < 1e-4 for v in e.verts))]
                if bev_edges:
                    bmesh.ops.bevel(tmp, geom=bev_edges, offset=b, segments=segs, affect='EDGES', clamp_overlap=True)
            if crease > 0:
                for e in tmp.edges:
                    if not (open_x0 and all(abs(v.co.x) < 1e-4 for v in e.verts)):
                        e[cl] = crease
            self._merge_tmp(tmp, mi, cl)

    def add_cylinder(self, center, axis, radius, length, segs, mat_name, mirror_x=False):
        sides = (1, -1) if mirror_x else (1,)
        mi = self.mi(mat_name)
        for sx in sides:
            tmp = bmesh.new()
            cl = tmp.edges.layers.float.new('crease_edge')
            bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=segs,
                                  radius1=radius, radius2=radius, depth=length)
            ax = Vector((sx * axis[0], axis[1], axis[2])).normalized()
            q = Vector((0, 0, 1)).rotation_difference(ax)
            bmesh.ops.rotate(tmp, cent=(0, 0, 0), matrix=q.to_matrix(), verts=tmp.verts)
            bmesh.ops.translate(tmp, vec=(sx * center[0], center[1], center[2]), verts=tmp.verts)
            self._merge_tmp(tmp, mi, cl)

    def _merge_tmp(self, tmp, mi, cl):
        vmap = {v.index: self.bm.verts.new(v.co) for v in tmp.verts}
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = mi
            except ValueError:
                pass
        for e in tmp.edges:
            if e[cl] > 0:
                ne = self.bm.edges.get((vmap[e.verts[0].index], vmap[e.verts[1].index]))
                if ne:
                    ne[self.crease_layer] = e[cl]
        tmp.free()


# ---------------------------------------------------------------------------
# 1. Sculpted Main Painted Body Shell (True Proportions, Clean Quad Flow!)
# ---------------------------------------------------------------------------
def build_sculpted_body_shell():
    ab = AutoPartBuilder(['mat_body', 'mat_dark', 'mat_trim'])

    # --- A. SCULPTED 1.32m HOOD WITH PRONOUNCED CENTRAL POWER DOME & TWIN CREASES ---
    hood_y = [Y_HOOD_FRONT, -2.38, -2.14, -1.84, -1.52, -1.30, Y_COWL]
    # Denser lateral stations so the raised power dome & side fender crowns stay crisp under subsurf!
    hood_u = [0.0, 0.16, 0.30, 0.39, 0.48, 0.64, 0.82, 1.0]
    hood_grid = []
    for yi, y in enumerate(hood_y):
        t = (y - Y_HOOD_FRONT) / (Y_COWL - Y_HOOD_FRONT)
        w_half = 0.705 + 0.068 * smoothstep(t)
        z_base = 1.188 + 0.120 * (t ** 0.80)
        if yi == 0:
            z_base -= 0.020
        # Dome amplitude strongest along mid-hood, fading cleanly into nose lip and windshield cowl
        dome_env = math.sin(max(0.08, min(0.96, t)) * math.pi) ** 0.75
        row = []
        for u in hood_u:
            x = u * w_half
            y_bow = y + front_plan_bow(x, 0.118 * (1.0 - 0.62 * t))
            # Subtle crown across full hood width
            arch_cross = 0.024 * (1.0 - u * u)
            # Signature ZR2 raised performance hood bulge (5.8cm taller plateau!) + crisp outer character groove
            dome_plateau = 0.058 * (1.0 - smoothstep((u - 0.32) / 0.15)) * dome_env
            outer_fender_crown = 0.015 * math.exp(-((u - 0.78) / 0.16) ** 2) * dome_env
            edge_drop = -0.022 * (u ** 3.2)
            z = z_base + arch_cross + dome_plateau + outer_fender_crown + edge_drop
            row.append((x, y_bow, z))
        hood_grid.append(row)
    ab.add_grid(hood_grid, 'mat_body', outward_hint=Vector((0, 0, 1)),
                crease_rows=(0, len(hood_y) - 1), crease_cols=(2, 3, 4, 7), crease_val=0.78)
    # ZR2 Black Center Hood Scoop / Performance Insert sitting cleanly atop the raised hood bulge!
    scoop_y = [-2.22, -2.02, -1.72, -1.44, -1.28]
    scoop_u = [0.0, 0.12, 0.24, 0.28]
    scoop_grid = []
    for yi, y in enumerate(scoop_y):
        t = (y - Y_HOOD_FRONT) / (Y_COWL - Y_HOOD_FRONT)
        w_half = 0.705 + 0.068 * smoothstep(t)
        z_base = 1.188 + 0.120 * (t ** 0.80)
        dome_env = math.sin(max(0.08, min(0.96, t)) * math.pi) ** 0.75
        row = []
        for ui, u in enumerate(scoop_u):
            x = u * w_half
            y_bow = y + front_plan_bow(x, 0.118 * (1.0 - 0.62 * t))
            arch_cross = 0.024 * (1.0 - u * u)
            dome_plateau = 0.058 * (1.0 - smoothstep((u - 0.32) / 0.15)) * dome_env
            raise_h = 0.016 if (0 < yi < len(scoop_y) - 1 and ui < 3) else 0.002
            z = z_base + arch_cross + dome_plateau + raise_h
            row.append((x, y_bow, z))
        scoop_grid.append(row)
    ab.add_grid(scoop_grid, 'mat_dark', outward_hint=Vector((0, 0, 1)),
                crease_rows=(0, 1, 3, 4), crease_cols=(2, 3), crease_val=0.84)
    # Curved hood front nose lip curling down seamlessly to top grille brow & headlight tops
    ab.add_grid([hood_grid[0], [(p[0], p[1] + 0.012, p[2] - 0.036) for p in hood_grid[0]]],
                'mat_body', outward_hint=Vector((0, -1, 0)), crease_rows=(0, 1), crease_val=0.80)

    # --- B. CONTINUOUS SCULPTED BODY SIDE (Front Fender -> Full Crew Cab -> 5-ft Bed) ---
    # Dense Y stations around both squared-off trapezoidal wheel arches for exact contour match behind flares!
    fender_y = [-2.375, -2.28, -2.21, -2.180, -2.14, -2.06, -1.96, -1.84, -1.675, -1.51, -1.39, -1.29, -1.21, -1.170, Y_COWL]
    cab_y = [-1.00, -0.70, -0.35, Y_B_PILLAR, 0.36, 0.62, 0.80, Y_CAB_BACK]
    bed_y = [Y_BED_START, 1.075, 1.12, 1.20, 1.30, 1.42, 1.565, 1.71, 1.83, 1.93, 2.01, 2.055, 2.26, 2.44, Y_BED_END]

    def hood_outer_at_y(y):
        t = max(0.0, min(1.0, (y - (-2.40)) / (Y_COWL - (-2.40))))
        w_half = 0.705 + 0.068 * smoothstep(t)
        z_base = 1.188 + 0.120 * (t ** 0.80) - 0.022
        return w_half, z_base

    def make_side_rows(y_list):
        rows = []
        for y in y_list:
            if y < -1.92:
                t_f = (-1.92 - y) / (-1.92 - (-2.42))
                x_taper = -0.068 * (t_f ** 1.75)
            elif y > 2.04:
                t_r = (y - 2.04) / (Y_BED_END - 2.04)
                x_taper = -0.044 * (t_r ** 1.8)
            else:
                x_taper = 0.0

            haunch = (0.026 * math.exp(-((y - Y_FRONT_AXLE) / 0.42) ** 2) +
                      0.028 * math.exp(-((y - Y_REAR_AXLE) / 0.44) ** 2))

            if y < Y_COWL:
                x_top, z_top = hood_outer_at_y(y)
                if y < -2.34:
                    z_top -= 0.012
            elif y <= Y_CAB_BACK:
                z_top = belt_z_at(y)
                x_top = cab_side_x(y, 0.0)
            else:
                z_top = Z_BED_TOP
                x_top = 0.842 + x_taper * 0.65

            zf_arch = arch_cutout_z(y, Y_FRONT_AXLE, FRONT_ARCH_R_Y, FRONT_ARCH_TOP, Z_SILL)
            zr_arch = arch_cutout_z(y, Y_REAR_AXLE, REAR_ARCH_R_Y, REAR_ARCH_TOP, Z_SILL + 0.020)
            z_arch_raw = max(zf_arch, zr_arch)
            # Tuck painted fender lip slightly below flare arch curve so flare overlaps painted metal seamlessly!
            z_bot = max(Z_SILL, z_arch_raw - (0.018 if z_arch_raw > Z_SILL + 0.04 else 0.0))
            if y < -2.19:
                # Front fender corner meets front fascia smoothly right behind outer headlight bezel (0 dark notches!)
                z_bot = max(z_bot, 1.005 - 0.008 * ((y - (-2.375)) / 0.185))
            elif y > 2.06:
                z_bot = max(z_bot, 0.545 + 0.055 * ((y - 2.06) / (Y_BED_END - 2.06)))

            # Sculpted Colorado side profile: tucked painted rocker -> crisp lower door scallop -> shoulder crease!
            x_mid = 0.888 + haunch + x_taper
            x_shld = 0.878 + haunch * 0.85 + x_taper
            x_bot = body_outer_x_at(y, z_bot)

            # Subtle Colorado lower door character crease kicks gently upward toward rear wheel arch!
            lower_crease_frac = 0.25 + (0.045 * smoothstep((y - 0.0) / 1.05) if (-1.15 < y < 1.15) else 0.0)

            if z_bot > 0.80:
                p0 = (x_mid + 0.004, y, z_bot)
                p1 = (x_mid + 0.007, y, z_bot + 0.34 * (z_top - z_bot))
                p2 = (x_shld,        y, z_bot + 0.68 * (z_top - z_bot))
                p3 = (x_top,         y, z_top)
            else:
                p0 = (x_bot,          y, z_bot)
                p1 = (x_mid + 0.004,  y, z_bot + lower_crease_frac * (z_top - z_bot))
                p2 = (x_shld + 0.010, y, z_bot + 0.70 * (z_top - z_bot))
                p3 = (x_top,          y, z_top)
            rows.append([p0, p1, p2, p3])
        return rows

    cab_rows = make_side_rows(fender_y + cab_y)
    bed_rows = make_side_rows(bed_y)
    ab.add_grid(cab_rows, 'mat_body', outward_hint=Vector((1.0, 0.0, 0.22)),
                crease_rows=(0, len(cab_rows) - 1), crease_cols=(0, 1, 2, 3), crease_val=0.72)
    ab.add_grid(bed_rows, 'mat_body', outward_hint=Vector((1.0, 0.0, 0.22)),
                crease_rows=(0, len(bed_rows) - 1), crease_cols=(0, 1, 2, 3), crease_val=0.74)

    # Clean front fender return lip wrapping tightly around headlight outer housing (ZERO dark notches!)
    ab.add_grid([cab_rows[0], [(p[0] - 0.075, p[1] + 0.025, p[2]) for p in cab_rows[0]]],
                'mat_body', outward_hint=Vector((0.25, -1.0, 0.0)), crease_rows=(0,), crease_val=0.82)
    # Cab-to-bed vertical returns (sealed cab/bed gap)
    ab.add_grid([cab_rows[-1], [(p[0] - 0.14, p[1], p[2]) for p in cab_rows[-1]]],
                'mat_body', outward_hint=Vector((0, 1, 0)), crease_rows=(0,), crease_val=0.85)
    ab.add_grid([bed_rows[0], [(p[0] - 0.14, p[1], p[2]) for p in bed_rows[0]]],
                'mat_body', outward_hint=Vector((0, -1, 0)), crease_rows=(0,), crease_val=0.85)
    # Clean rear bed corner vertical wraparound return into sculpted taillights
    ab.add_grid([bed_rows[-1], [(p[0] - 0.11, p[1] + 0.012, p[2]) for p in bed_rows[-1]]],
                'mat_body', outward_hint=Vector((0.2, 1.0, 0.0)), crease_rows=(0,), crease_val=0.82)

    # --- C. UNIFIED CURVED ROOF, WINDSHIELD HEADER BROW, A-PILLARS, CANT RAILS & SLIM C-PILLARS ---
    roof_y = [Y_WS_TOP + 0.042, -0.06, 0.38, Y_ROOF_REAR, Y_CAB_BACK - 0.012]
    roof_u = [0.0, 0.36, 0.72, 1.0]
    roof_grid = []
    for yi, y in enumerate(roof_y):
        w_roof = roof_half_width_at(y)
        row = []
        for u in roof_u:
            x = u * w_roof
            y_c = y + (0.044 * (u ** 2) if yi == 0 else (0.014 * (u ** 2) if yi == 1 else 0.0))
            z = roof_z_at(y, x)
            row.append((x, y_c, z))
        roof_grid.append(row)
    ab.add_grid(roof_grid, 'mat_body', outward_hint=Vector((0, 0, 1)),
                crease_rows=(0, len(roof_y) - 1), crease_cols=(3,), crease_val=0.70)

    # Painted curved front roof header brow curving smoothly down to top of windshield
    brow_u = [0.0, 0.36, 0.72, 1.0]
    brow_top = roof_grid[0]
    brow_mid = []
    brow_bot = []
    for idx_u, u in enumerate(brow_u):
        tx, ty, tz = brow_top[idx_u]
        px, py, pz = windshield_pt(u, 1.0, inset=-0.004)
        brow_mid.append((0.55 * tx + 0.45 * px, 0.50 * ty + 0.50 * py - 0.008, 0.52 * tz + 0.48 * pz))
        brow_bot.append((px + 0.010 * u, py + 0.010, pz - 0.004))
    ab.add_grid([brow_bot, brow_mid, brow_top], 'mat_body', outward_hint=Vector((0, -0.8, 0.6)),
                crease_rows=(0, 2), crease_val=0.74)

    # Flush curved cab rear header & surround with smooth intermediate stations (eliminates corner shading facets!)
    back_top = roof_grid[-1]
    back_bot = [(p[0], Y_CAB_BACK - 0.008, 1.775) for p in back_top]
    ab.add_grid([back_bot, back_top], 'mat_body', outward_hint=Vector((0, 1, 0)),
                crease_rows=(0, 1), crease_val=0.76)
    ab.add_grid([
        [(0.0, Y_CAB_BACK - 0.008, 0.82), (0.38, Y_CAB_BACK - 0.008, 0.82), (0.81, Y_CAB_BACK - 0.008, 0.82)],
        [(0.0, Y_CAB_BACK - 0.008, 1.355), (0.38, Y_CAB_BACK - 0.008, 1.355), (0.81, Y_CAB_BACK - 0.008, 1.355)],
    ], 'mat_body', outward_hint=Vector((0, 1, 0)), crease_rows=(0, 1), crease_val=0.76)
    # Smooth multi-row cab back outer surround matching cab_side_x tumblehome cleanly!
    rear_surr = []
    for vi in range(4):
        v = vi / 3.0
        z_s = 1.345 + (1.785 - 1.345) * v
        x_out = cab_side_x(Y_CAB_BACK - 0.012, v) - 0.008
        rear_surr.append([(0.535, Y_CAB_BACK - 0.008, z_s), (0.5 * (0.535 + x_out), Y_CAB_BACK - 0.008, z_s), (x_out, Y_CAB_BACK - 0.010, z_s)])
    ab.add_grid(rear_surr, 'mat_body', outward_hint=Vector((0.05, 1.0, 0.0)),
                crease_rows=(0, 3), crease_cols=(0, 2), crease_val=0.76)

    # Sculpted Sleek Painted A-Pillar seamlessly joining cowl -> windshield -> roof corner & cant rail
    r0_x, r0_y, r0_z = roof_grid[0][-1]
    ap_rings = []
    for t in (0.0, 0.33, 0.67, 1.0):
        px, py, pz = windshield_pt(1.0, t, inset=-0.004)
        x_side = cab_side_x(py + 0.04, t)
        z_side = cab_side_z(py + 0.04, t)
        x_of = (px + 0.064) * (1.0 - t) + r0_x * t
        y_of = (py + 0.008) * (1.0 - t) + r0_y * t
        z_of = (pz - 0.006) * (1.0 - t) + r0_z * t
        x_ob = (x_side - 0.004) * (1.0 - t) + (r0_x + 0.010) * t
        y_ob = (py + 0.072) * (1.0 - t) + (r0_y + 0.052) * t
        z_ob = (z_side - 0.010) * (1.0 - t) + (r0_z - 0.008) * t
        ap_rings.append([
            (px - 0.008, py + 0.004 * t, pz + 0.002 * (1.0 - t)),
            (x_of,       y_of,           z_of),
            (x_ob,       y_ob,           z_ob),
            (px - 0.018, y_ob - 0.006,   pz - 0.014),
        ])
    ab.add_loft(ap_rings, 'mat_body', close_ends=True, crease_ends=0.80, crease_idx=(0, 1, 2), crease_val=0.70)

    # Sculpted Side Roof Cant Rail (seamlessly bridges roof edge & A-pillar top to side window upper rubber seal)
    cant_rings = []
    for yi in range(len(roof_y)):
        p_out = roof_grid[yi][-1]
        p_in = roof_grid[yi][-2]
        x_bump = 0.010 if yi == 0 else 0.014
        cant_rings.append([
            (p_in[0] + 0.03,    p_in[1],  p_out[2] + 0.002),
            (p_out[0] + x_bump, p_out[1], p_out[2] - 0.006),
            (p_out[0] + 0.024,  p_out[1], p_out[2] - 0.044),
            (p_in[0] + 0.03,    p_in[1],  p_out[2] - 0.050),
        ])
    ab.add_loft(cant_rings, 'mat_body', close_ends=True, crease_ends=0.75, crease_idx=(1, 2), crease_val=0.68)

    # Slimmer, Crisper Swept C-Pillar (13-14cm authentic Colorado Trail Boss width!)
    cp_rings = []
    for v in (0.0, 0.33, 0.67, 1.0):
        # Gentle rounded upper-rear window corner & crisp 13.5cm C-pillar width
        y_f = 0.822 - 0.022 * v - 0.012 * (v ** 3)
        y_b = Y_CAB_BACK - 0.012 * v
        xf = cab_side_x(y_f, v)
        zf = cab_side_z(y_f, v)
        cp_rings.append([
            (xf - 0.12,  y_f, zf),
            (xf,         y_f, zf),
            (xf - 0.010, y_b, zf),
            (xf - 0.12,  y_b, zf),
        ])
    ab.add_loft(cp_rings, 'mat_body', close_ends=True, crease_ends=0.82, crease_idx=(1, 2), crease_val=0.72)

    # --- D. SCULPTED TAILGATE WITH RECESSED HORIZONTAL STAMPING CHANNEL & UPPER SPOILER LIP ---
    # Built as a continuous open-at-X=0 grid so mirror + subsurf has ZERO vertical center seam!
    tg_x = [0.0, 0.22, 0.44, 0.60, 0.66, 0.755, 0.785]
    # Vertical stations: bottom -> lower crease -> stamping channel bottom/inner/top -> handle band -> spoiler lip!
    tg_z_specs = [
        (0.680,  0.016, 0.000),  # 0: bottom edge above bumper
        (0.750,  0.026, 0.000),  # 1: crisp lower tailgate bevel step
        (0.915,  0.032, 0.000),  # 2: lower outer face below stamped channel
        (0.942,  0.032, -0.018), # 3: recessed CHEVROLET stamping channel bottom wall
        (1.095,  0.030, -0.018), # 4: recessed CHEVROLET stamping channel top wall
        (1.125,  0.028, 0.000),  # 5: crisp shoulder crease above stamping channel
        (1.245,  0.026, 0.000),  # 6: handle / camera upper panel
        (1.300,  0.044, 0.000),  # 7: signature Colorado overhanging upper tailgate spoiler lip!
        (1.340,  0.036, 0.000),  # 8: top edge meeting black tailgate spoiler cap
    ]
    tg_grid = []
    for z, y_prof, chan_recess in tg_z_specs:
        row = []
        for x in tg_x:
            y_curve = Y_BED_END + y_prof - 0.020 * ((x / 0.785) ** 2.2)
            # Crisp recessed horizontal stamping channel spanning across X = 0 .. 0.62m!
            if chan_recess < 0.0 and x <= 0.62:
                y_curve += chan_recess * (1.0 - smoothstep((x - 0.58) / 0.06))
            row.append((x, y_curve, z))
        tg_grid.append(row)
    ab.add_grid(tg_grid, 'mat_body', outward_hint=Vector((0, 1, 0)),
                crease_rows=(0, 1, 2, 3, 4, 5, 7, 8), crease_cols=(4, 6), crease_val=0.82)

    return make_mesh_object('body_shell', ab.bm, ab.mats, smooth_deg=38.0, subsurf=1, mirror_x=True, recalc_normals=False)


# ---------------------------------------------------------------------------
# 2. Wraparound Matte-Black Trail Boss Front Fascia, Squared Flares & Rear Step Bumper
# ---------------------------------------------------------------------------
def build_front_fascia_and_trim():
    ab = AutoPartBuilder(['mat_trim', 'mat_dark', 'mat_metal', 'mat_tow_red', 'mat_body'])

    # Shifted forward to Y_NOSE = -2.592 (true scaled front overhang = 0.92m!) & chiseled Trail Boss plan curve
    fascia_cols = [
        (0.00,  -2.586),
        (0.26,  -2.576),
        (0.47,  -2.548),
        (0.61,  -2.512),
        (0.73,  -2.452),
        (0.835, -2.378),
        (0.880, -2.308),
        (0.892, -2.270),
    ]

    def fascia_hint(c):
        return Vector((max(0.0, c.x - 0.35) * 1.6, -1.0, 0.0)).normalized()

    # High-clearance ZR2 cut-away front bumper bar (38.3 deg approach angle: outer corners sweep sharply upward!)
    bumper_rows = []
    for z, dy in [(0.525, 0.044), (0.590, 0.008), (0.680, -0.010), (0.768, 0.004), (0.805, 0.030)]:
        row = []
        for x, yb in fascia_cols:
            # Aggressive ZR2 high-clearance cut-away exposing front tires for 38.3 deg approach angle
            z_lift = 0.135 * smoothstep((x - 0.44) / 0.40) if z < 0.70 else 0.0
            row.append((x, yb + dy + 0.007, z + z_lift))
        bumper_rows.append(row)
    ab.add_grid(bumper_rows, 'mat_trim', outward_hint=fascia_hint,
                crease_rows=(0, 2, 3), crease_cols=(7,), crease_val=0.78)

    # Outer matte-black fascia cheeks (chiseled sculpt pocket for louvered air curtains!)
    cheek_cols = fascia_cols[2:]
    cheek_rows = []
    for z, dy in [(0.762, 0.000), (0.815, 0.006), (0.910, 0.012), (1.018, 0.016), (1.046, 0.044)]:
        row = []
        for ci, (x, yb) in enumerate(cheek_cols):
            recess = 0.030 if (ci in (1, 2) and 0.80 <= z <= 0.93) else 0.0
            row.append((x, yb + dy + recess, z))
        cheek_rows.append(row)
    ab.add_grid(cheek_rows, 'mat_trim', outward_hint=fascia_hint,
                crease_rows=(0, 3, 4), crease_cols=(0, len(cheek_cols) - 1), crease_val=0.78)

    # Chunky Horizontal Matte-Black Center Grille Bar (open at X=0 -> ZERO center subsurf pinch!)
    bar_rings = []
    for x, yb in fascia_cols[:5]:
        z_lo = 0.992 + 0.008 * (x / 0.73)
        z_hi = 1.072 + 0.006 * (x / 0.73)
        bar_rings.append([
            (x, yb + 0.075, z_lo),
            (x, yb + 0.002, z_lo + 0.008),
            (x, yb - 0.006, 0.5 * (z_lo + z_hi)),
            (x, yb + 0.004, z_hi - 0.008),
            (x, yb + 0.075, z_hi),
        ])
    ab.add_loft(bar_rings, 'mat_trim', close_start=False, close_end=True, crease_ends=0.8, crease_idx=(1, 2, 3), crease_val=0.72)

    # Upper narrow matte-black brow bar right below curved hood lip (open at X=0!)
    brow_rings = []
    for x, yb in fascia_cols[:4]:
        brow_rings.append([
            (x, yb + 0.075, 1.124),
            (x, yb + 0.016, 1.128),
            (x, yb + 0.020, 1.158),
            (x, yb + 0.080, 1.156),
        ])
    ab.add_loft(brow_rings, 'mat_trim', close_start=False, close_end=True, crease_ends=0.8, crease_idx=(1, 2), crease_val=0.72)

    # Exposed ZR2 Heavy-Duty Aluminum Front Skid Plate (sweeping cleanly back under front crossmember, 38.3 deg approach!)
    skid_cols = [(0.00, -2.592), (0.20, -2.586), (0.38, -2.566), (0.47, -2.544)]
    skid_rows = []
    for z, dy in [(0.455, 0.340), (0.495, 0.145), (0.555, 0.032), (0.635, -0.004), (0.692, 0.018)]:
        row = [(x * (0.88 if z > 0.63 else 0.94 if z < 0.50 else 1.0), yb + dy, z) for x, yb in skid_cols]
        skid_rows.append(row)
    ab.add_grid(skid_rows, 'mat_metal', outward_hint=Vector((0, -0.7, -0.7)),
                crease_rows=(0, 1, 2, 3, 4), crease_cols=(3,), crease_val=0.86)
    # Recessed under-skid dark splash shield backing (high-clearance, no low plastic air dam!)
    dam_rows = []
    for z, dy in [(0.485, 0.155), (0.545, 0.055)]:
        row = [(x, yb + dy, z + (0.095 * smoothstep((x - 0.44) / 0.40))) for x, yb in fascia_cols[:6]]
        dam_rows.append(row)
    ab.add_grid(dam_rows, 'mat_dark', outward_hint=fascia_hint, crease_rows=(0, 1), crease_val=0.76)

    # Deep matte-black radiator backing & 3D horizontal Trail Boss grille mesh bars (open at X=0!)
    back_rows = [[(x, yb + 0.088, z) for x, yb in fascia_cols[:5]] for z in (0.76, 0.92, 1.07, 1.16)]
    ab.add_grid(back_rows, 'mat_dark', outward_hint=Vector((0, -1, 0)))

    for gz in (0.828, 0.898, 0.960):
        slat_rings = []
        for x, yb in fascia_cols[:4]:
            slat_rings.append([
                (x, yb + 0.080, gz - 0.015),
                (x, yb + 0.028, gz - 0.011),
                (x, yb + 0.028, gz + 0.011),
                (x, yb + 0.080, gz + 0.015),
            ])
        ab.add_loft(slat_rings, 'mat_dark', close_start=False, close_end=True, crease_ends=0.9, crease_val=0.85)
    ab.add_box(0.435, 0.482, -2.545, -2.475, 0.778, 0.992, 'mat_dark', bevel=0.008, crease=0.72)

    # Flush recessed louvered outer air-curtain intake vents
    vent_rings = []
    for x, yb in [(0.595, -2.515), (0.665, -2.485), (0.735, -2.445)]:
        vent_rings.append([
            (x, yb + 0.054, 0.788),
            (x, yb + 0.014, 0.798),
            (x, yb + 0.018, 0.930),
            (x, yb + 0.058, 0.938),
        ])
    ab.add_loft(vent_rings, 'mat_dark', close_ends=True, crease_ends=0.85, crease_val=0.80)
    for lz in (0.822, 0.862, 0.900):
        blade_rings = []
        for x, yb in [(0.605, -2.512), (0.665, -2.482), (0.725, -2.448)]:
            blade_rings.append([
                (x, yb + 0.044, lz - 0.009),
                (x, yb + 0.008, lz - 0.007),
                (x, yb + 0.008, lz + 0.007),
                (x, yb + 0.044, lz + 0.009),
            ])
        ab.add_loft(blade_rings, 'mat_trim', close_ends=True, crease_ends=0.80, crease_val=0.80)

    # --- SQUARED-OFF CHEVY TRAIL BOSS TRAPEZOIDAL MATTE-BLACK FENDER FLARES ---
    # Samples the EXACT arch_height_norm(u) curve with clustered stations at the squared shoulder corners
    # so the flare lip has uniform width, crisp Chevy flat-top trapezoidal profile, and 0 light gaps!
    def add_squared_flare(y_c, r_y, z_top, z_sill, flare_protrude=0.056, w_face=0.086, z_front_lift=0.0):
        # Non-uniform u in [-1..+1]: dense around squared corners (|u| ~ 0.55..0.98)
        u_vals = [
            -1.00, -0.97, -0.92, -0.85, -0.76, -0.66, -0.54, -0.36, -0.18,
             0.00,
             0.18,  0.36,  0.54,  0.66,  0.76,  0.85,  0.92,  0.97,  1.00
        ]
        # Compute inner arch curve points first so outward normals are exact along the trapezoid!
        pts_in = []
        for u in u_vals:
            yi = y_c + u * r_y
            front_blend = smoothstep((-u - 0.65) / 0.35) if z_front_lift > 0.0 else 0.0
            zb = z_sill + z_front_lift * front_blend
            zi = zb + (z_top - zb) * arch_height_norm(u)
            pts_in.append((yi, zi, u))

        rings = []
        n_st = len(pts_in)
        for i, (yi, zi, u) in enumerate(pts_in):
            # Tangent along arch from front (-Y) to rear (+Y) -> outward normal is (-dz, +dy)
            y_prev, z_prev, _ = pts_in[max(0, i - 1)]
            y_next, z_next, _ = pts_in[min(n_st - 1, i + 1)]
            ty, tz = y_next - y_prev, z_next - z_prev
            ln = math.hypot(ty, tz) or 1.0
            ny, nz = -tz / ln, ty / ln
            if i == 0:
                ny, nz = -1.0, 0.0
            elif i == n_st - 1:
                ny, nz = 1.0, 0.0

            yo = yi + ny * w_face
            zo = zi + nz * w_face * 0.96
            xb_o = body_outer_x_at(yo, zo)
            xb_i = body_outer_x_at(yi, zi)
            # Even Trail Boss wide-stance protrusion along top & shoulders, tapering cleanly into rocker/bumper tips
            tip_taper = 0.70 + 0.30 * math.sqrt(max(0.0, 1.0 - (u ** 4)))
            xf = max(xb_o, xb_i) + flare_protrude * tip_taper
            x_in = min(xb_o, xb_i) - 0.115  # deeply embedded behind painted fender -> 0% light leak!
            rings.append([
                (x_in,         yo, zo),          # deep inner flange sealed behind fender
                (xb_o - 0.008, yo, zo + 0.002),  # tucked 8mm INTO painted fender skin (zero gap/shelf!)
                (xf - 0.012,   yo, zo - 0.006),  # crisp top shoulder of squared Trail Boss flare
                (xf,           yi, zi + 0.014),  # bold flat-faced matte-black outer lip
                (xf - 0.020,   yi, zi),          # under-lip return meeting wheel-well liner
                (x_in,         yi, zi),          # inner lip sealing directly onto wheel-well liner
            ])
        ab.add_loft(rings, 'mat_trim', close_ends=True, crease_ends=0.86, crease_idx=(1, 2, 3, 4), crease_val=0.72)

    # Wide aggressive ZR2 squared fender flares
    add_squared_flare(Y_FRONT_AXLE, FRONT_ARCH_R_Y, FRONT_ARCH_TOP, Z_SILL, flare_protrude=0.060, w_face=0.090, z_front_lift=0.115)
    add_squared_flare(Y_REAR_AXLE,  REAR_ARCH_R_Y,  REAR_ARCH_TOP,  Z_SILL + 0.020, flare_protrude=0.060, w_face=0.090)

    # Functional ZR2 Heavy-Duty Steel Rocker Protectors / Rock Sliders along cab sills (24.6 deg breakover!)
    y_sl0 = Y_FRONT_AXLE + FRONT_ARCH_R_Y + 0.06
    y_sl1 = Y_REAR_AXLE - REAR_ARCH_R_Y - 0.06
    # Main boxed steel rocker rail tucked tight under cab sill
    ab.add_box(0.75, 0.855, y_sl0, y_sl1, Z_SILL - 0.018, Z_SILL + 0.032, 'mat_dark', bevel=0.008, crease=0.80)
    # Outer tubular rub rail kick-out bar protecting lower doors from boulders
    ab.add_cylinder((0.868, 0.5 * (y_sl0 + y_sl1), Z_SILL + 0.008), (0, 1, 0), 0.022, (y_sl1 - y_sl0) - 0.08, 12, 'mat_trim')
    # Frame-to-slider steel mounting outrigger brackets
    for sy_b in (-0.92, -0.18, 0.62):
        ab.add_box(0.38, 0.84, sy_b - 0.032, sy_b + 0.032, Z_SILL - 0.012, Z_SILL + 0.020, 'mat_dark', bevel=0.004)
    # Cowl grille trim & subtle roof ditch moldings (open at X=0 on cowl!)
    ab.add_box(0.0, 0.73, Y_COWL - 0.055, Y_COWL + 0.055, Z_BELT - 0.010, Z_BELT + 0.042, 'mat_dark', bevel=0.006, open_x0=True)
    ab.add_box(0.535, 0.568, Y_WS_TOP + 0.08, Y_ROOF_REAR - 0.04, Z_ROOF_CROWN - 0.042, Z_ROOF_CROWN - 0.020, 'mat_dark')

    # --- SQUARED TRAIL BOSS DOOR-MOUNTED SIDE MIRRORS (scaled width w/ mirrors = 2.09m!) ---
    # Black triangular sail mount flush on front door belt corner + stout horizontal arm
    sail_rings = [
        [(0.820, -1.06, Z_BELT - 0.01), (0.858, -1.06, Z_BELT - 0.01), (0.858, -0.92, Z_BELT - 0.01), (0.820, -0.92, Z_BELT - 0.01)],
        [(0.835, -1.03, Z_BELT + 0.08), (0.862, -1.03, Z_BELT + 0.08), (0.862, -0.95, Z_BELT + 0.08), (0.835, -0.95, Z_BELT + 0.08)],
    ]
    ab.add_loft(sail_rings, 'mat_dark', close_ends=True)
    arm_rings = [
        [(0.840, -1.015, Z_BELT + 0.005), (0.840, -0.955, Z_BELT + 0.005), (0.840, -0.955, Z_BELT + 0.055), (0.840, -1.015, Z_BELT + 0.055)],
        [(0.915, -1.010, Z_BELT + 0.025), (0.915, -0.950, Z_BELT + 0.025), (0.915, -0.950, Z_BELT + 0.075), (0.915, -1.010, Z_BELT + 0.075)],
    ]
    ab.add_loft(arm_rings, 'mat_dark', close_ends=True)
    # Sleek, squared-off matte-black Trail Boss truck mirror head (X = 0.895..1.045 -> total width 2.090m!)
    # Mirror glass pane is built crisp & non-subsurfed inside body_details so it never rounds into a blob!
    mir_rings = [
        [(0.895, -1.030, Z_BELT + 0.025), (0.895, -0.948, Z_BELT + 0.025), (0.895, -0.942, Z_BELT + 0.148), (0.895, -1.018, Z_BELT + 0.148)],
        [(0.985, -1.046, Z_BELT + 0.020), (0.985, -0.950, Z_BELT + 0.020), (0.985, -0.944, Z_BELT + 0.156), (0.985, -1.032, Z_BELT + 0.156)],
        [(1.045, -1.022, Z_BELT + 0.030), (1.045, -0.956, Z_BELT + 0.030), (1.045, -0.952, Z_BELT + 0.144), (1.045, -1.010, Z_BELT + 0.144)],
    ]
    ab.add_loft(mir_rings, 'mat_trim', close_ends=True, crease_ends=0.68, crease_idx=(0, 1, 2, 3), crease_val=0.65)

    # Matte-Black Trail Boss Door Handles (aligned to Crew Cab front & rear doors!)
    for hy in (-0.24, 0.58):
        ab.add_box(0.865, 0.908, hy - 0.078, hy + 0.078, 1.115, 1.150, 'mat_trim', bevel=0.008, crease=0.7)

    # Bed rail caps + seamless overhanging upper tailgate spoiler cap (open_x0=True -> ZERO center seam!)
    ab.add_box(0.74, 0.870, Y_BED_START - 0.005, Y_BED_END + 0.012, Z_BED_TOP - 0.010, Z_BED_TOP + 0.026, 'mat_trim', bevel=0.008, crease=0.75)
    ab.add_box(0.0,  0.780, Y_BED_END - 0.050, Y_BED_END + 0.048, Z_BED_TOP - 0.010, Z_BED_TOP + 0.028, 'mat_trim', bevel=0.008, crease=0.75, open_x0=True)

    # --- MATTE-BLACK WRAPAROUND REAR STEP BUMPER (ZERO X=0 PINCH!) ---
    # Deep trapezoidal license plate recess in center + sculpted Chevy CornerStep pockets + outer end wraps!
    # Built as one continuous open-at-X=0 sculpted loft/grid with crisp angular bumper bevels!
    rb_cols = [
        # (x, y_front_face, y_plate_recess, is_step_pocket)
        (0.000, Y_REAR_BUMP,        -0.044, False),  # 0: center of trapezoidal license plate recess
        (0.175, Y_REAR_BUMP,        -0.044, False),  # 1: inner edge of license plate recess
        (0.245, Y_REAR_BUMP,         0.000, False),  # 2: angled trapezoid side cheek rising to main beam
        (0.515, Y_REAR_BUMP - 0.004, 0.000, False),  # 3: outer end of main center step beam
        (0.545, Y_REAR_BUMP - 0.012, 0.000, True),   # 4: inner wall of CornerStep pocket
        (0.765, Y_REAR_BUMP - 0.022, 0.000, True),   # 5: outer wall of CornerStep pocket
        (0.805, Y_REAR_BUMP - 0.028, 0.000, False),  # 6: outer wrap corner pillar inner face
        (0.878, Y_REAR_BUMP - 0.052, 0.000, False),  # 7: rear bumper outer corner wrap
        (0.885, Y_BED_END - 0.055,   0.000, False),  # 8: forward wrap tucking flush beneath rear bedside!
    ]

    # High-clearance ZR2 cut-away lower rear bumper skirt (25.1 deg departure angle!)
    rb_lower_rows = []
    for z, dy in [(0.568, -0.028), (0.584, -0.004), (0.608, 0.000)]:
        row = []
        for x, yb, rec, is_step in rb_cols:
            # High-clearance departure taper upward at outer corners
            z_off = 0.032 * smoothstep((x - 0.56) / 0.30) if z < 0.59 else 0.0
            row.append((x, yb + dy, z + z_off))
        rb_lower_rows.append(row)
    ab.add_grid(rb_lower_rows, 'mat_trim', outward_hint=lambda c: Vector((max(0.0, c.x - 0.65) * 1.5, 1.0, 0.0)).normalized(),
                crease_rows=(0, 1, 2), crease_cols=(2, 3, 6, 7, 8), crease_val=0.80)

    # Upper center bumper face with deep sculpted trapezoidal license plate recess (X = 0..0.535, Z = 0.592..0.722)
    rb_center_rows = []
    for z, dy_base, apply_rec in [
        (0.592,  0.000, True),   # joins lower beam seamlessly
        (0.610,  0.000, True),   # bottom of plate recess
        (0.692, -0.004, True),   # top of plate recess
        (0.710,  0.002, False),  # overhanging plate-lamp brow lip!
        (0.724, -0.010, False),  # top step surface edge
        (0.722, -0.105, False),  # top step surface meeting tailgate bottom
    ]:
        row = []
        for x, yb, rec, _ in rb_cols[:4]:
            r_off = rec if apply_rec else 0.0
            row.append((x, yb + dy_base + r_off, z))
        rb_center_rows.append(row)
    ab.add_grid(rb_center_rows, 'mat_trim', outward_hint=Vector((0, 1, 0.2)),
                crease_rows=(0, 1, 2, 3, 4, 5), crease_cols=(1, 2, 3), crease_val=0.82)
    # Cap outer end of center bumper beam (inner wall of CornerStep pocket at X=0.515)
    ab.add_grid([
        [(0.515, Y_REAR_BUMP - 0.004, 0.592), (0.515, Y_BED_END - 0.02, 0.592)],
        [(0.515, Y_REAR_BUMP - 0.006, 0.722), (0.515, Y_BED_END - 0.02, 0.722)],
    ], 'mat_trim', outward_hint=Vector((1, 0, 0)), crease_rows=(0, 1), crease_val=0.84)

    # Recessed Chevy CornerStep Pocket floor & back wall (X = 0.515..0.805, deep recessed foot step!)
    ab.add_grid([
        [(0.515, Y_REAR_BUMP - 0.014, 0.588), (0.805, Y_REAR_BUMP - 0.028, 0.588)],
        [(0.515, Y_BED_END - 0.035,   0.588), (0.805, Y_BED_END - 0.035,   0.588)],
    ], 'mat_dark', outward_hint=Vector((0, 0, 1)), crease_rows=(0, 1), crease_val=0.84)
    ab.add_grid([
        [(0.515, Y_BED_END - 0.035, 0.588), (0.805, Y_BED_END - 0.035, 0.588)],
        [(0.515, Y_BED_END - 0.035, 0.722), (0.805, Y_BED_END - 0.035, 0.722)],
    ], 'mat_dark', outward_hint=Vector((0, 1, 0)), crease_rows=(0, 1), crease_val=0.84)
    # Crisp slim top lip framing top of CornerStep pocket (gives authentic deep recessed step opening!)
    ab.add_box(0.515, 0.815, Y_BED_END - 0.028, Y_REAR_BUMP - 0.024, 0.708, 0.728, 'mat_trim', bevel=0.004, crease=0.84)

    # Outer CornerStep wraparound end-cap pillar (X = 0.805..0.885, wrapping seamlessly into rear bedside!)
    rb_end_rows = []
    for z, dy in [(0.592, 0.0), (0.715, -0.006), (0.736, -0.016)]:
        row = [(x, yb + dy, z) for x, yb, _, _ in rb_cols[6:]]
        rb_end_rows.append(row)
    ab.add_grid(rb_end_rows, 'mat_trim', outward_hint=lambda c: Vector((1.0, 0.6, 0.0)).normalized(),
                crease_rows=(0, 1, 2), crease_cols=(0, 1, 2), crease_val=0.82)
    ab.add_grid([
        [(0.805, Y_REAR_BUMP - 0.028, 0.592), (0.805, Y_BED_END - 0.020, 0.592)],
        [(0.805, Y_REAR_BUMP - 0.034, 0.724), (0.805, Y_BED_END - 0.020, 0.724)],
    ], 'mat_trim', outward_hint=Vector((-1, 0, 0)), crease_rows=(0, 1), crease_val=0.84)

    return make_mesh_object('body_fascia_trim', ab.bm, ab.mats, smooth_deg=38.0, subsurf=1, mirror_x=True, recalc_normals=False)


# ---------------------------------------------------------------------------
# Helper: Crisp 3D Body-Color Stamped CHEVROLET Lettering on Tailgate
# (Rear view looking from +Y toward -Y: +X is LEFT (driver), -X is RIGHT (passenger)!)
# ---------------------------------------------------------------------------
def add_stamped_chevrolet_letters(ab, y_face, z_bot, z_top):
    """
    Build clean low-poly body-colored 3D stamped 'C H E V R O L E T' relief inside the
    recessed horizontal tailgate channel. Local u=0 is left (+X), u=1 is right (-X).
    """
    word = "CHEVROLET"
    t_strk = 0.19  # normalized stroke thickness
    # Normalized segments (u0, v0, u1, v1) in [0, 1]^2 for each character
    GLYPHS = {
        'C': [(0, 0, t_strk, 1), (0, 1 - t_strk, 1, 1), (0, 0, 1, t_strk)],
        'H': [(0, 0, t_strk, 1), (1 - t_strk, 0, 1, 1), (0, 0.5 - t_strk * 0.45, 1, 0.5 + t_strk * 0.45)],
        'E': [(0, 0, t_strk, 1), (0, 1 - t_strk, 1, 1), (0, 0.5 - t_strk * 0.45, 0.88, 0.5 + t_strk * 0.45), (0, 0, 1, t_strk)],
        'O': [(0, 0, t_strk, 1), (1 - t_strk, 0, 1, 1), (0, 1 - t_strk, 1, 1), (0, 0, 1, t_strk)],
        'L': [(0, 0, t_strk, 1), (0, 0, 1, t_strk)],
        'T': [(0, 1 - t_strk, 1, 1), (0.5 - t_strk * 0.5, 0, 0.5 + t_strk * 0.5, 1)],
    }
    h = z_top - z_bot
    w_char = 0.084
    pitch = 0.122
    x_start = +0.5 * (len(word) - 1) * pitch  # +X (left) -> -X (right)
    depth = 0.010

    def add_diag_bar(x_a, z_a, x_b, z_b, thick, y0, y1):
        dv = Vector((x_b - x_a, 0.0, z_b - z_a))
        ln = dv.length or 1e-4
        nx, nz = -dv.z / ln * (thick * 0.5), dv.x / ln * (thick * 0.5)
        r0 = [(x_a + nx, y0, z_a + nz), (x_a - nx, y0, z_a - nz), (x_b - nx, y0, z_b - nz), (x_b + nx, y0, z_b + nz)]
        r1 = [(x_a + nx, y1, z_a + nz), (x_a - nx, y1, z_a - nz), (x_b - nx, y1, z_b - nz), (x_b + nx, y1, z_b + nz)]
        ab.add_loft([r0, r1], 'mat_body', close_ends=True)

    for i, ch in enumerate(word):
        cx = x_start - i * pitch
        # Follow tailgate slight horizontal plan curve inside recessed stamping channel!
        y0 = y_face - 0.020 * ((abs(cx) / 0.785) ** 2.2) - 0.003
        y1 = y0 + depth
        x_left = cx + w_char * 0.5   # u = 0 (+X side)
        if ch in GLYPHS:
            for u0, v0, u1, v1 in GLYPHS[ch]:
                xa = x_left - u1 * w_char
                xb = x_left - u0 * w_char
                ab.add_box(xa, xb, y0, y1, z_bot + v0 * h, z_bot + v1 * h, 'mat_body')
        elif ch == 'V':
            th = w_char * 0.21
            add_diag_bar(x_left - 0.10 * w_char, z_top, cx, z_bot + 0.06 * h, th, y0, y1)
            add_diag_bar(x_left - 0.90 * w_char, z_top, cx, z_bot + 0.06 * h, th, y0, y1)
        elif ch == 'R':
            # Left stem + upper bowl + diagonal right leg
            for u0, v0, u1, v1 in [
                (0, 0, t_strk, 1),
                (0, 1 - t_strk, 0.95, 1),
                (0, 0.48 - t_strk * 0.45, 0.95, 0.48 + t_strk * 0.45),
                (1 - t_strk, 0.48, 1, 1),
            ]:
                ab.add_box(x_left - u1 * w_char, x_left - u0 * w_char, y0, y1, z_bot + v0 * h, z_bot + v1 * h, 'mat_body')
            add_diag_bar(x_left - 0.46 * w_char, z_bot + 0.48 * h, x_left - 0.92 * w_char, z_bot + 0.04 * h, w_char * 0.20, y0, y1)


# ---------------------------------------------------------------------------
# 3. WATERTIGHT Parametric Greenhouse Glass, Rubber Seals, B-Pillars & Crisp Details!
# ---------------------------------------------------------------------------
def build_greenhouse_and_details():
    ab = AutoPartBuilder(['mat_dark', 'mat_metal', 'mat_tow_red', 'mat_trim', 'mat_amber', 'mat_body', 'mat_dssv_gold'])

    # --- A. WATERTIGHT MATTE-BLACK WINDOW WEATHERSTRIPPING & B-PILLARS ---
    # 1. Flush blacked-out B-pillar strictly below roof cant rail (v <= 0.94 -> ZERO bleed-through on roof!)
    bp_rings = []
    for v in (0.0, 0.32, 0.64, 0.94):
        x = cab_side_x(Y_B_PILLAR, v) + 0.003
        z = cab_side_z(Y_B_PILLAR, v)
        bp_rings.append([
            (x - 0.045, Y_B_PILLAR - 0.052, z),
            (x,         Y_B_PILLAR - 0.052, z),
            (x,         Y_B_PILLAR + 0.062, z),
            (x - 0.045, Y_B_PILLAR + 0.062, z),
        ])
    ab.add_loft(bp_rings, 'mat_dark', close_ends=True, mirror_x=True)

    # 2. Continuous black rubber window weatherstrip sill along full window opening (-1.12 .. +0.83)
    sill_rings = []
    for y in (-1.13, -0.74, -0.34, Y_B_PILLAR, 0.36, 0.60, 0.74, 0.83):
        x = cab_side_x(y, 0.0)
        z = belt_z_at(y)
        sill_rings.append([
            (x - 0.045, y, z - 0.005),
            (x + 0.010, y, z - 0.005),
            (x + 0.008, y, z + 0.025),
            (x - 0.045, y, z + 0.025),
        ])
    ab.add_loft(sill_rings, 'mat_dark', close_ends=True, mirror_x=True)

    # Upper window rubber gasket header framing top of front & rear side glass
    hdr_rings = []
    for y in (-0.37, -0.10, 0.22, 0.56, 0.81):
        x = cab_side_x(y, 0.95)
        z = cab_side_z(y, 0.95)
        hdr_rings.append([
            (x - 0.050, y, z - 0.026),
            (x + 0.003, y, z - 0.018),
            (x + 0.003, y, z + 0.006),
            (x - 0.050, y, z + 0.006),
        ])
    ab.add_loft(hdr_rings, 'mat_dark', close_ends=True, mirror_x=True)

    # Windshield recessed perimeter rubber seal
    for v_edge, z_lo_off, z_hi_off in ((0.0, -0.020, 0.010), (1.0, -0.014, 0.016)):
        seal_rings = []
        for ui in range(9):
            u = -0.98 + 1.96 * ui / 8.0
            px, py, pz = windshield_pt(u, v_edge, inset=0.018)
            seal_rings.append([
                (px, py + 0.040, pz + z_lo_off),
                (px, py - 0.006, pz + z_lo_off),
                (px, py - 0.006, pz + z_hi_off),
                (px, py + 0.040, pz + z_hi_off),
            ])
        ab.add_loft(seal_rings, 'mat_dark', close_ends=True)
    for sx in (1, -1):
        gs_rings = []
        for vi in range(5):
            v = vi / 4.0
            px, py, pz = windshield_pt(sx * 0.98, v, inset=0.016)
            gs_rings.append([
                (px - sx * 0.025, py + 0.035, pz),
                (px + sx * 0.025, py + 0.035, pz),
                (px + sx * 0.025, py - 0.005, pz),
                (px - sx * 0.025, py - 0.005, pz),
            ])
        ab.add_loft(gs_rings, 'mat_dark', close_ends=True)

    # Rear cab sliding window black rubber surround frame
    ab.add_box(-0.56, 0.56, Y_CAB_BACK - 0.035, Y_CAB_BACK - 0.002, 1.348, 1.378, 'mat_dark')
    ab.add_box(-0.56, 0.56, Y_CAB_BACK - 0.035, Y_CAB_BACK - 0.002, 1.762, 1.792, 'mat_dark')
    ab.add_box(0.535, 0.570, Y_CAB_BACK - 0.035, Y_CAB_BACK - 0.002, 1.348, 1.792, 'mat_dark', mirror_x=True)
    ab.add_box(-0.185, -0.165, Y_CAB_BACK - 0.025, Y_CAB_BACK - 0.003, 1.365, 1.778, 'mat_dark')
    ab.add_box(0.165,   0.185, Y_CAB_BACK - 0.025, Y_CAB_BACK - 0.003, 1.365, 1.778, 'mat_dark')

    # --- B. CRISP 3D PANEL SHUT-LINES & NON-SUBSURFED MIRROR GLASS ---
    for sy in (-1.08, Y_B_PILLAR, 0.88):
        seam_rings = []
        zb = belt_z_at(sy) - 0.02
        for k in range(8):
            z_f = (Z_SILL + 0.04) + (zb - (Z_SILL + 0.04)) * (k / 7.0)
            x_s = body_outer_x_at(sy, z_f) + 0.006
            seam_rings.append([
                (x_s - 0.018, sy - 0.0035, z_f),
                (x_s + 0.002, sy - 0.0035, z_f),
                (x_s + 0.002, sy + 0.0035, z_f),
                (x_s - 0.018, sy + 0.0035, z_f),
            ])
        ab.add_loft(seam_rings, 'mat_dark', close_ends=True, mirror_x=True)
    # Crisp rectangular reflective mirror glass panes (non-subsurfed!)
    ab.add_box(0.908, 1.032, -0.955, -0.946, Z_BELT + 0.034, Z_BELT + 0.142, 'mat_metal', bevel=0.003, mirror_x=True)

    # --- C. HOLLOW CHEVROLET "FLOWTIE", ZR2 BADGES, TOW HOOKS, MULTIMATIC DSSV DAMPERS & TAILGATE ---
    # Distinct ZR2 Hollow Chevrolet "Flowtie" Emblem (open satin-metal perimeter frame letting airflow/dark mesh show through!)
    # Top & bottom horizontal wings + outer vertical wing caps + center vertical step bridges (hollow interior!)
    ab.add_box(-0.132, 0.132, -2.596, -2.570, 1.046, 1.058, 'mat_metal', bevel=0.002)  # top bar
    ab.add_box(-0.132, 0.132, -2.596, -2.570, 1.006, 1.018, 'mat_metal', bevel=0.002)  # bottom bar
    ab.add_box(0.118,  0.132, -2.596, -2.570, 1.006, 1.058, 'mat_metal', bevel=0.002, mirror_x=True)  # wing tips
    ab.add_box(-0.048, 0.048, -2.598, -2.570, 1.056, 1.070, 'mat_metal', bevel=0.002)  # center crown top
    ab.add_box(-0.048, 0.048, -2.598, -2.570, 0.994, 1.008, 'mat_metal', bevel=0.002)  # center crown bottom
    ab.add_box(0.036,  0.048, -2.598, -2.570, 0.994, 1.018, 'mat_metal', bevel=0.002, mirror_x=True)
    ab.add_box(0.036,  0.048, -2.598, -2.570, 1.046, 1.070, 'mat_metal', bevel=0.002, mirror_x=True)

    # Red/Chrome ZR2 Grille Badge (passenger side = Blender -X)
    ab.add_box(-0.44, -0.27, -2.542, -2.514, 0.942, 0.980, 'mat_dark', bevel=0.002)
    ab.add_box(-0.43, -0.34, -2.548, -2.536, 0.948, 0.974, 'mat_tow_red', bevel=0.001)
    ab.add_box(-0.33, -0.28, -2.548, -2.536, 0.948, 0.974, 'mat_metal', bevel=0.001)

    # Crisp flat COLORADO front-door badge, ZR2 rear-bedside decal plaque & ZR2 tailgate badge!
    ab.add_box(0.880, 0.896, -1.04, -0.79, 1.025, 1.048, 'mat_metal', bevel=0.002, mirror_x=True)
    ab.add_box(0.868, 0.885, 2.06, 2.38, 1.150, 1.202, 'mat_dark', bevel=0.002, mirror_x=True)
    ab.add_box(0.872, 0.890, 2.08, 2.24, 1.158, 1.194, 'mat_tow_red', bevel=0.001, mirror_x=True)
    ab.add_box(0.872, 0.890, 2.25, 2.36, 1.158, 1.194, 'mat_metal', bevel=0.001, mirror_x=True)
    # ZR2 Tailgate Badge (lower right / passenger -X corner of tailgate)
    ab.add_box(-0.63, -0.48, Y_BED_END + 0.018, Y_BED_END + 0.032, 0.785, 0.824, 'mat_dark', bevel=0.002)
    ab.add_box(-0.62, -0.54, Y_BED_END + 0.026, Y_BED_END + 0.036, 0.791, 0.818, 'mat_tow_red')
    ab.add_box(-0.53, -0.49, Y_BED_END + 0.026, Y_BED_END + 0.036, 0.791, 0.818, 'mat_metal')

    # Prominent Front Red Recovery Tow Hooks framing the exposed aluminum skid plate
    for sx in (-1, 1):
        cx = sx * 0.36
        ab.add_box(cx - 0.030, cx + 0.030, -2.578, -2.48, 0.535, 0.578, 'mat_tow_red', bevel=0.006)

    # Visible Multimatic DSSV Spool-Valve Reservoir Dampers in All 4 Wheel Wells!
    # Positioned strictly inboard of full-bump + full-lock 35" tire envelope (|x| <= 0.41 front, <= 0.59 rear)
    # so they are clearly visible through the lifted ZR2 wheel arches while maintaining ZERO tire overlap!
    for sx in (1, -1):
        # Front Multimatic DSSV coil-over body + anodized gold piggyback reservoir canister
        ab.add_cylinder((sx * 0.402, Y_FRONT_AXLE + 0.03, 0.78), (0, 0, 1), 0.026, 0.30, 10, 'mat_dark')
        ab.add_cylinder((sx * 0.402, Y_FRONT_AXLE + 0.03, 0.84), (0, 0, 1), 0.036, 0.14, 10, 'mat_metal')
        ab.add_cylinder((sx * 0.404, Y_FRONT_AXLE - 0.06, 0.80), (0, 0, 1), 0.024, 0.18, 12, 'mat_dssv_gold')
        ab.add_cylinder((sx * 0.404, Y_FRONT_AXLE - 0.06, 0.89), (0, 0, 1), 0.026, 0.02, 10, 'mat_metal')
        # Rear Multimatic DSSV damper + outboard-facing anodized gold remote reservoir canister
        ab.add_cylinder((sx * 0.580, Y_REAR_AXLE + 0.04, 0.76), (0, -0.15, 1), 0.024, 0.30, 10, 'mat_dark')
        ab.add_cylinder((sx * 0.584, Y_REAR_AXLE - 0.06, 0.79), (0, 0, 1), 0.024, 0.18, 12, 'mat_dssv_gold')
        ab.add_cylinder((sx * 0.584, Y_REAR_AXLE - 0.06, 0.88), (0, 0, 1), 0.026, 0.02, 10, 'mat_metal')

    # Recessed Matte-Black Tailgate Handle + Backup Camera Housing (zero center seam!)
    ab.add_box(-0.145, 0.145, Y_BED_END + 0.015, Y_BED_END + 0.044, 1.175, 1.238, 'mat_dark', bevel=0.006)
    ab.add_box(-0.118, 0.118, Y_BED_END + 0.036, Y_BED_END + 0.056, 1.195, 1.228, 'mat_trim', bevel=0.005)
    # Backup camera lens dome centered below tailgate handle pull
    ab.add_cylinder((0.0, Y_BED_END + 0.046, 1.186), (0, 1, 0), 0.012, 0.014, 10, 'mat_dark')
    ab.add_cylinder((0.0, Y_BED_END + 0.052, 1.186), (0, 1, 0), 0.006, 0.005, 8, 'mat_metal')

    # Crisp Body-Color 3D Stamped CHEVROLET Lettering inside the recessed horizontal tailgate channel!
    add_stamped_chevrolet_letters(ab, Y_BED_END + 0.013, 0.968, 1.070)

    # Class III 2-inch Square Tow Hitch Receiver + Safety Chain Loops under center rear bumper
    ab.add_box(-0.042, 0.042, Y_BED_END - 0.10, Y_REAR_BUMP - 0.020, 0.468, 0.542, 'mat_dark', bevel=0.005)
    ab.add_box(-0.026, 0.026, Y_REAR_BUMP - 0.024, Y_REAR_BUMP - 0.014, 0.484, 0.526, 'mat_metal')
    ab.add_box(0.045, 0.098, Y_REAR_BUMP - 0.058, Y_REAR_BUMP - 0.032, 0.482, 0.506, 'mat_dark', mirror_x=True)
    # License plate subtle backing plaque inside recessed trapezoidal pocket
    ab.add_box(-0.145, 0.145, Y_REAR_BUMP - 0.048, Y_REAR_BUMP - 0.036, 0.614, 0.688, 'mat_dark')

    # Flush curved headlight dark housings + satin-chrome reflector bowls + amber inner & outer markers
    hl_h_rings = [
        [(0.45, -2.548, 1.022), (0.72, -2.456, 1.025), (0.835, -2.378, 1.035),
         (0.828, -2.372, 1.142), (0.71, -2.450, 1.142), (0.45, -2.542, 1.136)],
        [(0.45, -2.435, 1.022), (0.72, -2.355, 1.025), (0.810, -2.295, 1.035),
         (0.805, -2.290, 1.142), (0.71, -2.352, 1.142), (0.45, -2.430, 1.136)],
    ]
    ab.add_loft(hl_h_rings, 'mat_dark', close_ends=True, mirror_x=True)
    ref_rings = [
        [(0.555, -2.522, 1.034), (0.765, -2.428, 1.038), (0.762, -2.422, 1.122), (0.555, -2.518, 1.124)],
        [(0.555, -2.482, 1.034), (0.765, -2.392, 1.038), (0.762, -2.387, 1.122), (0.555, -2.478, 1.124)],
    ]
    ab.add_loft(ref_rings, 'mat_metal', close_ends=True, mirror_x=True)
    ab.add_box(0.458, 0.550, -2.544, -2.495, 1.084, 1.126, 'mat_amber', bevel=0.004, mirror_x=True)
    amb_out = [
        [(0.764, -2.426, 1.036), (0.828, -2.376, 1.042), (0.822, -2.370, 1.126), (0.762, -2.422, 1.124)],
        [(0.764, -2.380, 1.036), (0.814, -2.334, 1.042), (0.810, -2.330, 1.126), (0.762, -2.376, 1.124)],
    ]
    ab.add_loft(amb_out, 'mat_amber', close_ends=True, mirror_x=True)

    # --- D. CONTOURED SOLID WATERTIGHT INNER CORES, UNDERBODY FRAME, DEEP AXLE TUNNELS & 5-FT BED ---
    # 1. Curved solid front bumper & engine bay enclosure
    front_core_pts = [
        (0.00,  -2.505),
        (0.27,  -2.495),
        (0.48,  -2.468),
        (0.62,  -2.428),
        (0.74,  -2.362),
        (0.825, -2.295),
    ]
    fc_arc = [(-x, yb) for x, yb in reversed(front_core_pts[1:])] + [(x, yb) for x, yb in front_core_pts]
    fc_ring_bot = [(x, yb, 0.510) for x, yb in fc_arc] + [(0.825, -2.230, 0.510), (-0.825, -2.230, 0.510)]
    fc_ring_top = [(x, yb + 0.015, 1.025) for x, yb in fc_arc] + [(0.805, -2.230, 1.025), (-0.805, -2.230, 1.025)]
    ab.add_loft([fc_ring_bot, fc_ring_top], 'mat_dark', close_ends=True)
    ur_arc = [(-x, yb + 0.035) for x, yb in reversed(front_core_pts[1:5])] + [(x, yb + 0.035) for x, yb in front_core_pts[:5]]
    ur_bot = [(x, yb, 0.99) for x, yb in ur_arc] + [(0.72, -2.230, 0.99), (-0.72, -2.230, 0.99)]
    ur_top = [(x * 0.92, yb + 0.02, 1.135) for x, yb in ur_arc] + [(0.66, -2.230, 1.135), (-0.66, -2.230, 1.135)]
    ab.add_loft([ur_bot, ur_top], 'mat_dark', close_ends=True)
    ab.add_box(-0.52, 0.52, -2.48, -2.20, 0.485, 0.60, 'mat_dark')
    ab.add_box(-0.395, 0.395, -2.42, -1.16, 0.775, 1.15, 'mat_dark')
    eb_apron = [
        [(-0.60, -2.35, 1.095), (0.60, -2.35, 1.095), (0.60, -2.35, 1.145), (-0.60, -2.35, 1.145)],
        [(-0.72, -1.19, 1.105), (0.72, -1.19, 1.105), (0.72, -1.19, 1.195), (-0.72, -1.19, 1.195)],
    ]
    ab.add_loft(eb_apron, 'mat_dark', close_ends=True)
    ab.add_box(-0.395, 0.395, -1.22, -1.11, 0.48, 1.25, 'mat_dark')
    ab.add_box(-0.76, 0.76, -1.12, -1.06, 0.48, 1.25, 'mat_dark')

    # 2. Solid Crew Cab interior & exact contoured window blackout backing sheets
    ab.add_box(-0.76, 0.76, -1.12, Y_CAB_BACK - 0.018, 0.47, 1.27, 'mat_dark')
    cab_core_rings = [
        [(-0.66, -0.92, 1.26), (0.66, -0.92, 1.26), (0.55, Y_WS_TOP + 0.22, 1.78), (-0.55, Y_WS_TOP + 0.22, 1.78)],
        [(-0.70, Y_CAB_BACK - 0.045, 1.26), (0.70, Y_CAB_BACK - 0.045, 1.26),
         (0.58, Y_CAB_BACK - 0.045, 1.79), (-0.58, Y_CAB_BACK - 0.045, 1.79)],
    ]
    ab.add_loft(cab_core_rings, 'mat_dark', close_ends=True)

    ws_bo_u = [-1.01 + 2.02 * i / 8.0 for i in range(9)]
    ws_bo_v = [-0.02 + 1.04 * j / 5.0 for j in range(6)]
    ws_bo_grid = [[windshield_pt(u, v, inset=0.040) for u in ws_bo_u] for v in ws_bo_v]
    ab.add_grid(ws_bo_grid, 'mat_dark', outward_hint=Vector((0, -1, 0.78)))

    for sx in (1, -1):
        fw_bo = []
        for vi in range(5):
            v = -0.01 + 1.00 * vi / 4.0
            vc = max(0.0, min(1.0, v))
            _, py_ap, _ = windshield_pt(1.0, vc, inset=0.0)
            y0 = py_ap + 0.042
            y1 = Y_B_PILLAR - 0.018
            row = [(sx * (cab_side_x(y0 + (y1 - y0) * yi / 4.0, vc) - 0.038),
                    y0 + (y1 - y0) * yi / 4.0,
                    cab_side_z(y0 + (y1 - y0) * yi / 4.0, vc)) for yi in range(5)]
            fw_bo.append(row)
        ab.add_grid(fw_bo, 'mat_dark', outward_hint=Vector((sx, 0, 0.25)))

        rw_bo = []
        for vi in range(5):
            v = -0.01 + 1.00 * vi / 4.0
            vc = max(0.0, min(1.0, v))
            y0 = Y_B_PILLAR + 0.028
            y1 = 0.835 - 0.022 * vc - 0.012 * (vc ** 3)
            row = [(sx * (cab_side_x(y0 + (y1 - y0) * yi / 4.0, vc) - 0.038),
                    y0 + (y1 - y0) * yi / 4.0,
                    cab_side_z(y0 + (y1 - y0) * yi / 4.0, vc)) for yi in range(5)]
            rw_bo.append(row)
        ab.add_grid(rw_bo, 'mat_dark', outward_hint=Vector((sx, 0, 0.25)))

    rg_bo = [[(-0.57 + 1.14 * xi / 4.0, Y_CAB_BACK - 0.042, 1.345 + 0.450 * zi / 3.0) for xi in range(5)] for zi in range(4)]
    ab.add_grid(rg_bo, 'mat_dark', outward_hint=Vector((0, 1, 0)))

    cp_seal = [
        [(0.52, 0.80, 1.26), (0.77, 0.80, 1.26), (0.77, Y_CAB_BACK - 0.016, 1.26), (0.52, Y_CAB_BACK - 0.016, 1.26)],
        [(0.52, 0.79, 1.80), (0.64, 0.79, 1.80), (0.64, Y_CAB_BACK - 0.020, 1.80), (0.52, Y_CAB_BACK - 0.020, 1.80)],
    ]
    ab.add_loft(cp_seal, 'mat_dark', close_ends=True, mirror_x=True)
    ab.add_box(-0.65, 0.65, Y_CAB_BACK - 0.048, Y_CAB_BACK - 0.020, 1.74, 1.84, 'mat_dark')
    ab.add_box(-0.76, 0.76, Y_CAB_BACK - 0.048, Y_CAB_BACK - 0.018, 0.82, 1.37, 'mat_dark')
    ab.add_box(-0.71, 0.71, Y_CAB_BACK - 0.02, Y_BED_START + 0.03, 0.49, 1.31, 'mat_dark')

    # 3. High-clearance ladder frame rails, deep axle tunnels & over-axle exhaust routing
    ab.add_box(0.32, 0.39, -2.32, -2.02, 0.51, 0.63, 'mat_dark', mirror_x=True)
    ab.add_box(0.32, 0.39, -1.22,  1.10, 0.46, 0.59, 'mat_dark', mirror_x=True)
    ab.add_box(0.32, 0.39,  2.00,  2.50, 0.53, 0.65, 'mat_dark', mirror_x=True)
    ab.add_box(0.32, 0.39, -2.06, -1.18, 0.77, 0.87, 'mat_dark', mirror_x=True)
    ab.add_box(0.32, 0.39,  1.06,  2.04, 0.77, 0.87, 'mat_dark', mirror_x=True)
    for cy in (-2.26, -1.05, -0.10, 0.72, 2.36):
        ab.add_box(-0.34, 0.34, cy - 0.045, cy + 0.045, 0.49, 0.59, 'mat_dark')
    ab.add_box(-0.33, -0.14, 0.35, 1.06, 0.48, 0.61, 'mat_dark', bevel=0.015)
    oa_pts = [
        (-0.24, 1.04, 0.545),
        (-0.26, 1.24, 0.720),
        (-0.28, 1.56, 0.785),
        (-0.31, 1.88, 0.720),
        (-0.35, 2.06, 0.560),
    ]
    oa_rings = []
    for idx_p, (px, py, pz) in enumerate(oa_pts):
        p_prev = Vector(oa_pts[max(0, idx_p - 1)])
        p_next = Vector(oa_pts[min(len(oa_pts) - 1, idx_p + 1)])
        tang = (p_next - p_prev).normalized()
        up_ref = Vector((1, 0, 0)) if abs(tang.z) > 0.9 else Vector((0, 0, 1))
        u_ax = tang.cross(up_ref).normalized()
        v_ax = u_ax.cross(tang).normalized()
        r_pipe = 0.032
        oa_rings.append([
            tuple(Vector((px, py, pz)) + (u_ax * math.cos(2 * math.pi * k / 10) + v_ax * math.sin(2 * math.pi * k / 10)) * r_pipe)
            for k in range(10)
        ])
    ab.add_loft(oa_rings, 'mat_dark', close_ends=True)

    # Squared-off trapezoidal wheel-well liners matching exact flare curve (0 light leaks!)
    def add_squared_liner(y_c, r_y, z_top, x_in, z_sill, z_front_lift=0.0):
        u_vals = [
            -1.00, -0.97, -0.92, -0.85, -0.76, -0.66, -0.54, -0.36, -0.18,
             0.00,
             0.18,  0.36,  0.54,  0.66,  0.76,  0.85,  0.92,  0.97,  1.00
        ]
        pts = []
        for u in u_vals:
            y = y_c + u * (r_y + 0.012)
            front_blend = smoothstep((-u - 0.65) / 0.35) if z_front_lift > 0.0 else 0.0
            zb = z_sill + z_front_lift * front_blend
            z = zb + (z_top + 0.016 - zb) * arch_height_norm(u)
            pts.append((y, z))
        rings = []
        n_st = len(pts)
        for i, (y, z) in enumerate(pts):
            yp, zp = pts[max(0, i - 1)]
            yn, zn = pts[min(n_st - 1, i + 1)]
            ty, tz = yn - yp, zn - zp
            ln = math.hypot(ty, tz) or 1.0
            dy, dz = -0.032 * tz / ln, 0.032 * ty / ln
            if i == 0:
                dy, dz = -0.032, 0.0
            elif i == n_st - 1:
                dy, dz = 0.032, 0.0
            x_out = body_outer_x_at(y, z) + 0.025
            rings.append([(x_in, y, z), (x_out, y, z), (x_out, y + dy, z + dz), (x_in, y + dy, z + dz)])
        ab.add_loft(rings, 'mat_dark', close_ends=True, mirror_x=True)
        # Contoured inner wheel-well backing wall following the EXACT arch curve (never pokes above bed wheelhouse ramps!)
        z_floor_in = z_sill + z_front_lift * 0.5
        wall_bot = [(x_in, y, z_floor_in) for y, z in pts]
        wall_top = [(x_in, y, max(z_floor_in + 0.02, z - 0.005)) for y, z in pts]
        wall_bot_b = [(x_in - 0.018, y, z_floor_in) for y, z in pts]
        wall_top_b = [(x_in - 0.018, y, max(z_floor_in + 0.02, z - 0.005)) for y, z in pts]
        ab.add_grid([wall_bot, wall_top], 'mat_dark', outward_hint=Vector((1, 0, 0)))
        ab.add_grid([wall_bot_b, wall_top_b], 'mat_dark', outward_hint=Vector((-1, 0, 0)))
        # Mirror inner backing wall to -X side
        ab.add_grid([[(-p[0], p[1], p[2]) for p in wall_bot], [(-p[0], p[1], p[2]) for p in wall_top]],
                    'mat_dark', outward_hint=Vector((-1, 0, 0)))
        ab.add_grid([[(-p[0], p[1], p[2]) for p in wall_bot_b], [(-p[0], p[1], p[2]) for p in wall_top_b]],
                    'mat_dark', outward_hint=Vector((1, 0, 0)))

    add_squared_liner(Y_FRONT_AXLE, FRONT_ARCH_R_Y, FRONT_ARCH_TOP, FRONT_ARCH_INNER_X, Z_SILL, z_front_lift=0.075)
    add_squared_liner(Y_REAR_AXLE,  REAR_ARCH_R_Y,  REAR_ARCH_TOP,  REAR_ARCH_INNER_X,  Z_SILL + 0.02)

    # 4. SOLID CLEAN 5-FT PICKUP BED WITH COMPACT SCULPTED WHEELHOUSE HUMPS (Blueprint Accurate!)
    ab.add_box(-0.605, 0.605, Y_BED_START, Y_BED_END, Z_BED_FLOOR - 0.05, Z_BED_FLOOR, 'mat_dark')
    # Outer bed floor wings fore & aft of compact rear wheelhouse humps
    ab.add_box(0.600, 0.81, Y_BED_START, 1.15,      Z_BED_FLOOR - 0.05, Z_BED_FLOOR, 'mat_dark', mirror_x=True)
    ab.add_box(0.600, 0.81, 1.98,        Y_BED_END, Z_BED_FLOOR - 0.05, Z_BED_FLOOR, 'mat_dark', mirror_x=True)
    for rx in (-0.50, -0.375, -0.25, -0.125, 0.0, 0.125, 0.25, 0.375, 0.50):
        ab.add_box(rx - 0.018, rx + 0.018, Y_BED_START + 0.06, Y_BED_END - 0.05, Z_BED_FLOOR, Z_BED_FLOOR + 0.014, 'mat_dark')

    # Compact contoured solid bed wheelhouse humps (angled fore/aft ramps matching blueprint, 100% clear of 35"x12.5" tires!)
    # Outer underside follows arch clearance (never drops into the rear wheel well below Z=1.055 over the tire!)
    tub_y_z = [
        (1.065, Z_BED_FLOOR + 0.015),
        (1.18,  1.050),
        (1.34,  1.078),
        (1.79,  1.078),
        (1.95,  1.050),
        (2.065, Z_BED_FLOOR + 0.015),
    ]
    tub_rings = []
    for yt, zt in tub_y_z:
        z_sh = max(Z_BED_FLOOR + 0.005, zt - 0.025)
        # Keep outer underside strictly ABOVE the wheel-well arch clearance over the tire!
        z_arch_clr = arch_cutout_z(yt, Y_REAR_AXLE, REAR_ARCH_R_Y + 0.015, REAR_ARCH_TOP + 0.032, Z_BED_FLOOR - 0.03)
        z_out_bot = max(Z_BED_FLOOR - 0.03, min(zt - 0.012, z_arch_clr))
        tub_rings.append([
            (0.600, yt, Z_BED_FLOOR - 0.03),
            (0.600, yt, z_sh),
            (0.630, yt, zt),
            (0.835, yt, zt),
            (0.835, yt, z_out_bot),
            (0.632, yt, z_out_bot),
            (0.632, yt, Z_BED_FLOOR - 0.03),
        ])
    ab.add_loft(tub_rings, 'mat_dark', close_ends=True, mirror_x=True)

    # Solid front bed bulkhead (compact 5.5cm thickness -> authentic 1.48m inner floor length!)
    ab.add_box(-0.82, 0.82, Y_BED_START - 0.005, Y_BED_START + 0.052, 0.49, Z_BED_TOP - 0.005, 'mat_dark')
    # Solid bed side wall cores (fill between inner liner & outer painted wall, fore/aft/above rear arch!)
    ab.add_box(0.730, 0.848, Y_BED_START, 1.065,     0.49,  Z_BED_TOP - 0.005, 'mat_dark', mirror_x=True)
    ab.add_box(0.730, 0.848, 2.065,       Y_BED_END, 0.57,  Z_BED_TOP - 0.005, 'mat_dark', mirror_x=True)
    ab.add_box(0.730, 0.848, 1.065,       2.065,     1.075, Z_BED_TOP - 0.005, 'mat_dark', mirror_x=True)
    # Solid tailgate core & rear bumper backing
    ab.add_box(-0.785, 0.785, Y_BED_END - 0.055, Y_BED_END + 0.006, 0.66, Z_BED_TOP - 0.005, 'mat_dark')
    ab.add_box(-0.82,  0.82,  Y_BED_END - 0.05,  Y_REAR_BUMP - 0.035, 0.55, 0.71, 'mat_dark')

    # Parked windshield wipers, aerodynamic rear shark-fin antenna, 3rd brake light surround
    ab.add_box(0.05, 0.54, Y_COWL - 0.025, Y_COWL + 0.005, Z_BELT + 0.036, Z_BELT + 0.058, 'mat_dark', bevel=0.003)
    ab.add_box(-0.53, -0.04, Y_COWL - 0.025, Y_COWL + 0.005, Z_BELT + 0.036, Z_BELT + 0.058, 'mat_dark', bevel=0.003)
    # Tapered aerodynamic shark-fin antenna (with +0.031m body lift -> overall height +0.050m over Trail Boss!)
    fin_rings = [
        [(-0.024, 0.64, Z_ROOF_CROWN - 0.015), (0.024, 0.64, Z_ROOF_CROWN - 0.015),
         (0.026, 0.78, Z_ROOF_CROWN - 0.018), (-0.026, 0.78, Z_ROOF_CROWN - 0.018)],
        [(-0.008, 0.72, Z_ROOF_CROWN + 0.066), (0.008, 0.72, Z_ROOF_CROWN + 0.066),
         (0.010, 0.79, Z_ROOF_CROWN + 0.064), (-0.010, 0.79, Z_ROOF_CROWN + 0.064)],
    ]
    ab.add_loft(fin_rings, 'mat_dark', close_ends=True)
    ab.add_box(-0.17, 0.17, Y_CAB_BACK - 0.018, Y_CAB_BACK + 0.008, 1.835, 1.880, 'mat_dark', bevel=0.004)

    # Sculpted Smoked Wraparound Vertical Taillight Housings (subtle hourglass/tapered Colorado contour!)
    tl_h_rings = [
        # Bottom contour (Z = 0.855, narrower/tucked slightly inward)
        [(0.772, Y_BED_END - 0.045, 0.855), (0.850, Y_BED_END - 0.068, 0.855),
         (0.865, Y_BED_END + 0.012, 0.855), (0.772, Y_BED_END + 0.028, 0.855)],
        # Mid-lower waist pinch (Z = 1.00)
        [(0.768, Y_BED_END - 0.055, 1.000), (0.862, Y_BED_END - 0.088, 1.000),
         (0.874, Y_BED_END + 0.018, 1.000), (0.768, Y_BED_END + 0.032, 1.000)],
        # Upper wider shoulder (Z = 1.19)
        [(0.765, Y_BED_END - 0.062, 1.190), (0.868, Y_BED_END - 0.102, 1.190),
         (0.876, Y_BED_END + 0.022, 1.190), (0.765, Y_BED_END + 0.034, 1.190)],
        # Top cap below bed rail (Z = 1.295)
        [(0.772, Y_BED_END - 0.050, 1.295), (0.856, Y_BED_END - 0.082, 1.295),
         (0.866, Y_BED_END + 0.014, 1.295), (0.772, Y_BED_END + 0.028, 1.295)],
    ]
    ab.add_loft(tl_h_rings, 'mat_dark', close_ends=True, mirror_x=True)

    details_obj = make_mesh_object('body_details', ab.bm, ab.mats, smooth_deg=35.0, recalc_normals=False)

    # --- E. WATERTIGHT SUBDIVIDED AUTOMOTIVE GLASS (mat_glass -> 'glass' part!) ---
    gb = AutoPartBuilder(['mat_glass'])

    # 1. Sleek Curved Bowed Windshield
    ws_u = [-0.99 + 1.98 * i / 8.0 for i in range(9)]
    ws_v = [-0.01 + 1.02 * j / 5.0 for j in range(6)]
    ws_grid = [[windshield_pt(u, v, inset=0.008) for u in ws_u] for v in ws_v]
    gb.add_grid(ws_grid, 'mat_glass', outward_hint=Vector((0, -1, 0.78)))

    # 2. Smoothly Curved Front & Rear Side Windows (with crisp Colorado rear beltline upward kink!)
    for sx in (1, -1):
        fw_grid = []
        for vi in range(5):
            v = 0.01 + 0.94 * vi / 4.0
            _, py_ap, _ = windshield_pt(1.0, v, inset=0.0)
            y0 = py_ap + 0.052
            y1 = Y_B_PILLAR - 0.032
            row = []
            for yi in range(5):
                y = y0 + (y1 - y0) * yi / 4.0
                x = cab_side_x(y, v) - 0.008
                z = cab_side_z(y, v)
                row.append((sx * x, y, z))
            fw_grid.append(row)
        gb.add_grid(fw_grid, 'mat_glass', outward_hint=Vector((sx, 0, 0.25)))

        rw_grid = []
        for vi in range(5):
            v = 0.01 + 0.94 * vi / 4.0
            y0 = Y_B_PILLAR + 0.042
            y1 = 0.825 - 0.022 * v - 0.012 * (v ** 3)
            row = []
            for yi in range(5):
                y = y0 + (y1 - y0) * yi / 4.0
                x = cab_side_x(y, v) - 0.008
                z = cab_side_z(y, v)
                row.append((sx * x, y, z))
            rw_grid.append(row)
        gb.add_grid(rw_grid, 'mat_glass', outward_hint=Vector((sx, 0, 0.25)))

    # 3. Rear Cab Glass
    rg = []
    for zi in range(4):
        z = 1.358 + (1.778 - 1.358) * zi / 3.0
        row = [(-0.55 + 1.10 * xi / 4.0, Y_CAB_BACK - 0.012, z) for xi in range(5)]
        rg.append(row)
    gb.add_grid(rg, 'mat_glass', outward_hint=Vector((0, 1, 0)))

    glass_obj = make_mesh_object('body_glass', gb.bm, gb.mats, smooth_deg=60.0, recalc_normals=False)

    # --- F. FRONT HEADLIGHTS OBJECT (LED DRL + Main Projectors) ---
    hb = AutoPartBuilder(['mat_headlight_emit'])
    hl_main = [
        [(0.565, -2.526, 1.038), (0.685, -2.478, 1.038), (0.760, -2.432, 1.044),
         (0.758, -2.428, 1.100), (0.685, -2.474, 1.104), (0.565, -2.522, 1.102)],
        [(0.565, -2.488, 1.038), (0.685, -2.442, 1.038), (0.760, -2.398, 1.044),
         (0.758, -2.394, 1.100), (0.685, -2.438, 1.104), (0.565, -2.484, 1.102)],
    ]
    hb.add_loft(hl_main, 'mat_headlight_emit', close_ends=True, mirror_x=True)
    drl = [
        [(0.48, -2.546, 1.122), (0.71, -2.458, 1.126), (0.818, -2.382, 1.132),
         (0.814, -2.378, 1.142), (0.71, -2.454, 1.138), (0.48, -2.542, 1.136)],
        [(0.48, -2.518, 1.122), (0.71, -2.432, 1.126), (0.812, -2.358, 1.132),
         (0.808, -2.354, 1.142), (0.71, -2.428, 1.138), (0.48, -2.514, 1.136)],
    ]
    hb.add_loft(drl, 'mat_headlight_emit', close_ends=True, mirror_x=True)
    hl_obj = make_mesh_object('body_headlights', hb.bm, hb.mats, smooth_deg=35.0, recalc_normals=False)

    # --- G. CONTOURED WRAPAROUND REAR TAILLIGHTS OBJECT (Lower Clear Reverse Lens!) ---
    tb = AutoPartBuilder(['mat_redlens', 'mat_reverse_emit', 'mat_chmsl_emit'])
    # Clean contoured upper red LED lens + matching side-wrap wing (Z = 1.080..1.284)
    tb.add_box(0.780, 0.864, Y_BED_END + 0.008, Y_BED_END + 0.038, 1.080, 1.284, 'mat_redlens', bevel=0.006, mirror_x=True)
    tb.add_box(0.854, 0.876, Y_BED_END - 0.082, Y_BED_END + 0.022, 1.088, 1.276, 'mat_redlens', bevel=0.005, mirror_x=True)
    # Clean contoured mid red LED lens + side-wrap wing with pinched waist (Z = 0.946..1.066)
    tb.add_box(0.784, 0.860, Y_BED_END + 0.006, Y_BED_END + 0.036, 0.946, 1.066, 'mat_redlens', bevel=0.005, mirror_x=True)
    tb.add_box(0.852, 0.873, Y_BED_END - 0.064, Y_BED_END + 0.018, 0.954, 1.060, 'mat_redlens', bevel=0.005, mirror_x=True)
    # Authentic LOWER clear reverse lamp section (Z = 0.872..0.935, matches 2026 Colorado photo!)
    tb.add_box(0.790, 0.856, Y_BED_END + 0.008, Y_BED_END + 0.035, 0.872, 0.934, 'mat_reverse_emit', bevel=0.004, mirror_x=True)
    # High-mount 3rd brake light (CHMSL, above HIGH_BRAKE_Y = 1.65)
    tb.add_box(-0.125, 0.125, Y_CAB_BACK - 0.004, Y_CAB_BACK + 0.014, 1.842, 1.872, 'mat_chmsl_emit', bevel=0.002)
    tl_obj = make_mesh_object('body_taillights', tb.bm, tb.mats, smooth_deg=35.0, recalc_normals=False)

    # --- H. ATTACHED PASSENGER-SIDE BLACKED-OUT EXHAUST TAILPIPE, HANGER BRACKETS & BLACK TIP ---
    eb = AutoPartBuilder(['mat_dark'])
    ex_stations = [
        ((-0.35, 2.04, 0.560), 0.032),
        ((-0.42, 2.20, 0.528), 0.033),
        ((-0.51, 2.36, 0.502), 0.034),
        ((-0.56, 2.47, 0.492), 0.036),
        ((-0.57, 2.49, 0.490), 0.042),
        ((-0.60, 2.595, 0.488), 0.042),
    ]
    ex_rings = []
    for idx_s, (pt, rad) in enumerate(ex_stations):
        p_prev = Vector(ex_stations[max(0, idx_s - 1)][0])
        p_next = Vector(ex_stations[min(len(ex_stations) - 1, idx_s + 1)][0])
        tang = (p_next - p_prev).normalized()
        u_ax = tang.cross(Vector((0, 0, 1))).normalized()
        v_ax = u_ax.cross(tang).normalized()
        ex_rings.append([
            tuple(Vector(pt) + (u_ax * math.cos(2 * math.pi * k / 12) + v_ax * math.sin(2 * math.pi * k / 12)) * rad)
            for k in range(12)
        ])
    eb.add_loft(ex_rings, 'mat_dark', close_ends=True, crease_ends=0.85)
    eb.add_box(-0.48, -0.35, 2.20, 2.28, 0.505, 0.600, 'mat_dark')
    eb.add_box(-0.57, -0.50, 2.42, 2.49, 0.490, 0.565, 'mat_dark')
    ex_obj = make_mesh_object('exhaust_pipe', eb.bm, eb.mats, smooth_deg=45.0, recalc_normals=True)

    return details_obj, glass_obj, hl_obj, tl_obj, ex_obj


# ---------------------------------------------------------------------------
# 4. Realistic ZR2 17x8.0" Beadlock-Capable Wheels & LT285/70R17 MT Tires
# ---------------------------------------------------------------------------
def build_trail_boss_rim(name, cx, cy, cz, is_left=True, seg=32):
    ab = AutoPartBuilder(['mat_rim_black', 'mat_metal', 'mat_dark'])
    Rb = 17.0 * 0.0254 * 0.5   # 17" ZR2 beadlock-capable wheel
    hw = 8.0 * 0.0254 * 0.5    # 8.0" rim width
    out_sgn = 1.0 if is_left else -1.0

    def cyl_pt(lx, r, theta):
        return Vector((cx + out_sgn * lx, cy + r * math.sin(theta), cz + r * math.cos(theta)))

    def revolve_profile(prof, mat_name):
        rings = []
        for i in range(seg):
            t = 2.0 * math.pi * i / seg
            rings.append([ab.bm.verts.new(cyl_pt(lx, r, t)) for lx, r in prof])
        n = len(prof)
        mi = ab.mi(mat_name)
        for i in range(seg):
            a, b = rings[i], rings[(i + 1) % seg]
            for j in range(n):
                k = (j + 1) % n
                vs = [a[j], b[j], b[k], a[k]] if out_sgn > 0 else [a[j], a[k], b[k], b[j]]
                try:
                    f = ab.bm.faces.new(vs)
                    f.material_index = mi
                except ValueError:
                    pass

    barrel = [
        (-hw - 0.008, Rb + 0.015), (-hw + 0.006, Rb + 0.015), (-hw + 0.010, Rb - 0.012),
        (hw - 0.012,  Rb - 0.012), (hw - 0.004,  Rb + 0.016), (hw + 0.012,  Rb + 0.016),
        (hw + 0.012,  Rb - 0.004), (hw - 0.006,  Rb - 0.022), (-hw + 0.010, Rb - 0.022),
        (-hw - 0.008, Rb - 0.004),
    ]
    revolve_profile(barrel, 'mat_rim_black')
    # Machined satin-aluminum outer beadlock clamp ring + 16 perimeter beadlock bolts!
    beadlock_ring = [
        (hw + 0.008, Rb - 0.002), (hw + 0.019, Rb - 0.002),
        (hw + 0.019, Rb + 0.018), (hw + 0.008, Rb + 0.018),
    ]
    revolve_profile(beadlock_ring, 'mat_metal')
    for bi in range(16):
        tb = 2.0 * math.pi * bi / 16.0
        ab.add_cylinder((cx + out_sgn * (hw + 0.021), cy + (Rb + 0.008) * math.sin(tb), cz + (Rb + 0.008) * math.cos(tb)),
                        (out_sgn, 0, 0), 0.0055, 0.007, 6, 'mat_dark')

    revolve_profile([(-0.025, 0.172), (0.005, 0.172), (0.005, 0.055), (-0.025, 0.055)], 'mat_dark')
    revolve_profile([(0.015, 0.078), (0.068, 0.078), (0.074, 0.064), (0.042, 0.060), (0.042, 0.020), (0.015, 0.020)], 'mat_rim_black')

    ab.add_cylinder((cx + out_sgn * 0.064, cy, cz), (out_sgn, 0, 0), 0.032, 0.022, 14, 'mat_rim_black')
    ab.add_cylinder((cx + out_sgn * 0.076, cy, cz), (out_sgn, 0, 0), 0.017, 0.005, 6, 'mat_metal')
    for i in range(6):
        t = 2.0 * math.pi * (i + 0.5) / 6.0
        ab.add_cylinder((cx + out_sgn * 0.058, cy + 0.052 * math.sin(t), cz + 0.052 * math.cos(t)),
                        (out_sgn, 0, 0), 0.009, 0.018, 6, 'mat_metal')

    for i in range(6):
        base = 2.0 * math.pi * i / 6.0
        for side in (-1, 1):
            secs = []
            for r, off_a, w_sp, xf, xb in [
                (0.068, 0.05, 0.015, 0.066, 0.034),
                (0.140, 0.11, 0.014, 0.084, 0.052),
                (Rb - 0.006, 0.15, 0.016, 0.095, 0.064),
            ]:
                t = base + side * off_a
                rad = Vector((0.0, math.sin(t), math.cos(t)))
                tan = Vector((0.0, math.cos(t), -math.sin(t)))
                c_pt = Vector((cx, cy, cz)) + rad * r
                ring = [
                    c_pt + Vector((out_sgn * xb, 0, 0)) - tan * w_sp,
                    c_pt + Vector((out_sgn * xf, 0, 0)) - tan * (w_sp * 0.8),
                    c_pt + Vector((out_sgn * xf, 0, 0)) + tan * (w_sp * 0.8),
                    c_pt + Vector((out_sgn * xb, 0, 0)) + tan * w_sp,
                ]
                if out_sgn < 0:
                    ring = list(reversed(ring))
                secs.append(ring)
            ab.add_loft(secs, 'mat_rim_black', close_ends=True)

    return make_mesh_object(name, ab.bm, ab.mats, smooth_deg=35.0, recalc_normals=True)


def build_territory_mt_tyre(name, cx, cy, cz, outer_r=STOCK_TYRE_R, width=STOCK_TYRE_W, is_left=True, seg=32, lugs=20):
    ab = AutoPartBuilder(['mat_tyre'])
    Rb = 17.0 * 0.0254 * 0.5   # 17" bead seat
    hw = width * 0.5
    rim_hw = 8.0 * 0.0254 * 0.5
    lug_h = 0.015              # Aggressive LT285/70R17 Mud-Terrain tread lug depth!
    Rt = outer_r - lug_h
    side_h = Rt - Rb
    out_sgn = 1.0 if is_left else -1.0

    def cyl_pt(lx, r, theta):
        return Vector((cx + out_sgn * lx, cy + r * math.sin(theta), cz + r * math.cos(theta)))

    half = [
        (rim_hw + 0.002, Rb + 0.002),
        (hw - 0.012,     Rb + side_h * 0.22),
        (hw,             Rb + side_h * 0.50),
        (hw - 0.005,     Rb + side_h * 0.78),
        (hw - 0.020,     Rt - 0.014),
        (hw - 0.042,     Rt),
    ]
    prof = half + [(-lx, r) for lx, r in reversed(half)]
    rings = []
    for i in range(seg):
        t = 2.0 * math.pi * i / seg
        rings.append([ab.bm.verts.new(cyl_pt(lx, r, t)) for lx, r in prof])
    n = len(prof)
    mi = ab.mi('mat_tyre')
    for i in range(seg):
        a, b = rings[i], rings[(i + 1) % seg]
        for j in range(n - 1):
            vs = [a[j], b[j], b[j + 1], a[j + 1]] if out_sgn > 0 else [a[j], a[j + 1], b[j + 1], b[j]]
            try:
                f = ab.bm.faces.new(vs)
                f.material_index = mi
            except ValueError:
                pass

    dt = 2.0 * math.pi / lugs
    for p in range(lugs):
        t_base = p * dt
        for sgn in (1, -1):
            stagger = 0.0 if sgn > 0 else dt * 0.5
            ta, tb = t_base + stagger + dt * 0.10, t_base + stagger + dt * 0.68
            xa, xb = (0.008, hw * 0.48) if sgn > 0 else (-hw * 0.48, -0.008)
            r0 = [cyl_pt(xa, Rt - 0.002, ta), cyl_pt(xb, Rt - 0.002, ta),
                  cyl_pt(xb, outer_r, ta + dt * 0.05), cyl_pt(xa, outer_r, ta + dt * 0.05)]
            r1 = [cyl_pt(xa, Rt - 0.002, tb), cyl_pt(xb, Rt - 0.002, tb),
                  cyl_pt(xb, outer_r, tb - dt * 0.05), cyl_pt(xa, outer_r, tb - dt * 0.05)]
            ab.add_loft([r0, r1], 'mat_tyre', close_ends=True)

            sa = t_base + stagger + dt * 0.22
            sb = t_base + stagger + dt * (0.85 if p % 2 == 0 else 0.75)
            s_drop = 0.034 if p % 2 == 0 else 0.024
            if sgn > 0:
                p0 = [cyl_pt(hw * 0.54, Rt - 0.002, sa), cyl_pt(hw + 0.003, Rt - s_drop, sa),
                      cyl_pt(hw + 0.004, Rt - 0.010, sa + dt * 0.04), cyl_pt(hw - 0.018, outer_r, sa + dt * 0.04),
                      cyl_pt(hw * 0.54, outer_r, sa + dt * 0.04)]
                p1 = [cyl_pt(hw * 0.54, Rt - 0.002, sb), cyl_pt(hw + 0.003, Rt - s_drop, sb),
                      cyl_pt(hw + 0.004, Rt - 0.010, sb - dt * 0.04), cyl_pt(hw - 0.018, outer_r, sb - dt * 0.04),
                      cyl_pt(hw * 0.54, outer_r, sb - dt * 0.04)]
            else:
                p0 = [cyl_pt(-hw * 0.54, outer_r, sa + dt * 0.04), cyl_pt(-hw + 0.018, outer_r, sa + dt * 0.04),
                      cyl_pt(-hw - 0.004, Rt - 0.010, sa + dt * 0.04), cyl_pt(-hw - 0.003, Rt - s_drop, sa),
                      cyl_pt(-hw * 0.54, Rt - 0.002, sa)]
                p1 = [cyl_pt(-hw * 0.54, outer_r, sb - dt * 0.04), cyl_pt(-hw + 0.018, outer_r, sb - dt * 0.04),
                      cyl_pt(-hw - 0.004, Rt - 0.010, sb - dt * 0.04), cyl_pt(-hw - 0.003, Rt - s_drop, sb),
                      cyl_pt(-hw * 0.54, Rt - 0.002, sb)]
            ab.add_loft([p0, p1], 'mat_tyre', close_ends=True)

    return make_mesh_object(name, ab.bm, ab.mats, smooth_deg=44.0, recalc_normals=True)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = os.path.abspath(argv[0]) if argv else os.path.abspath('./build/colorado_zr2')
    previews_dir = os.path.abspath(argv[1]) if len(argv) > 1 else os.path.abspath('./previews')
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(previews_dir, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)

    shell_obj = build_sculpted_body_shell()
    fascia_obj = build_front_fascia_and_trim()
    details_obj, glass_obj, hl_obj, tl_obj, ex_obj = build_greenhouse_and_details()

    bpy.ops.object.select_all(action='DESELECT')
    for o in (shell_obj, fascia_obj, details_obj, glass_obj):
        o.select_set(True)
    bpy.context.view_layer.objects.active = shell_obj
    bpy.ops.object.join()
    shell_obj.name = 'body'

    # Apply exact ZR2 ride-height lift (+0.031m / +1.22 in over Trail Boss) uniformly across all body, lamps & exhaust
    # meshes while keeping transforms frozen at identity!
    for o in (shell_obj, hl_obj, tl_obj, ex_obj):
        o.data.transform(Matrix.Translation((0.0, 0.0, DZ_BODY)))
        o.data.update()

    corners = [
        ('FL', +TRACK_HALF, Y_FRONT_AXLE, HUB_Z, True),
        ('FR', -TRACK_HALF, Y_FRONT_AXLE, HUB_Z, False),
        ('RL', +TRACK_HALF, Y_REAR_AXLE,  HUB_Z, True),
        ('RR', -TRACK_HALF, Y_REAR_AXLE,  HUB_Z, False),
    ]
    for tag, cx, cy, cz, is_left in corners:
        build_trail_boss_rim(f'Wheel_{tag}', cx, cy, cz, is_left=is_left)
        build_territory_mt_tyre(f'Tire_{tag}', cx, cy, cz, is_left=is_left)

    total_body = 0
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            t = sum(len(p.vertices) - 2 for p in o.data.polygons)
            print(f'[colorado_zr2] {o.name:18s}: {len(o.data.vertices):5d} verts, {t:5d} tris')
            if o.name.startswith(('body', 'exhaust')):
                total_body += t
    print(f'[colorado_zr2] TOTAL body+lamps+glass+exhaust: {total_body} tris')

    blend_path = os.path.join(previews_dir, 'colorado_zr2.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f'[colorado_zr2] saved {blend_path}')

    glb_path = os.path.join(out_dir, 'colorado_zr2.glb')
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', export_normals=True, export_materials='EXPORT')
    print(f'[colorado_zr2] exported {glb_path}')


if __name__ == '__main__':
    main()
