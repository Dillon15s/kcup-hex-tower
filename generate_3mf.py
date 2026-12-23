#!/usr/bin/env python3
"""Generate a watertight, Bambu Lab P1S-ready .3mf for the hexagonal K-Cup pod tower.

Specs:
- Pod format: standard Keurig K-Cup (Ø51.5 mm rim × 44.5 mm depth)
- Capacity: 6 sides × 4 K-Cups = 24 pods (max single-piece stack for P1S 256 mm Z)
- Overall size: Ø152.0 mm beveled fixed pedestal base × 222.8 mm tall (zero hardware)
- Hollow 0%-infill core: 3.0 mm walls, 3.2 mm solid floor, 45° self-supporting tapered
  ceiling closing to a 14.0 mm flat inner bridge, capped by a 3.0 mm solid flat top
- Smooth edges: R2.2 mm outer rail fillets, R0.8 mm inner lip fillets, R5.0 mm base
  shoulder fillet, 1.5 mm foot bevel, 2.0 mm top hex bevel, continuous 8.0 mm top
  lead-in flare
"""

import math
import zipfile
from pathlib import Path
import numpy as np
import manifold3d as m3d
import trimesh


# ===== Parametric Dimensions (mm) =====
SIDES = 6
POD_RIM_D = 51.5
POD_DEPTH = 44.5
CHANNEL_W = 53.0       # 0.75 mm clearance per side on Ø51.5 mm rim
LIP_OPENING = 46.2     # clears ~45.0 mm body; 2.65 mm rim capture per side
FLARE_OPENING = 50.8   # top mouth opens +2.3 mm per side (stays cleanly inside 53.0 mm channel)
FLARE_H = 8.0          # continuous ruled loft height at top of each rail
RAIL_WALL = 3.2
SLOT_DEPTH = 3.5       # fits foil, compostable & reusable K-Cup flanges
LIP_T = 3.0
RAIL_R_OUT = 2.2       # smooth outer vertical rail fillet
RAIL_R_IN = 0.6        # soft inner retaining lip fillet

HEX_SIDE = 62.5        # flat face width (leaves 1.55 mm corner margin per edge)
CORE_WALL = 3.0        # hollow chamber wall thickness
BASE_D = 152.0         # circular pedestal diameter
BASE_H = 10.0          # pedestal outer height
BASE_FLOOR = 3.2       # solid flat inner floor thickness (16 layers @ 0.2 mm)
FOOT_BEVEL = 1.5       # anti-elephant-foot chamfer at Z = 0
SHOULDER_R = 5.0       # smooth rounded upper shoulder on circular base

TOP_THICK = 3.0        # solid closed flat top cap
TOP_BEVEL = 2.0        # chamfer around top hexagon perimeter
INNER_BRIDGE_AP = 7.0  # 14.0 mm flat-to-flat inner apex bridge (easy on P1S)

SLOT_FLOOR_Z = 12.0    # bottom stop ledge height above build plate
POD_PITCH = 52.2       # 51.5 + 0.7 mm vertical rim clearance
ROWS = 4               # 4 K-Cups per side -> 24 pods total
TOP_CLEAR = 2.0
TOWER_H = SLOT_FLOOR_Z + ROWS * POD_PITCH + TOP_CLEAR  # 222.8 mm

APOTHEM = HEX_SIDE * math.sqrt(3) / 2.0                # 54.1266 mm
INNER_APOTHEM = APOTHEM - CORE_WALL                    # 51.1266 mm
TAPER_RISE = INNER_APOTHEM - INNER_BRIDGE_AP           # 44.1266 mm (exact 45°)
TAPER_START_Z = TOWER_H - TOP_THICK - TAPER_RISE       # 175.6734 mm
RAIL_OUTER_W = CHANNEL_W + 2 * RAIL_WALL               # 59.4 mm


def to_manifold(vertices: np.ndarray, faces: np.ndarray) -> m3d.Manifold:
    """Create a Manifold solid from numpy vertices/faces (auto-oriented)."""
    mesh = m3d.Mesh(
        vert_properties=np.ascontiguousarray(vertices, dtype=np.float32),
        tri_verts=np.ascontiguousarray(faces, dtype=np.uint32),
    )
    solid = m3d.Manifold(mesh)
    if solid.is_empty():
        raise RuntimeError("Generated empty manifold mesh.")
    return solid


