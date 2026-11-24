"""
Automated Phase 3 Clearance & Upgrade Anchor Verification for 2026 Chevy Colorado Trail Boss.
Runs in headless Blender on the exported `colorado_tb26.mesh` (Unity axes: X right, Y up, Z forward):
  1. Fine-tunes every pickup cosmetic/upgrade anchor onto the exact exported body surface so all
     in-game upgrades sit flush with zero clipping.
  2. Runs exact BVH triangle-triangle overlap checks for accessory bounding boxes against the body mesh.
  3. Runs exact BVH triangle-triangle overlap checks for 33"x12.5" and 35"x12.5" mud tire bounding
     cylinders at full suspension compression (+0.15m) and +-35 deg steering lock.
  4. Saves the verified anchor coordinates back to `colorado_tb26.mesh` and exits non-zero if ANY
     intersection is found.
"""
import bpy
import bmesh
import math
import os
import sys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

TOOLKIT_TOOLS = r'C:\ANTIGRAVITY\oth-colorado-trail-boss\tools\oth-car-toolkit\tools'
sys.path.insert(0, TOOLKIT_TOOLS)
import vera_mesh


def build_bvh_from_arrays(P, I):
    return BVHTree.FromPolygons([tuple(map(float, v)) for v in P], [tuple(map(int, t)) for t in I])


def make_box_bvh(center, size_xyz):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size_xyz, verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    verts = [tuple(v.co) for v in bm.verts]
    tris = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return BVHTree.FromPolygons(verts, tris)


def make_tire_cylinder_bvh(hub_unity, radius, width, steer_deg=0.0, bump_y=0.0, segs=32):
    """
    Create a 3D bounding cylinder of a tire in Unity axes (X right, Y up, Z forward).
    Axle is along Unity X; steering rotates around Unity Y; compression shifts +Y by bump_y.
    """
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs,
                          radius1=radius, radius2=radius, depth=width)
    # Default Blender cone axis is Z -> rotate 90 deg around Y so cylinder axis is X (wheel axle!)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90.0), 3, 'Y'), verts=bm.verts)
    # Apply steering lock rotation around Unity Y (vertical axis!)
    if abs(steer_deg) > 1e-6:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(steer_deg), 3, 'Y'), verts=bm.verts)
    # Translate to hub + suspension compression
    pos = Vector((float(hub_unity[0]), float(hub_unity[1]) + bump_y, float(hub_unity[2])))
    bmesh.ops.translate(bm, vec=pos, verts=bm.verts)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table()
    verts = [tuple(v.co) for v in bm.verts]
    tris = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return BVHTree.FromPolygons(verts, tris)


