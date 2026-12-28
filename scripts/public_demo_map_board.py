"""Sanitized public demo board for the Hermes showcase.

Not the private scene kit. No place names, no year, no real coastline.

Run with the defaults:

  blender --background --python scripts/public_demo_map_board.py

Or read camera and output settings from a scene JSON such as the public sample:

  blender --background --python scripts/public_demo_map_board.py -- \
      --episode docs/assets/sample-episode.json

With --episode, camera.name names the camera object, camera.lens_mm sets the
lens, and output.relpath (relative to the repo root) sets where the PNG goes.
Without --episode the script behaves as before and writes docs/assets/sample-board.png.
"""
import argparse
import json
import sys
from pathlib import Path

import bpy
import math

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets" / "sample-board.png"


def parse_args(argv=None):
    argv = list(sys.argv if argv is None else argv)
    # Blender puts script args after a "--" separator.
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Public demo map board")
    p.add_argument(
        "--episode",
        type=Path,
        default=None,
        help="scene JSON to read camera/output from, e.g. docs/assets/sample-episode.json",
    )
    return p.parse_args(argv)


def load_episode(path):
    """Read the fields this demo uses. Raises ValueError on a bad file."""
    path = Path(path)
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: top level must be an object")
    camera = data.get("camera")
    output = data.get("output")
    if not isinstance(camera, dict) or not isinstance(output, dict):
        raise ValueError(f"{path}: needs object fields 'camera' and 'output'")
    lens = camera.get("lens_mm", 35)
    if not isinstance(lens, (int, float)) or not 14 <= lens <= 200:
        raise ValueError(f"{path}: camera.lens_mm must be a number from 14 to 200")
    relpath = output.get("relpath")
    if not isinstance(relpath, str) or not relpath.strip():
        raise ValueError(f"{path}: output.relpath must be a non-empty string")
    out = Path(relpath)
    if out.is_absolute() or ".." in out.parts:
        raise ValueError(f"{path}: output.relpath must stay inside the repo")
    return {
        "episode_id": data.get("episode_id", ""),
        "camera_name": str(camera.get("name") or "Cam_Wide"),
        "lens_mm": float(lens),
        "out": ROOT / out,
    }


def mat(name, colour, roughness=0.72, specular=0.08):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    return m


def mesh_obj(name, verts, faces, location=(0.0, 0.0, 0.0)):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)
    return obj


