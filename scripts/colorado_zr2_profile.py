"""
oth-car-toolkit material conversion profile for the 2026 Chevy Colorado ZR2.
- Keeps pristine native curved quad topology on LOD0 (NO destructive decimation on LOD0!)
- Blanks AO on GLASS and lamps so windshield & side windows are 100% crystal-clear dark glossy tint!
- Uses tight 0.28m automotive crease AO with clean floor so painted panels have silky smooth shading!
- Raised COLLIDER_FLOOR (0.460m) matching ZR2's +0.031m suspension & tire lift vs Trail Boss.
"""
import sys
sys.path.insert(0, r'C:\ANTIGRAVITY\oth-colorado-trail-boss\tools\oth-car-toolkit\tools')
from pipeline import PAINT, TRIM, DARK, METAL, LENS, EMIT, REDLENS, AMBER, DETAIL, GLASS, TYRE, RIM, INTERIOR, OTHER

NAME = 'colorado_zr2'
TEX = 2048

LOD0_TRIS = 26000
LOD_TRIS = [7800, 3400]

FRONT_OBJECT = 'body_headlights'
REAR_OBJECT = 'body_taillights'
TYRE_PREFIX = 'Tire'
WHEEL_PREFIX = 'Wheel'
CORNERS = ('FL', 'FR', 'RL', 'RR')
LAMP_OBJECTS = ('body_headlights', 'body_taillights')
NO_LENS_OBJECTS = ()
MATERIAL_SWAPS = []
DROP_OBJECTS = ()
EXHAUST_OBJECT = 'exhaust_pipe'
HIGH_BRAKE_Y = 1.68
LAMP_MIN_X = 0.25

CLASS_RULES = [
    ('OT_Machined', METAL), ('OT_Gunmetal', RIM), ('OT_Black', DARK), ('OT_Tyre', TYRE),
    ('mat_headlight_emit', EMIT), ('mat_fog_emit', EMIT),
    ('mat_chmsl_emit', EMIT), ('mat_reverse_emit', EMIT),
    ('mat_redlens', REDLENS), ('mat_amber', AMBER),
    ('mat_tow_red', DETAIL),
    ('mat_dssv_gold', OTHER),  # Anodized gold/bronze Multimatic DSSV damper reservoirs (distinct visual pop!)
    ('mat_body', PAINT), ('mat_trim', TRIM), ('mat_dark', DARK),
    ('mat_metal', METAL), ('mat_glass', GLASS),
    ('mat_rim_black', RIM), ('mat_tyre', TYRE),
]

ALBEDO_OVERRIDE = {
    GLASS:   (0.020, 0.020, 0.025),
    EMIT:    (0.88,  0.88,  0.90),
    PAINT:   (0.82,  0.82,  0.82),   # Replaced by player's paint preset/picker (_zones R)
    TRIM:    (0.026, 0.028, 0.032),  # Replaced by player's trim preset/picker (_zones G)
    DARK:    (0.014, 0.015, 0.018),
    METAL:   (0.68,  0.70,  0.73),   # Exposed aluminum front skid plate, Flowtie frame & beadlock ring
    RIM:     (0.024, 0.026, 0.030),  # Satin-black 17" ZR2 beadlock-capable wheel body
    TYRE:    (0.025, 0.026, 0.029),
    REDLENS: (0.74,  0.020, 0.020),
    AMBER:   (0.92,  0.42,  0.020),
    DETAIL:  (0.78,  0.024, 0.024),  # Red ZR2 badges & recovery hooks
    OTHER:   (0.78,  0.54,  0.12),   # Anodized gold Multimatic DSSV spool-valve damper reservoirs
}

UV_PRIORITY = {
    'glass': 0.35,
    'wheel': 0.55, 'tyre': 0.55,
    'wheel_ot': 0.50, 'tyre_ot33': 0.45, 'tyre_ot35': 0.45,
}
CLASS_UV_WEIGHT = {DARK: 0.30, TRIM: 0.80}
UV_MARGINS = (2.0, 1.5, 1.0, 0.5, 0.0)

AO_DISTANCE = 0.28
AO_SAMPLES = 40
AO_BLANK_CLASSES = (GLASS,)
AO_FLOOR = {PAINT: 0.78, TRIM: 0.48}

OFFROAD_WHEELS = {'tyres': [(33, 12.5), (35, 12.5)]}

PREVIEW_PAINT = (166, 152, 124)  # Sand Dune Metallic preview for ZR2
PREVIEW_TRIM = (36, 38, 42)
PREVIEW_LENGTH = 2.6

COLLIDER_SLICES = 6
COLLIDER_FLOOR = 0.460
AO_WHEELS_APART = True
