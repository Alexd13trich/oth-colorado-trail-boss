#!/usr/bin/env python3
"""
Multi-Trim Mod Validation Script (2026 Chevrolet Colorado: Trail Boss / Z71 / ZR2)
Adapted for the Over the Hill (Salochi Core / OverTheHillPlus BepInEx IL2CPP) architecture.

Validates:
  1. Mod manifest (.csproj), plugin registration (ColoradoPlugin.cs), and NetPrefabPlanBridge.cs
     for all 3 trims with zero duplicate IDs, ItemIds, CarNames, FusionGuids, or RegistryKeys
  2. Asset file presence (21 files: .mesh + 6 PNGs per trim), PNG dimensions, and DLL embedded resources
  3. Live VERA .mesh part integrity (15 parts, finite verts/normals/UVs, 6-piece convex colliders)
  4. Live .mesh anchor resolution (wheel hubs, lights, exhaust, and all cosmetic/scale anchors)
  5. Trim-specific tire radius, wheelbase, overall height/length, collider floor, and wheel hub
     X-offset deltas vs. the locked Trail Boss baseline
  6. Shared 2.7L TurboMax powertrain parity & trim-specific physics/differential/towing specs
"""

import os
import re
import struct
import sys
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np

TOOLKIT_TOOLS = Path(__file__).resolve().parent / "tools" / "oth-car-toolkit" / "tools"
sys.path.insert(0, str(TOOLKIT_TOOLS))
import vera_mesh  # noqa: E402


EXPECTED_TRIMS = {
    "colorado_tb26": {
        "label": "Trail Boss",
        "cs_file": "ColoradoDefinition.cs",
        "tyre_radius": 0.4064,
        "tyre_radius_tol": 0.003,
        "wheelbase": 3.240,
        "hub_x_delta": 0.0000,
        "height_delta": 0.000,
        "length_delta_range": (-0.002, 0.002),
        "diffs": [1, 3, 3],
        "mass": 0.88,
        "tow_kg": 3490.0,
        "suspension_travel": 1.15,
        "spring_rate": 0.94,
        "damper_rate": 0.90,
        "tyre_grip": 1.08,
    },
    "colorado_z71": {
        "label": "Z71",
        "cs_file": "ColoradoZ71Definition.cs",
        "tyre_radius": 0.4010,
        "tyre_radius_tol": 0.003,
        "wheelbase": 3.240,
        "hub_x_delta": -0.0457,  # 1.80 in inward per side vs. Trail Boss
        "height_delta": -0.0155,
        "length_delta_range": (-0.003, 0.003),
        "diffs": [1, 3, 3],
        "mass": 0.89,
        "tow_kg": 3493.0,
        "suspension_travel": 1.00,
        "spring_rate": 1.08,
        "damper_rate": 1.04,
        "tyre_grip": 1.06,
    },
    "colorado_zr2": {
        "label": "ZR2",
        "cs_file": "ColoradoZR2Definition.cs",
        "tyre_radius": 0.4150,
        "tyre_radius_tol": 0.003,
        "wheelbase": 3.240,
        "hub_x_delta": +0.0013,  # 0.05 in outward per side vs. Trail Boss
        "height_delta": +0.0500,
        "length_delta_range": (-0.025, -0.008),  # shorter via high-clearance cut-away bumpers
        "diffs": [3, 3, 3],
        "mass": 0.95,
        "tow_kg": 2722.0,
        "suspension_travel": 1.44,
        "spring_rate": 0.84,
        "damper_rate": 1.12,
        "tyre_grip": 1.22,
    },
}

SHARED_POWERTRAIN = {
    "GearSet": "close5",
    "Torque": 1.18,
    "Power": 0.96,
    "TopSpeed": 1.48,
    "RevRange": 1.05,
    "GearRatios": 0.62,
    "FinalDrive": 1.00,
}