def box(name, sx, sy, sz, location, material):
    dx, dy, dz = sx / 2.0, sy / 2.0, sz / 2.0
    verts = [
        (-dx, -dy, -dz), (dx, -dy, -dz), (dx, dy, -dz), (-dx, dy, -dz),
        (-dx, -dy, dz), (dx, -dy, dz), (dx, dy, dz), (-dx, dy, dz),
    ]
    faces = [
        (0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
        (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0),
    ]
    obj = mesh_obj(name, verts, faces, location)
    obj.data.materials.append(material)
    return obj


def island_mesh(name, material):
    # Abstract oval with a shallow bite. Not a real coast.
    n = 64
    top_z, bot_z = 0.13, 0.095
    ring = []
    for i in range(n):
        t = (i / n) * math.tau
        r = 1.85 + 0.22 * math.sin(2 * t) + 0.12 * math.cos(5 * t)
        if 0.48 < (t / math.tau) < 0.64:
            r *= 0.78
        ring.append((math.cos(t) * r, math.sin(t) * r * 0.80))
    verts = [(x, y, top_z) for x, y in ring]
    verts += [(x, y, bot_z) for x, y in ring]
    verts.append((0.0, 0.0, top_z + 0.04))
    centre = 2 * n
    faces = []
    for i in range(n):
        faces.append((centre, i, (i + 1) % n))
        a, b = i, (i + 1) % n
        faces.append((a, b, b + n, a + n))
    obj = mesh_obj(name, verts, faces)
    obj.data.materials.append(material)
    return obj


def mound(name, location, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, radius=1.0, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return obj


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for item in list(block):
            block.remove(item)


def add_label(text, location, size, material, rot_x):
    curve = bpy.data.curves.new("Label", type="FONT")
    curve.body = text
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    obj = bpy.data.objects.new("Label", curve)
    obj.location = location
    obj.rotation_euler = (rot_x, 0.0, 0.0)
    obj.data.materials.append(material)
    bpy.context.collection.objects.link(obj)
    return obj


def main():
    args = parse_args()
    episode = None
    if args.episode is not None:
        try:
            episode = load_episode(args.episode)
        except (OSError, ValueError) as e:
            print("EPISODE ERROR", e)
            sys.exit(1)
        print("EPISODE", args.episode, episode["episode_id"])
    out_path = episode["out"] if episode else OUT
    cam_name = episode["camera_name"] if episode else "Cam_Wide"
    lens_mm = episode["lens_mm"] if episode else 35

    clear_scene()
    scene = bpy.context.scene

    wood = mat("Wood", (0.22, 0.13, 0.07), roughness=0.82)
    parchment = mat("Parchment", (0.78, 0.70, 0.52), roughness=0.88)
    sea = mat("Sea", (0.22, 0.34, 0.36), roughness=0.55)
    turf = mat("Turf", (0.35, 0.38, 0.22), roughness=0.90)
    hill_m = mat("Hill", (0.42, 0.40, 0.28), roughness=0.86)
    ink = mat("Ink", (0.12, 0.09, 0.06), roughness=0.95)
    table = mat("Table", (0.10, 0.09, 0.08), roughness=0.70)

    box("Table", 9.0, 6.5, 0.12, (0.0, 0.0, -0.18), table)
    box("Board", 6.4, 4.3, 0.10, (0.0, 0.0, 0.0), wood)
    box("Page", 6.0, 4.0, 0.02, (0.0, 0.0, 0.07), parchment)
    box("Sea", 5.6, 3.6, 0.015, (0.0, 0.0, 0.09), sea)
    island = island_mesh("Island", turf)
    bpy.context.view_layer.objects.active = island
    island.select_set(True)
    bpy.ops.object.shade_smooth()
    island.select_set(False)
    mound("Hill_A", (0.22, 0.12, 0.13), (0.78, 0.58, 0.28), hill_m)
    mound("Hill_B", (-0.52, -0.28, 0.13), (0.48, 0.38, 0.18), hill_m)
    add_label("SANITIZED DEMO", (0.0, -1.55, 0.14), 0.22, ink, 0.0)

    cam_data = bpy.data.cameras.new(cam_name)
    cam_data.lens = lens_mm
    cam = bpy.data.objects.new(cam_name, cam_data)
    cam.location = (0.0, -6.4, 4.6)
    cam.rotation_euler = (math.radians(52), 0.0, 0.0)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    def lamp(name, type_, loc, energy, size, colour):
        data = bpy.data.lights.new(name, type_)
        data.energy = energy
        data.color = colour
        if type_ == "AREA":
            data.size = size
        obj = bpy.data.objects.new(name, data)
        obj.location = loc
        bpy.context.collection.objects.link(obj)
        return obj

    lamp("Key", "AREA", (3.2, -3.4, 5.2), 420, 2.4, (1.00, 0.96, 0.88))
    lamp("Fill", "AREA", (-3.8, -1.2, 3.4), 90, 3.2, (0.75, 0.84, 1.00))
    lamp("Rim", "AREA", (0.2, 4.0, 3.8), 60, 1.8, (1.00, 0.93, 0.80))

    world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.08, 0.08, 0.09, 1.0)
    bg.inputs[1].default_value = 0.35
    scene.world = world

    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 80
    scene.render.filepath = str(out_path)
    scene.render.film_transparent = False

    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 32

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print("WROTE", out_path)


if __name__ == "__main__":
    main()