def hex_ring_2d(apothem: float) -> np.ndarray:
    """Regular hexagon 2D points (CCW) with flat faces perpendicular to 30, 90, 150... deg (+Y is a flat face!)."""
    r = apothem / (math.sqrt(3) / 2.0)
    angles = [math.radians(60 * i) for i in range(6)]
    return np.array([[r * math.cos(a), r * math.sin(a)] for a in angles], dtype=np.float64)


def hex_frustum(ap0: float, ap1: float, z0: float, z1: float) -> m3d.Manifold:
    """Watertight hexagonal frustum from ap0 at z0 to ap1 at z1."""
    b = hex_ring_2d(ap0)
    t = hex_ring_2d(ap1)
    verts = np.vstack([
        np.column_stack([b, np.full(6, z0)]),
        np.column_stack([t, np.full(6, z1)]),
        [[0.0, 0.0, z0], [0.0, 0.0, z1]],
    ])
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        # Side quad (outward CCW)
        faces.append([i, j, 6 + j])
        faces.append([i, 6 + j, 6 + i])
        # Bottom cap (-Z)
        faces.append([12, j, i])
        # Top cap (+Z)
        faces.append([13, 6 + i, 6 + j])
    return to_manifold(verts, np.array(faces, dtype=np.uint32))


def build_base_solid(segs: int = 96) -> m3d.Manifold:
    """Revolved beveled circular pedestal base with smooth R5.0 mm upper shoulder."""
    r_b = BASE_D / 2.0
    prof = [
        (r_b - FOOT_BEVEL, 0.0),
        (r_b, FOOT_BEVEL),
        (r_b, BASE_H - SHOULDER_R),
    ]
    n_arc = 12
    for k in range(1, n_arc + 1):
        ang = (k / n_arc) * (math.pi / 2.0)
        r = (r_b - SHOULDER_R) + math.cos(ang) * SHOULDER_R
        z = (BASE_H - SHOULDER_R) + math.sin(ang) * SHOULDER_R
        prof.append((r, z))
    # Tuck inside hex core cleanly
    prof.append((r_b - SHOULDER_R - 4.0, BASE_H))
    return m3d.Manifold.revolve(m3d.CrossSection([[(0.0, 0.0)] + prof + [(0.0, BASE_H)]]), segs)


def left_rail_2d(lip_half: float, outer_half: float, ch_half: float,
                 y_back: float, y_slot: float, y_front: float,
                 r_out: float, r_in: float) -> np.ndarray:
    """CCW 2D cross-section of left L-rail in local (x, y) where y points outward."""
    pts = [
        (-outer_half, y_back),
        (-ch_half, y_back),
        (-ch_half, y_slot),
    ]
    # Inner back lip corner (soft R0.8)
    for k in range(6):
        a = -math.pi / 2.0 + (k / 5.0) * (math.pi / 2.0)
        pts.append((-lip_half - r_in + math.cos(a) * r_in,
                    y_slot + r_in + math.sin(a) * r_in))
    # Inner front lip corner (soft R0.8)
    for k in range(6):
        a = (k / 5.0) * (math.pi / 2.0)
        pts.append((-lip_half - r_in + math.cos(a) * r_in,
                    y_front - r_in + math.sin(a) * r_in))
    # Outer front vertical corner (smooth R2.2 fillet)
    for k in range(10):
        a = math.pi / 2.0 + (k / 9.0) * (math.pi / 2.0)
        pts.append((-outer_half + r_out + math.cos(a) * r_out,
                    y_front - r_out + math.sin(a) * r_out))
    return np.array(pts, dtype=np.float64)


def loft_closed_2d(p0: np.ndarray, p1: np.ndarray, z0: float, z1: float) -> m3d.Manifold:
    """Watertight ruled loft between two matching CCW 2D polygons at z0 and z1."""
    assert p0.shape == p1.shape
    n = len(p0)
    c0 = p0.mean(axis=0)
    c1 = p1.mean(axis=0)
    verts = np.vstack([
        np.column_stack([p0, np.full(n, z0)]),
        np.column_stack([p1, np.full(n, z1)]),
        [[c0[0], c0[1], z0], [c1[0], c1[1], z1]],
    ])
    faces = []
    bc, tc = 2 * n, 2 * n + 1
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j])
        faces.append([i, n + j, n + i])
        faces.append([bc, j, i])
        faces.append([tc, n + i, n + j])
    return to_manifold(verts, np.array(faces, dtype=np.uint32))


