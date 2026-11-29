"""
oth-car-toolkit material conversion profile for the 2026 Chevy Colorado Z71.
- Keeps pristine native curved quad topology on LOD0 (NO destructive decimation on LOD0!)
- Blanks AO on GLASS and lamps so windshield & side windows are 100% crystal-clear dark glossy tint!
- Uses tight 0.28m automotive crease AO with clean floor so painted panels have silky smooth shading!
- Lower COLLIDER_FLOOR (0.415m) matching Z71's -0.0155m touring ride height vs Trail Boss.
"""
import sys
sys.path.insert(0, r'C:\ANTIGRAVITY\oth-colorado-trail-boss\tools\oth-car-toolkit\tools')
from pipeline import PAINT, TRIM, DARK, METAL, LENS, EMIT, REDLENS, AMBER, DETAIL, GLASS, TYRE, RIM, INTERIOR, OTHER

NAME = 'colorado_z71'
TEX = 2048

LOD0_TRIS = 24000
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
HIGH_BRAKE_Y = 1.63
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
    GLASS:   (0.020, 0.020, 0.025),
    EMIT:    (0.88,  0.88,  0.90),
    PAINT:   (0.82,  0.82,  0.82),   # Replaced by player's paint preset/picker (_zones R)
    TRIM:    (0.032, 0.034, 0.038),  # Replaced by player's trim preset/picker (_zones G)
    DARK:    (0.014, 0.015, 0.018),
    METAL:   (0.66,  0.68,  0.71),   # Bright machined Z71 wheel accents & satin chrome trim
    RIM:     (0.048, 0.052, 0.058),  # Dark Android / Gunmetal Z71 18" wheel pockets
    TYRE:    (0.025, 0.026, 0.029),
    REDLENS: (0.74,  0.020, 0.020),
    AMBER:   (0.92,  0.36,  0.015),
    DETAIL:  (0.76,  0.024, 0.024),  # Red recovery hooks & Z71 badge accents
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

PREVIEW_PAINT = (156, 22, 28)   # Radiant Red Tintcoat preview for Z71
PREVIEW_TRIM = (42, 44, 48)
PREVIEW_LENGTH = 2.6

COLLIDER_SLICES = 6
COLLIDER_FLOOR = 0.415
AO_WHEELS_APART = True
