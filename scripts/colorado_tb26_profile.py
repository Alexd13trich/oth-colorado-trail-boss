"""
oth-car-toolkit material conversion profile for the v3 2026 Chevy Colorado Trail Boss.
- Keeps pristine native curved quad topology on LOD0 (NO destructive decimation on LOD0!)
- Blanks AO on GLASS and lamps so windshield & side windows are 100% crystal-clear dark glossy tint!
- Uses tight 0.28m automotive crease AO with clean floor so painted panels have silky smooth shading!
"""
import sys
sys.path.insert(0, r'C:\ANTIGRAVITY\oth-colorado-trail-boss\tools\oth-car-toolkit\tools')
from pipeline import PAINT, TRIM, DARK, METAL, LENS, EMIT, REDLENS, AMBER, DETAIL, GLASS, TYRE, RIM, INTERIOR, OTHER

NAME = 'colorado_tb26'
TEX = 2048

# Keep pristine native curved topology for LOD0 (zero decimation artifacts on curves!), crisp LOD1 & LOD2
LOD0_TRIS = 22000
LOD_TRIS = [7500, 3200]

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
HIGH_BRAKE_Y = 1.65
LAMP_MIN_X = 0.25

CLASS_RULES = [
    ('OT_Machined', METAL), ('OT_Gunmetal', RIM), ('OT_Black', DARK), ('OT_Tyre', TYRE),
    ('mat_headlight_emit', EMIT), ('mat_fog_emit', EMIT),
    ('mat_chmsl_emit', EMIT), ('mat_reverse_emit', EMIT),
    ('mat_redlens', REDLENS), ('mat_amber', AMBER),
    ('mat_tow_red', DETAIL),
    ('mat_body', PAINT), ('mat_trim', TRIM), ('mat_dark', DARK),
    ('mat_metal', METAL), ('mat_glass', GLASS),
    ('mat_rim_black', RIM), ('mat_tyre', TYRE),
]

ALBEDO_OVERRIDE = {
    GLASS:   (0.020, 0.020, 0.025),  # Exact Tacoma3 dark glossy neutral-slate automotive glass!
    EMIT:    (0.88,  0.88,  0.90),
    PAINT:   (0.82,  0.82,  0.82),   # Replaced by player's paint preset/picker (_zones R)
    TRIM:    (0.028, 0.029, 0.032),  # Replaced by player's trim preset/picker (_zones G)
    DARK:    (0.014, 0.015, 0.018),
    METAL:   (0.62,  0.64,  0.66),
    RIM:     (0.022, 0.022, 0.026),
    TYRE:    (0.025, 0.026, 0.029),
    REDLENS: (0.74,  0.020, 0.020),
    AMBER:   (0.92,  0.36,  0.015),
    DETAIL:  (0.74,  0.024, 0.024),
}

# Give PAINT and TRIM generous 2048x2048 texture resolution (matching Tacoma3's crispness!)
UV_PRIORITY = {
    'glass': 0.35,
    'wheel': 0.55, 'tyre': 0.55,
    'wheel_ot': 0.50, 'tyre_ot33': 0.45, 'tyre_ot35': 0.45,
}
CLASS_UV_WEIGHT = {DARK: 0.30, TRIM: 0.80}
UV_MARGINS = (2.0, 1.5, 1.0, 0.5, 0.0)

# Tight, clean automotive crease AO (no flat grey blobs on open body panels; crystal-clear spotless glass!)
AO_DISTANCE = 0.28
AO_SAMPLES = 40
AO_BLANK_CLASSES = (GLASS,)
AO_FLOOR = {PAINT: 0.78, TRIM: 0.48}

OFFROAD_WHEELS = {'tyres': [(33, 12.5), (35, 12.5)]}

PREVIEW_PAINT = (26, 28, 32)
PREVIEW_TRIM = (48, 50, 56)
PREVIEW_LENGTH = 2.6

COLLIDER_SLICES = 6
COLLIDER_FLOOR = 0.430
AO_WHEELS_APART = True