def rounded_plinth_2d(outer_half: float, y_back: float, y_front: float, r_out: float) -> np.ndarray:
    """CCW rounded-front solid bottom stop plinth footprint."""
    pts = [(-outer_half, y_back), (outer_half, y_back)]
    for k in range(10):
        a = (k / 9.0) * (math.pi / 2.0)
        pts.append((outer_half - r_out + math.cos(a) * r_out,
                    y_front - r_out + math.sin(a) * r_out))
    for k in range(10):
        a = math.pi / 2.0 + (k / 9.0) * (math.pi / 2.0)
        pts.append((-outer_half + r_out + math.cos(a) * r_out,
                    y_front - r_out + math.sin(a) * r_out))
    return np.array(pts, dtype=np.float64)


def build_single_face_rail() -> m3d.Manifold:
    """Build one face's left/right filleted L-rails + flared lead-in + solid bottom stop."""
    ch_half = CHANNEL_W / 2.0
    lip_half = LIP_OPENING / 2.0
    flare_half = FLARE_OPENING / 2.0
    outer_half = RAIL_OUTER_W / 2.0
    y_back = APOTHEM - 1.2           # embed 1.2 mm into hex wall for clean boolean union
    y_slot = APOTHEM + SLOT_DEPTH
    y_front = y_slot + LIP_T

    # Solid bottom stop plinth from inside base (Z=8.5) up to SLOT_FLOOR_Z (12.0)
    plinth_pts = rounded_plinth_2d(outer_half, y_back, y_front, RAIL_R_OUT)
    plinth = loft_closed_2d(plinth_pts, plinth_pts, 8.5, SLOT_FLOOR_Z)

    # Lower straight vertical rails (exact continuous fillets)
    l_bot = left_rail_2d(lip_half, outer_half, ch_half, y_back, y_slot, y_front, RAIL_R_OUT, RAIL_R_IN)
    l_top = left_rail_2d(flare_half, outer_half, ch_half, y_back, y_slot, y_front, RAIL_R_OUT, RAIL_R_IN)

    # Mirror across X=0 and reverse winding to keep CCW!
    r_bot = np.column_stack([-l_bot[:, 0], l_bot[:, 1]])[::-1]
    r_top = np.column_stack([-l_top[:, 0], l_top[:, 1]])[::-1]

    # Embed rail base 0.2 mm into plinth top for rock-solid boolean overlap
    z_mid = TOWER_H - FLARE_H
    left_main = loft_closed_2d(l_bot, l_bot, SLOT_FLOOR_Z - 0.2, z_mid)
    left_flare = loft_closed_2d(l_bot, l_top, z_mid - 0.05, TOWER_H)
    right_main = loft_closed_2d(r_bot, r_bot, SLOT_FLOOR_Z - 0.2, z_mid)
    right_flare = loft_closed_2d(r_bot, r_top, z_mid - 0.05, TOWER_H)

    return plinth + left_main + left_flare + right_main + right_flare


def build_tower_manifold() -> m3d.Manifold:
    """Assemble full watertight K-Cup hexagonal tower via exact Manifold booleans."""
    base = build_base_solid(96)

    # Outer hex core with 2.0 mm chamfered closed flat top
    core_main = hex_frustum(APOTHEM, APOTHEM, 0.5, TOWER_H - TOP_BEVEL)
    core_top = hex_frustum(APOTHEM, APOTHEM - TOP_BEVEL, TOWER_H - TOP_BEVEL - 0.05, TOWER_H)
    outer = base + core_main + core_top

    # Hollow 0%-infill center cavity with exact 45° self-supporting tapered ceiling
    cav_main = hex_frustum(INNER_APOTHEM, INNER_APOTHEM, BASE_FLOOR, TAPER_START_Z)
    cav_roof = hex_frustum(INNER_APOTHEM, INNER_BRIDGE_AP, TAPER_START_Z - 0.05, TOWER_H - TOP_THICK)
    shell = outer - (cav_main + cav_roof)

    # Add all 6 rounded rail pairs (face normal aligned with local +Y rotated by 60° steps)
    rail_proto = build_single_face_rail()
    for i in range(SIDES):
        shell = shell + rail_proto.rotate([0.0, 0.0, i * 60.0])

    return shell