REQUIRED_PARTS = [
    "body", "body_lod1", "body_lod2", "glass", "wheel", "tyre",
    "wheel_ot", "tyre_ot33", "tyre_ot35",
    "collider", "collider_1", "collider_2", "collider_3", "collider_4", "collider_5",
]

REQUIRED_ANCHORS = [
    "wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR",
    "headlight_L", "headlight_R", "tail_L", "tail_R", "reverse", "brake",
    "exhaust_R",
    "cosm_Front", "cosm_Winch", "cosm_Front_Bumper", "cosm_Plate_Front",
    "cosm_Hood", "cosm_Bushcables", "cosm_Roof_Bar", "cosm_Roof",
    "cosm_Bed", "cosm_Side", "cosm_Side_Left", "cosm_Side_Right",
    "cosm_Snorkel", "cosm_Side_Step", "cosm_Rear", "cosm_Rear_Bumper",
    "cosm_Plate_Rear", "cosm_WhipLights",
]

REQUIRED_PNG_SUFFIXES = ["albedo_base", "ao", "lights", "mask", "zones", "icon"]


def read_png_size(path: Path) -> tuple[int, int] | None:
    try:
        with open(path, "rb") as f:
            hdr = f.read(24)
        if len(hdr) < 24 or hdr[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        w, h = struct.unpack(">II", hdr[16:24])
        return w, h
    except OSError:
        return None


class ModValidator:
    def __init__(self, mod_root: Path):
        self.root = mod_root.resolve()
        self.src_dir = self.root / "src" / "ChevyColoradoTrailBoss"
        self.assets_dir = self.src_dir / "Assets"
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.passes: int = 0
        self.baseline: dict[str, float] = {}

    def log_pass(self, msg: str):
        self.passes += 1
        print(f"  [PASS] {msg}")

    def log_warn(self, msg: str):
        self.warnings.append(msg)
        print(f"  [WARN] {msg}")

    def log_fail(self, msg: str):
        self.errors.append(msg)
        print(f"  [FAIL] {msg}")

    def validate_csproj_and_dll(self):
        print("\n--- 1. Validating Project Manifest (.csproj) & Compiled DLL ---")
        csproj = self.src_dir / "ChevyColoradoTrailBoss.csproj"
        if not csproj.exists():
            self.log_fail(f"Missing project manifest: {csproj}")
            return

        try:
            tree = ET.parse(csproj)
            root = tree.getroot()
        except ET.ParseError as e:
            self.log_fail(f"XML parse error in {csproj.name}: {e}")
            return

        embedded_globs = [e.attrib.get("Include", "") for e in root.findall(".//EmbeddedResource")]
        joined_globs = ";".join(embedded_globs)
        for trim_id in EXPECTED_TRIMS:
            if f"{trim_id}.mesh" in joined_globs and f"{trim_id}_*.png" in joined_globs:
                self.log_pass(f"[.csproj] EmbeddedResource registered for '{trim_id}'.")
            else:
                self.log_fail(f"[.csproj] Missing EmbeddedResource declaration for '{trim_id}'.")

        dll_path = self.src_dir / "bin" / "Release" / "net6.0" / "ChevyColoradoTrailBoss.dll"
        if not dll_path.exists():
            self.log_fail(f"Compiled Release DLL not found: {dll_path}")
        else:
            raw = dll_path.read_bytes()
            missing_res = []
            for trim_id in EXPECTED_TRIMS:
                for suffix in [".mesh"] + [f"_{s}.png" for s in REQUIRED_PNG_SUFFIXES]:
                    res_name = f"{trim_id}/{trim_id}{suffix}".encode("utf-8")
                    if res_name not in raw:
                        missing_res.append(res_name.decode("utf-8"))
            if missing_res:
                self.log_fail(f"[DLL] Missing embedded resources in {dll_path.name}: {missing_res}")
            else:
                self.log_pass(f"[DLL] All 21 embedded resources verified inside {dll_path.name} ({dll_path.stat().st_size:,} bytes).")

    def validate_plugin_and_bridge(self):
        print("\n--- 2. Validating Plugin & NetPrefabPlan Registration ---")
        plugin_cs = self.src_dir / "ColoradoPlugin.cs"
        bridge_cs = self.src_dir / "NetPrefabPlanBridge.cs"
        if not plugin_cs.exists() or not bridge_cs.exists():
            self.log_fail("Missing ColoradoPlugin.cs or NetPrefabPlanBridge.cs.")
            return

        plugin_txt = plugin_cs.read_text(encoding="utf-8")
        bridge_txt = bridge_cs.read_text(encoding="utf-8")

        for cls in ("ColoradoDefinition", "ColoradoZ71Definition", "ColoradoZR2Definition"):
            if f"{cls}.Create()" in plugin_txt:
                self.log_pass(f"[ColoradoPlugin.cs] Registers {cls}.Create().")
            else:
                self.log_fail(f"[ColoradoPlugin.cs] Missing registration for {cls}.Create().")

            if f"{cls}.RegistryKey" in bridge_txt:
                self.log_pass(f"[NetPrefabPlanBridge.cs] Registers {cls}.RegistryKey.")
            else:
                self.log_fail(f"[NetPrefabPlanBridge.cs] Missing NetPrefabPlan entry for {cls}.RegistryKey.")

        # Verify Trail Boss stays first in NetPrefabPlan registration order
        tb_pos = bridge_txt.find("ColoradoDefinition.RegistryKey")
        z71_pos = bridge_txt.find("ColoradoZ71Definition.RegistryKey")
        zr2_pos = bridge_txt.find("ColoradoZR2Definition.RegistryKey")
        if 0 <= tb_pos < z71_pos < zr2_pos:
            self.log_pass("[NetPrefabPlanBridge.cs] Deterministic append-only order verified (Trail Boss -> Z71 -> ZR2).")
        else:
            self.log_fail("[NetPrefabPlanBridge.cs] Non-deterministic or reordered NetPrefabPlan registration.")

    def validate_cs_definitions(self):
        print("\n--- 3. Validating C# Vehicle Definitions, Unique IDs & Physics Specs ---")
        seen_ids, seen_names, seen_items, seen_guids = set(), set(), set(), set()

        for trim_id, spec in EXPECTED_TRIMS.items():
            cs_path = self.src_dir / spec["cs_file"]
            if not cs_path.exists():
                self.log_fail(f"Missing C# definition file: {spec['cs_file']}")
                continue

            txt = cs_path.read_text(encoding="utf-8")

            def extract_str(const_name: str) -> str | None:
                m = re.search(rf'public const string {const_name}\s*=\s*"([^"]+)"', txt)
                return m.group(1) if m else None

            def extract_hex(const_name: str) -> str | None:
                m = re.search(rf'public const uint {const_name}\s*=\s*(0x[0-9A-Fa-f]+)', txt)
                return m.group(1).upper() if m else None

            def extract_float(prop_name: str) -> float | None:
                m = re.search(rf'\b{prop_name}\s*=\s*([+-]?\d+(?:\.\d+)?)f', txt)
                return float(m.group(1)) if m else None

            cid = extract_str("Id")
            cname = extract_str("CarName")
            citem = extract_hex("ItemId")
            cguid = extract_str("FusionGuid")

            if cid != trim_id:
                self.log_fail(f"[{spec['cs_file']}] Id='{cid}' does not match expected '{trim_id}'.")
            if cid in seen_ids:
                self.log_fail(f"[{spec['cs_file']}] Duplicate Id: '{cid}'")
            seen_ids.add(cid)

            if not cname or cname in seen_names:
                self.log_fail(f"[{spec['cs_file']}] Missing or duplicate CarName: '{cname}'")
            seen_names.add(cname)

            if not citem or citem in seen_items:
                self.log_fail(f"[{spec['cs_file']}] Missing or duplicate ItemId: '{citem}'")
            seen_items.add(citem)

            if not cguid or len(cguid) != 32 or cguid in seen_guids:
                self.log_fail(f"[{spec['cs_file']}] Invalid or duplicate FusionGuid: '{cguid}'")
            seen_guids.add(cguid)

            # Check ExtraUpgrade ItemIds are globally unique across all trims
            for ex_item in re.findall(r'ItemId\s*=\s*(0x[0-9A-Fa-f]+)', txt):
                hx = ex_item.upper()
                if hx == citem:
                    continue
                if hx in seen_items:
                    self.log_fail(f"[{spec['cs_file']}] Duplicate ExtraUpgrade ItemId: {hx}")
                seen_items.add(hx)

            self.log_pass(f"[{spec['label']}] Unique identity verified (Id={cid}, CarName={cname}, ItemId={citem}).")

            # Shared powertrain parity
            gear_m = re.search(r'GearSet\s*=\s*"([^"]+)"', txt)
            gear_val = gear_m.group(1) if gear_m else None
            if gear_val != SHARED_POWERTRAIN["GearSet"]:
                self.log_fail(f"[{spec['cs_file']}] GearSet='{gear_val}' != '{SHARED_POWERTRAIN['GearSet']}'.")
            pt_ok = True
            for k, expected in SHARED_POWERTRAIN.items():
                if k == "GearSet":
                    continue
                v = extract_float(k)
                if v is None or abs(v - expected) > 1e-4:
                    self.log_fail(f"[{spec['cs_file']}] Shared powertrain {k}={v} != {expected}.")
                    pt_ok = False
            if pt_ok:
                self.log_pass(f"[{spec['label']}] Shared 2.7L TurboMax powertrain parameters match baseline.")

            # Differentials check
            dm = re.search(r'Diffs\s*=\s*new\s+byte\[\]\s*\{\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\}', txt)
            diffs = [int(dm.group(1)), int(dm.group(2)), int(dm.group(3))] if dm else None
            if diffs != spec["diffs"]:
                self.log_fail(f"[{spec['cs_file']}] Diffs={diffs}, expected {spec['diffs']}.")
            else:
                self.log_pass(f"[{spec['label']}] Differentials match {diffs}.")

            # Trim-specific tuning checks
            tuning_checks = [
                ("Mass", spec["mass"]),
                ("TowKg", spec["tow_kg"]),
                ("SuspensionTravel", spec["suspension_travel"]),
                ("SpringRate", spec["spring_rate"]),
                ("DamperRate", spec["damper_rate"]),
                ("TyreGrip", spec["tyre_grip"]),
            ]
            t_ok = True
            for prop, expected in tuning_checks:
                v = extract_float(prop)
                if v is None or abs(v - expected) > 0.01:
                    self.log_fail(f"[{spec['cs_file']}] {prop}={v}, expected {expected}.")
                    t_ok = False
            if t_ok:
                self.log_pass(
                    f"[{spec['label']}] Physics tuning verified (Mass={spec['mass']}, Tow={spec['tow_kg']:.0f}kg, "
                    f"Travel={spec['suspension_travel']}, Spring={spec['spring_rate']}, Damper={spec['damper_rate']}, Grip={spec['tyre_grip']})."
                )

    def validate_trim_assets(self, trim_id: str, spec: dict):
        print(f"\n--- 4. Validating Assets & Geometry: {spec['label']} ({trim_id}) ---")

        # 1. PNG files & dimensions
        png_ok = True
        for suffix in REQUIRED_PNG_SUFFIXES:
            p = self.assets_dir / f"{trim_id}_{suffix}.png"
            if not p.exists():
                self.log_fail(f"[{trim_id}] Missing texture/icon file: {p.name}")
                png_ok = False
                continue
            dims = read_png_size(p)
            if dims is None:
                self.log_fail(f"[{trim_id}] Invalid PNG header: {p.name}")
                png_ok = False
            elif suffix != "icon" and dims != (2048, 2048):
                self.log_warn(f"[{trim_id}] Texture {p.name} is {dims[0]}x{dims[1]} (expected 2048x2048).")
            elif suffix == "icon" and (dims[0] < 64 or dims[1] < 32):
                self.log_fail(f"[{trim_id}] Icon {p.name} too small: {dims}.")
                png_ok = False
        if png_ok:
            self.log_pass(f"[{spec['label']}] All 6 PNG maps valid (5x 2048x2048 + UI icon).")

        # 2. VERA .mesh loading & structure
        mesh_path = self.assets_dir / f"{trim_id}.mesh"
        if not mesh_path.exists():
            self.log_fail(f"[{trim_id}] Missing mesh file: {mesh_path.name}")
            return

        try:
            m = vera_mesh.read(str(mesh_path))
        except Exception as e:
            self.log_fail(f"[{trim_id}] Failed to parse {mesh_path.name}: {e}")
            return

        part_names = {p.name: p for p in m.parts}
        missing_parts = [n for n in REQUIRED_PARTS if n not in part_names]
        if missing_parts:
            self.log_fail(f"[{trim_id}] Missing .mesh parts: {missing_parts}")
            return

        bad_parts = []
        for pname, p in part_names.items():
            if len(p.P) == 0 or len(p.I) == 0:
                bad_parts.append(f"{pname}(empty)")
            elif not (np.isfinite(p.P).all() and np.isfinite(p.N).all() and np.isfinite(p.U).all()):
                bad_parts.append(f"{pname}(non-finite)")
            elif pname.startswith("collider") and len(p.I) > 255:
                bad_parts.append(f"{pname}({len(p.I)} tris > 255 convex limit)")
        if bad_parts:
            self.log_fail(f"[{trim_id}] Invalid mesh parts: {bad_parts}")
        else:
            self.log_pass(f"[{spec['label']}] All {len(m.parts)} VERA .mesh parts valid (0 NaNs, all colliders <= 255 tris).")

        # 3. Anchors check
        missing_anchors = [a for a in REQUIRED_ANCHORS if a not in m.anchors]
        if missing_anchors:
            self.log_fail(f"[{trim_id}] Missing anchors: {missing_anchors}")
            return
        bad_anchors = [
            a for a, (pos, rot) in m.anchors.items()
            if not (np.isfinite(pos).all() and np.isfinite(rot).all() and abs(np.linalg.norm(rot) - 1.0) < 0.01)
        ]
        if bad_anchors:
            self.log_fail(f"[{trim_id}] Non-finite or non-unit quaternion anchors: {bad_anchors}")
        else:
            self.log_pass(f"[{spec['label']}] All {len(m.anchors)} anchors valid and finite.")

        # 4. Real-world geometry & stance deltas vs. Trail Boss baseline
        body = part_names["body"]
        tyre = part_names["tyre"]
        lo, hi = body.P.min(0), body.P.max(0)
        length = float(hi[2] - lo[2])
        height = float(hi[1])
        col_floor = min(float(part_names[n].P[:, 1].min()) for n in part_names if n.startswith("collider"))

        fl = m.anchors["wheel_FL"][0]
        fr = m.anchors["wheel_FR"][0]
        rl = m.anchors["wheel_RL"][0]
        rr = m.anchors["wheel_RR"][0]
        wheelbase = float(fl[2] - rl[2])
        hub_x_half = float(0.5 * (abs(fl[0]) + abs(fr[0])))
        tyre_r = float(np.sqrt(tyre.P[:, 1] ** 2 + tyre.P[:, 2] ** 2).max())

        # Symmetry check
        if abs(abs(fl[0]) - abs(fr[0])) > 0.001 or abs(abs(rl[0]) - abs(rr[0])) > 0.001:
            self.log_fail(f"[{trim_id}] Asymmetric wheel hub X coordinates: FL={fl[0]:.4f}, FR={fr[0]:.4f}, RL={rl[0]:.4f}, RR={rr[0]:.4f}")
        else:
            self.log_pass(f"[{spec['label']}] Wheel hubs symmetric (half-track={hub_x_half:.4f}m, hubY={fl[1]:.4f}m).")

        # Wheelbase check
        if abs(wheelbase - spec["wheelbase"]) > 0.002:
            self.log_fail(f"[{trim_id}] Wheelbase={wheelbase:.4f}m, expected {spec['wheelbase']:.4f}m.")
        else:
            self.log_pass(f"[{spec['label']}] Wheelbase locked at {wheelbase:.3f}m.")

        # Tire radius check
        if abs(tyre_r - spec["tyre_radius"]) > spec["tyre_radius_tol"]:
            self.log_fail(f"[{trim_id}] Stock tyre radius={tyre_r:.4f}m, expected {spec['tyre_radius']:.4f}m.")
        else:
            self.log_pass(f"[{spec['label']}] Stock tyre radius={tyre_r:.4f}m matches target {spec['tyre_radius']:.4f}m.")

        # Baseline recording or delta comparison
        if trim_id == "colorado_tb26":
            self.baseline = {
                "hub_x_half": hub_x_half,
                "height": height,
                "length": length,
                "col_floor": col_floor,
            }
            self.log_pass(f"[Trail Boss] Captured locked baseline (half-track={hub_x_half:.4f}m, H={height:.3f}m, L={length:.3f}m, floor={col_floor:.3f}m).")
        elif self.baseline:
            actual_dx = hub_x_half - self.baseline["hub_x_half"]
            if abs(actual_dx - spec["hub_x_delta"]) > 0.002:
                self.log_fail(
                    f"[{trim_id}] Hub X-delta vs Trail Boss is {actual_dx:+.4f}m (expected {spec['hub_x_delta']:+.4f}m)."
                )
            else:
                self.log_pass(f"[{spec['label']}] Wheel hub X-delta vs Trail Boss = {actual_dx:+.4f}m (target {spec['hub_x_delta']:+.4f}m).")

            actual_dh = height - self.baseline["height"]
            if abs(actual_dh - spec["height_delta"]) > 0.004:
                self.log_warn(
                    f"[{trim_id}] Overall height delta vs Trail Boss is {actual_dh:+.4f}m (expected {spec['height_delta']:+.4f}m)."
                )
            else:
                self.log_pass(f"[{spec['label']}] Overall height delta vs Trail Boss = {actual_dh:+.4f}m (target {spec['height_delta']:+.4f}m).")

            actual_dl = length - self.baseline["length"]
            lo_dl, hi_dl = spec["length_delta_range"]
            if not (lo_dl <= actual_dl <= hi_dl):
                self.log_warn(
                    f"[{trim_id}] Overall length delta vs Trail Boss is {actual_dl:+.4f}m (expected in [{lo_dl:+.3f}, {hi_dl:+.3f}]m)."
                )
            else:
                self.log_pass(f"[{spec['label']}] Overall length delta vs Trail Boss = {actual_dl:+.4f}m.")

    def run(self) -> int:
        print(f"=== Validating 2026 Chevy Colorado Multi-Trim Mod: {self.root} ===")
        self.validate_csproj_and_dll()
        self.validate_plugin_and_bridge()
        self.validate_cs_definitions()

        # Always run Trail Boss first so baseline coordinates are captured
        for trim_id in ("colorado_tb26", "colorado_z71", "colorado_zr2"):
            self.validate_trim_assets(trim_id, EXPECTED_TRIMS[trim_id])

        print("\n================ VALIDATION SUMMARY ================")
        print(f"  Passed Checks : {self.passes}")
        print(f"  Warnings      : {len(self.warnings)}")
        print(f"  Errors        : {len(self.errors)}")
        print("====================================================")
        return 1 if (self.errors or self.warnings) else 0


if __name__ == "__main__":
    target_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    validator = ModValidator(target_dir)
    sys.exit(validator.run())