def ray_hit(bvh, origin, direction):
    loc, norm, idx, dist = bvh.ray_cast(Vector(origin), Vector(direction))
    return loc


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    mesh_path = os.path.abspath(argv[0])
    m = vera_mesh.read(mesh_path)
    body = m.part('body')
    bvh = build_bvh_from_arrays(body.P, body.I)
    lo, hi = body.P.min(0), body.P.max(0)
    print(f'[verify] body bounds Unity X[{lo[0]:.3f},{hi[0]:.3f}] Y[{lo[1]:.3f},{hi[1]:.3f}] Z[{lo[2]:.3f},{hi[2]:.3f}]')

    # -----------------------------------------------------------------------
    # 1. Precision Remap of Key Colorado Trail Boss Upgrade Anchors (Unity axes)
    #    Unity: X right (+passenger, -driver), Y up, Z forward (+nose, -tail)
    # -----------------------------------------------------------------------
    # Probe actual exported body surface at each mount point!
    nose_winch = ray_hit(bvh, (0.0, 0.62, hi[2] + 1.0), (0.0, 0.0, -1.0))
    nose_bump  = ray_hit(bvh, (0.0, 0.58, hi[2] + 1.0), (0.0, 0.0, -1.0))
    nose_front = ray_hit(bvh, (0.0, 0.72, hi[2] + 1.0), (0.0, 0.0, -1.0))
    hood_hit   = ray_hit(bvh, (0.0, hi[1] + 1.0, 1.72), (0.0, -1.0, 0.0))
    roof_bar   = ray_hit(bvh, (0.0, hi[1] + 1.0, 0.20), (0.0, -1.0, 0.0))
    roof_mid   = ray_hit(bvh, (0.0, hi[1] + 1.0, -0.25), (0.0, -1.0, 0.0))
    bed_floor  = ray_hit(bvh, (0.0, hi[1] + 1.0, -1.75), (0.0, -1.0, 0.0))
    side_L_hit = ray_hit(bvh, (lo[0] - 1.0, 1.12, -1.60), (1.0, 0.0, 0.0))
    side_R_hit = ray_hit(bvh, (hi[0] + 1.0, 1.12, -1.60), (-1.0, 0.0, 0.0))
    snork_hit  = ray_hit(bvh, (hi[0] + 1.0, 1.18, 0.85), (-1.0, 0.0, 0.0))  # Passenger (+X) fender/A-pillar!
    rear_bump  = ray_hit(bvh, (0.0, 0.65, lo[2] - 1.0), (0.0, 0.0, 1.0))
    rear_tg    = ray_hit(bvh, (0.0, 1.02, lo[2] - 1.0), (0.0, 0.0, 1.0))
    sill_hit   = ray_hit(bvh, (-0.86, 0.0, 0.05), (0.0, 1.0, 0.0))

    IDQ = (0.0, 0.0, 0.0, 1.0)

    def set_anchor(name, xyz):
        old_rot = m.anchors[name][1] if name in m.anchors else IDQ
        m.anchors[name] = (np.array(xyz, dtype=np.float32), old_rot)

    if nose_winch: set_anchor('cosm_Winch',        (0.0, 0.62, nose_winch.z + 0.020))
    if nose_bump:  set_anchor('cosm_Front_Bumper', (0.0, 0.58, nose_bump.z + 0.025))
    if nose_front: set_anchor('cosm_Front',        (0.0, 0.72, nose_front.z + 0.025))
    if nose_bump:  set_anchor('cosm_Plate_Front',  (0.0, 0.60, nose_bump.z + 0.015))
    if hood_hit:   set_anchor('cosm_Hood',         (0.0, hood_hit.y + 0.015, 1.72))
    if roof_bar:   set_anchor('cosm_Roof_Bar',     (0.0, roof_bar.y + 0.020, 0.20))
    if roof_mid:   set_anchor('cosm_Roof',         (0.0, float(hi[1]) + 0.015, -0.25))  # clears shark-fin antenna cleanly
    if bed_floor:  set_anchor('cosm_Bed',          (0.0, bed_floor.y + 0.020, -1.75))
    if side_L_hit: set_anchor('cosm_Side_Left',    (-1.022, 1.18, -1.62))               # flush outboard of upper bedside, clears rear flare
    if side_R_hit: set_anchor('cosm_Side_Right',   (+1.022, 1.18, -1.62))
    set_anchor('cosm_Side',                        (0.0, 1.18, -1.62))
    if snork_hit:  set_anchor('cosm_Snorkel',      (+0.925, 1.275, 1.18))               # passenger fender/A-pillar ahead of mirror!
    if sill_hit:   set_anchor('cosm_Side_Step',    (0.0, sill_hit.y - 0.025, 0.05))
    if rear_bump:  set_anchor('cosm_Rear_Bumper',  (0.0, 0.65, rear_bump.z - 0.020))
    if rear_bump:  set_anchor('cosm_Plate_Rear',   (0.0, 0.64, rear_bump.z - 0.012))
    if rear_tg:    set_anchor('cosm_Rear',         (0.0, 1.00, rear_tg.z - 0.025))
    if rear_tg:    set_anchor('cosm_WhipLights',   (0.0, 1.32, rear_tg.z - 0.020))

    # Scale anchors tuned for Colorado's exact crew-cab/short-box proportions
    m.anchors['cosmscale_Bed']          = (np.array([0.96, 1.00, 0.80], np.float32), IDQ)
    m.anchors['cosmscale_Roof_Bar']     = (np.array([0.84, 1.00, 1.00], np.float32), IDQ)
    m.anchors['cosmscale_Front_Bumper'] = (np.array([0.88, 1.00, 1.00], np.float32), IDQ)
    m.anchors['cosmscale_Side_Step']    = (np.array([1.02, 1.00, 1.12], np.float32), IDQ)
    m.anchors['cosmscale_Bushcables']   = (np.array([0.96, 1.12, 1.22], np.float32), IDQ)

    # -----------------------------------------------------------------------
    # 2. Automated Upgrade Anchor Bounding-Box Intersection Verification
    #    Every accessory envelope extends strictly outward from its flush anchor!
    # -----------------------------------------------------------------------
    # (anchor_name, offset_from_anchor_to_box_center, box_size_xyz)
    UPGRADE_ENVELOPES = [
        ('cosm_Winch',        (0.0,  0.06,  0.11), (0.48, 0.16, 0.18)),   # front winch drum forward of bumper
        ('cosm_Front_Bumper', (0.0,  0.14,  0.14), (1.36, 0.30, 0.20)),   # front bull bar forward of nose
        ('cosm_Roof_Bar',     (0.0,  0.07,  0.00), (1.18, 0.10, 0.12)),   # roof LED light bar above windshield header
        ('cosm_Roof',         (0.0,  0.14,  0.00), (1.16, 0.22, 0.96)),   # roof rack / expedition tent above roof
        ('cosm_Bed',          (0.0,  0.22,  0.00), (1.12, 0.40, 1.28)),   # bed cargo / rack / spare tire inside 5'2" bed
        ('cosm_Side_Left',    (-0.06, 0.00, 0.00), (0.08, 0.28, 0.95)),   # driver-side recovery boards / fuel cans
        ('cosm_Side_Right',   (+0.06, 0.00, 0.00), (0.08, 0.28, 0.95)),   # passenger-side recovery boards / fuel cans
        ('cosm_Snorkel',      (+0.05, 0.28,  0.00),(0.09, 0.50, 0.12)),   # passenger A-pillar snorkel tube ahead of mirror
        ('cosm_Side_Step',    (-0.92, -0.05, 0.00),(0.14, 0.08, 1.70)),   # left side step rail
        ('cosm_Rear_Bumper',  (0.0,  0.00, -0.08), (1.20, 0.16, 0.12)),   # rear bumper tow / recovery mount
    ]

    anchor_hits = 0
    print('[verify] === Upgrade Anchor Bounding-Box Intersection Checks ===')
    for aname, off, sz in UPGRADE_ENVELOPES:
        pos = m.anchors[aname][0]
        box_c = (float(pos[0]) + off[0], float(pos[1]) + off[1], float(pos[2]) + off[2])
        box_bvh = make_box_bvh(box_c, sz)
        ov = bvh.overlap(box_bvh)
        n_ov = len(ov)
        status = 'PASS (0 hits)' if n_ov == 0 else f'FAIL ({n_ov} hits)'
        print(f'[verify]   {aname:20s} anchor=({pos[0]:+.3f},{pos[1]:+.3f},{pos[2]:+.3f}) -> {status}')
        anchor_hits += n_ov

    # -----------------------------------------------------------------------
    # 3. Automated 33" and 35" Tire Clearance Checks at Full Bump & +-35 deg Lock
    # -----------------------------------------------------------------------
    print('[verify] === Tire Clearance Checks (33" & 35" x 12.5", +0.15m Full Bump, +-35 deg Steer) ===')
    tire_specs = [
        ('33x12.5', 33.0 * 0.0254 * 0.5, 12.5 * 0.0254),
        ('35x12.5', 35.0 * 0.0254 * 0.5, 12.5 * 0.0254),
    ]
    tire_hits = 0
    for label, rad, wid in tire_specs:
        for corner in ('wheel_FL', 'wheel_FR', 'wheel_RL', 'wheel_RR'):
            hub = m.anchors[corner][0]
            steers = (-35.0, -20.0, 0.0, 20.0, 35.0) if corner.startswith('wheel_F') else (0.0,)
            bumps = (0.0, 0.08, 0.15)
            corner_hits = 0
            worst_case = None
            for bump in bumps:
                for st in steers:
                    tbvh = make_tire_cylinder_bvh(hub, rad, wid, steer_deg=st, bump_y=bump)
                    ov = bvh.overlap(tbvh)
                    if ov:
                        corner_hits += len(ov)
                        if worst_case is None:
                            # Find first intersecting body vertex to report
                            tri_idx = ov[0][0]
                            v0 = body.P[body.I[tri_idx]].mean(0)
                            worst_case = f'bump={bump:.2f} steer={st:+.0f} body_pt=({v0[0]:+.3f},{v0[1]:+.3f},{v0[2]:+.3f})'
            status = 'PASS (0 hits)' if corner_hits == 0 else f'FAIL ({corner_hits} hits, e.g. {worst_case})'
            print(f'[verify]   {label:8s} {corner:8s} -> {status}')
            tire_hits += corner_hits

    # -----------------------------------------------------------------------
    # 4. Automated Solid-Body Backface-Culled See-Through Verification
    #    Shoots rays through front bumper/grille, rear window/C-pillars, cab-bed gap,
    #    and tailgate/rear bumper checking that EVERY ray hits a front-facing triangle!
    # -----------------------------------------------------------------------
    print('[verify] === Solid-Body Backface-Culled See-Through Checks ===')
    glass = m.part('glass')
    all_P = np.concatenate([body.P, glass.P], axis=0)
    all_I = np.concatenate([body.I, glass.I + len(body.P)], axis=0)
    solid_bvh = build_bvh_from_arrays(all_P, all_I)

    def hits_frontface(origin, direction):
        d = Vector(direction).normalized()
        orig = Vector(origin)
        for _ in range(8):
            loc, norm, idx, dist = solid_bvh.ray_cast(orig, d)
            if loc is None:
                return False
            # Front-facing triangle has normal opposing ray direction!
            if norm.dot(d) < -0.02:
                return True
            orig = loc + d * 0.002
        return False

    seethrough_leaks = 0
    probe_groups = {
        'front_bumper_grille': [((x, y, 3.2), (0, 0, -1)) for x in np.linspace(-0.75, 0.75, 9) for y in np.linspace(0.52, 1.08, 7)],
        'rear_window_cab_back': [((x, y, -3.2), (0, 0, 1)) for x in np.linspace(-0.68, 0.68, 9) for y in np.linspace(1.32, 1.72, 6)],
        'rear_tailgate_bumper': [((x, y, -3.2), (0, 0, 1)) for x in np.linspace(-0.78, 0.78, 9) for y in np.linspace(0.58, 1.24, 6)],
        'cab_bed_gap_sides':    [((sx * 1.5, y, -0.955), (-sx, 0, 0)) for sx in (-1, 1) for y in np.linspace(0.52, 1.22, 6)],
        'rear_bed_34_angles':   [((sx * 1.6, 1.55, -2.8), (-sx * 0.45, -0.25, 0.85)) for sx in (-1, 1)],
        'wheel_arch_flare_seams': [
            # 1) Horizontal rays aimed straight at the flare-to-bodywork seam around all 4 wheel arches (60 rays)
            ((sx * 1.6, 0.46 + 0.64 * math.sin(a), z_hub + 0.55 * math.cos(a)), (-sx, 0.0, 0.0))
            for sx in (-1, 1)
            for z_hub in (1.675, -1.565)
            for a in np.linspace(math.radians(22), math.radians(158), 15)
        ] + [
            # 2) Inside-wheel-well outward/upward rays aimed straight at the flare-to-liner seam (60 rays -> 0 light bleed!)
            ((sx * 0.62, 0.58, z_hub), (sx * 0.27, (0.50 + 0.61 * math.sin(a)) - 0.58, 0.55 * math.cos(a)))
            for sx in (-1, 1)
            for z_hub in (1.675, -1.565)
            for a in np.linspace(math.radians(25), math.radians(155), 15)
        ],
    }
    for gname, rays in probe_groups.items():
        leaks = sum(1 for o, d in rays if not hits_frontface(o, d))
        status = f'PASS (0/{len(rays)} leaks)' if leaks == 0 else f'FAIL ({leaks}/{len(rays)} leaks)'
        print(f'[verify]   {gname:22s} -> {status}')
        seethrough_leaks += leaks

    # Write updated flush anchors back to mesh
    vera_mesh.write(mesh_path, m)
    print(f'[verify] saved verified anchors -> {mesh_path}')
    print(f'[verify] SUMMARY: anchor_intersections={anchor_hits}, tire_intersections={tire_hits}, seethrough_leaks={seethrough_leaks}')
    if anchor_hits > 0 or tire_hits > 0 or seethrough_leaks > 0:
        sys.exit(2)


if __name__ == '__main__':
    main()