def export_bambu_3mf(tm: trimesh.Trimesh, out_path: Path) -> None:
    """Write a clean millimeter-unit 3MF archive compatible with Bambu Studio / OrcaSlicer."""
    verts = tm.vertices
    faces = tm.faces

    vert_xml = "\n".join(f'          <vertex x="{v[0]:.4f}" y="{v[1]:.4f}" z="{v[2]:.4f}" />' for v in verts)
    tri_xml = "\n".join(f'          <triangle v1="{f[0]}" v2="{f[1]}" v3="{f[2]}" />' for f in faces)

    model_xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
  <metadata name="Title">Hexagonal K-Cup Pod Tower (24 Pods, 0% Infill, P1S)</metadata>
  <metadata name="Designer">Dillon15s</metadata>
  <metadata name="Description">6-sided hexagonal Keurig K-Cup tower (4 pods/side = 24 pods, 222.8 mm tall). Hollow core with 45-degree self-supporting tapered ceiling, closed 3.0 mm flat top, 3.2 mm solid floor, smooth R2.2 mm rail fillets, zero supports, zero hardware.</metadata>
  <resources>
    <object id="1" name="KCup_Hex_Tower_24pod_P1S" type="model">
      <mesh>
        <vertices>
{vert_xml}
        </vertices>
        <triangles>
{tri_xml}
        </triangles>
      </mesh>
    </object>
  </resources>
  <build>
    <item objectid="1" transform="1 0 0 0 1 0 0 0 1 128 128 0" />
  </build>
</model>
'''

    content_types = '''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml" />
  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml" />
</Types>
'''

    rels = '''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" />
</Relationships>
'''

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("3D/3dmodel.model", model_xml)


def main() -> None:
    out_path = Path(__file__).resolve().parent / "kcup-hex-tower-24pod-p1s.3mf"
    print("Building exact Manifold CSG solid...")
    solid = build_tower_manifold()

    out_mesh = solid.to_mesh()
    verts = np.asarray(out_mesh.vert_properties[:, :3], dtype=np.float64)
    faces = np.asarray(out_mesh.tri_verts, dtype=np.int64)
    tm = trimesh.Trimesh(vertices=verts, faces=faces, process=False)

    # Verify bounds, watertightness, volume, and P1S fit
    extents = tm.extents
    bounds = tm.bounds
    vol_cm3 = solid.volume() / 1000.0
    body_count = len(solid.decompose())

    print(f"Manifold status:    {solid.status()}")
    print(f"Triangles:          {len(tm.faces):,}")
    print(f"Vertices:           {len(tm.vertices):,}")
    print(f"Watertight:         {tm.is_watertight}")
    print(f"Winding consistent: {tm.is_winding_consistent}")
    print(f"Euler number:       {tm.euler_number} (4 = outer shell + sealed inner hollow cavity)")
    print(f"Solid bodies:       {body_count}")
    print(f"Bounds Z:           {bounds[0,2]:.3f} .. {bounds[1,2]:.3f} mm")
    print(f"Extents (X×Y×Z):    {extents[0]:.2f} × {extents[1]:.2f} × {extents[2]:.2f} mm")
    print(f"Geometric volume:   {vol_cm3:.1f} cm³ (top roof wedge prints hollow @ 0% infill)")
    print(f"Est. PLA (0% inf):  ~415–465 g (at 4–6 wall loops, 0.20 mm layers)")
    print(f"45° inner taper:    Z = {TAPER_START_Z:.2f} .. {TOWER_H - TOP_THICK:.2f} mm (rise {TAPER_RISE:.2f} mm)")

    assert str(solid.status()) == "Error.NoError" or "No error" in str(solid.status()), f"Manifold error: {solid.status()}"
    assert tm.is_watertight, "ERROR: Mesh is NOT watertight!"
    assert tm.is_winding_consistent, "ERROR: Winding is NOT consistent!"
    assert tm.euler_number == 4, f"ERROR: Expected Euler=4 (closed hollow vessel), got {tm.euler_number}"
    assert body_count == 1, f"ERROR: Expected 1 body, got {body_count}"
    assert extents[0] <= 256 and extents[1] <= 256 and extents[2] <= 256, "ERROR: Exceeds P1S 256³ build volume!"

    export_bambu_3mf(tm, out_path)
    print(f"\nExported: {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
