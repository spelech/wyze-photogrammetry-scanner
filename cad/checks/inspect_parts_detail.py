from pathlib import Path
from build123d import import_step, Face, GeomType

VENDOR = Path('cad/vendor')

def inspect_motor():
    motor = import_step(str(VENDOR / 'mcmaster_6627T91_nema17.step'))
    print('=== MOTOR 6627T91 ===')
    bb = motor.bounding_box()
    print(f'Motor bbox: min={bb.min}, max={bb.max}, size={bb.size}')
    # Find planar faces perpendicular to Z
    z_faces = [f for f in motor.faces() if abs(f.normal_at().Z) > 0.99]
    for i, f in enumerate(sorted(z_faces, key=lambda f: f.center().Z)):
        print(f'  Z-face {i}: Z={f.center().Z:.3f}, normal={f.normal_at()}, area={f.area:.2f}, geom={f.geom_type}')
    
    # Find cylindrical faces (holes, shaft, boss)
    cyls = [f for f in motor.faces() if f.geom_type == GeomType.CYLINDER]
    for i, c in enumerate(sorted(cyls, key=lambda f: f.radius)):
        normal = c.normal_at()
        center = c.center()
        print(f'  Cyl {i}: radius={c.radius:.3f} (D={c.radius*2:.3f}), center=({center.X:.2f},{center.Y:.2f},{center.Z:.2f}), normal=({normal.X:.2f},{normal.Y:.2f},{normal.Z:.2f})')

def inspect_bearing():
    bearing = import_step(str(VENDOR / 'mcmaster_6031K16_turntable.step'))
    print('\n=== TURNTABLE BEARING 6031K16 ===')
    bb = bearing.bounding_box()
    print(f'Bearing bbox: min={bb.min}, max={bb.max}, size={bb.size}')
    # Note: local axis in the STEP is Y (-3.94..3.94)
    y_faces = [f for f in bearing.faces() if abs(f.normal_at().Y) > 0.99]
    for i, f in enumerate(sorted(y_faces, key=lambda f: f.center().Y)):
        print(f'  Y-face {i}: Y={f.center().Y:.3f}, normal={f.normal_at()}, area={f.area:.2f}')
    
    cyls = [f for f in bearing.faces() if f.geom_type == GeomType.CYLINDER]
    for i, c in enumerate(sorted(cyls, key=lambda f: f.radius)):
        center = c.center()
        print(f'  Cyl {i}: radius={c.radius:.3f} (D={c.radius*2:.3f}), center=({center.X:.2f},{center.Y:.2f},{center.Z:.2f})')

inspect_motor()
inspect_bearing()
