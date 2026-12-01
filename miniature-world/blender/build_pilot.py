"""
MADI Miniature World Studio - procedural 3D pilot scene.
Creates a stylized miniature village, cottage, rabbit and tiny builders.
Run with:
  blender -b --python build_pilot.py -- --end-frame 119 --output-dir output
"""
import bpy
import math
import os
import sys
from mathutils import Vector

def cli_args():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    result = {"end_frame": 119, "output_dir": "output"}
    i = 0
    while i < len(args):
        if args[i] == "--end-frame" and i + 1 < len(args):
            result["end_frame"] = int(args[i + 1]); i += 2
        elif args[i] == "--output-dir" and i + 1 < len(args):
            result["output_dir"] = args[i + 1]; i += 2
        else:
            i += 1
    return result

def material(name, color, roughness=0.72):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    return m

def assign(obj, mat):
    obj.data.materials.append(mat)
    return obj

def cube(name, loc, scale, mat, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("Soft rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return assign(o, mat)

def uv(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.shade_smooth()
    return assign(o, mat)

def cylinder(name, loc, radius, depth, mat, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth,
                                        location=loc, rotation=rotation)
    o = bpy.context.object
    o.name = name
    bevel = o.modifiers.new("Soft edges", "BEVEL")
    bevel.width = 0.035
    bevel.segments = 2
    o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return assign(o, mat)

def point_camera(camera, target):
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

def make_worker(name, x, y, shirt, helmet, mats):
    skin, dark = mats["skin"], mats["dark"]
    parts = []
    parts.append(uv(name+"_head", (x, y, 1.52), (0.28,0.25,0.30), skin))
    parts.append(uv(name+"_body", (x, y, 1.02), (0.30,0.22,0.40), shirt))
    parts.append(uv(name+"_helmet", (x, y, 1.82), (0.31,0.28,0.13), helmet))
    parts.append(cylinder(name+"_helmet_brim", (x,y,1.77), 0.32, 0.045, helmet))
    for side in (-1,1):
        parts.append(cylinder(name+"_leg", (x+side*0.13,y,0.57), 0.075, 0.38, dark))
        parts.append(uv(name+"_boot", (x+side*0.13,y-0.07,0.38), (0.12,0.17,0.08), dark))
        parts.append(cylinder(name+"_arm", (x+side*0.34,y,1.04), 0.075, 0.42, skin,
                              rotation=(0,side*0.35,side*0.15)))
    # Simple eyes facing camera
    for side in (-1,1):
        parts.append(uv(name+"_eye", (x+side*0.095,y-0.235,1.56), (0.035,0.025,0.055), dark))
    return parts

def animate_group(objects, end_frame, dx=0.7):
    for obj in objects:
        start = obj.location.copy()
        obj.location.x = start.x - dx
        obj.keyframe_insert(data_path="location", frame=1)
        obj.location.x = start.x
        obj.keyframe_insert(data_path="location", frame=max(2, end_frame//2))
        obj.location.x = start.x + dx
        obj.keyframe_insert(data_path="location", frame=end_frame)
        if obj.animation_data and obj.animation_data.action:
            for fc in obj.animation_data.action.fcurves:
                for key in fc.keyframe_points:
                    key.interpolation = "BEZIER"

def build_scene(end_frame, output_dir):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials,):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

    mats = {
      "grass": material("Meadow green", (0.18,0.39,0.19)),
      "hill": material("Hill green", (0.28,0.49,0.24)),
      "wood": material("Warm timber", (0.38,0.19,0.09)),
      "roof": material("Terracotta roof", (0.55,0.16,0.10)),
      "cream": material("Cottage cream", (0.91,0.72,0.47)),
      "leaf": material("Leaf green", (0.10,0.32,0.12)),
      "trunk": material("Tree bark", (0.25,0.12,0.06)),
      "skin": material("Warm character skin", (0.92,0.63,0.43)),
      "blue": material("Milo blue overalls", (0.10,0.29,0.66)),
      "orange": material("Luna orange jacket", (0.91,0.32,0.08)),
      "yellow": material("Safety yellow", (1.0,0.66,0.06)),
      "dark": material("Boots and eyes", (0.045,0.055,0.07)),
      "white": material("Rabbit white", (0.94,0.92,0.85)),
      "pink": material("Rabbit pink", (0.95,0.48,0.52)),
      "window": material("Window warm glow", (1.0,0.65,0.20), 0.3),
      "stone": material("Path stones", (0.42,0.43,0.38))
    }

    # Ground and rolling hills
    cube("Village meadow", (0,0,-0.18), (24,18,0.35), mats["grass"], 0.2)
    for x,y,s in [(-8,5,2.0),(7,6,2.3),(-7,-4,1.7),(8,-3,2.0)]:
        uv("Soft distant hill", (x,y,0.1), (s*1.8,s,1.0), mats["hill"])

    # Cottage
    cube("Cottage walls", (1.8,0.8,1.05), (3.0,2.5,2.1), mats["cream"], 0.10)
    # Roof as two sloped blocks
    roof1 = cube("Roof left", (1.8,-0.02,2.35), (1.85,2.9,0.25), mats["roof"], 0.06)
    roof1.rotation_euler[1] = math.radians(-34)
    roof2 = cube("Roof right", (2.75,0.02,2.35), (1.85,2.9,0.25), mats["roof"], 0.06)
    roof2.rotation_euler[1] = math.radians(34)
    cube("Front door", (1.8,-0.47,0.72), (0.58,0.08,1.35), mats["wood"], 0.04)
    uv("Door knob", (2.0,-0.53,0.72), (0.045,0.035,0.045), mats["yellow"])
    for wx in (0.85,2.75):
        cube("Window frame", (wx,-0.49,1.35), (0.62,0.08,0.62), mats["wood"], 0.03)
        cube("Window glass", (wx,-0.545,1.35), (0.47,0.025,0.47), mats["window"], 0.02)
        cube("Window cross vertical", (wx,-0.57,1.35), (0.035,0.025,0.48), mats["wood"], 0.01)
        cube("Window cross horizontal", (wx,-0.57,1.35), (0.48,0.025,0.035), mats["wood"], 0.01)

    # Miniature trees
    for x,y,s in [(-4,1,1.0),(-5,-2,0.85),(5,3,1.1),(6,-1,0.9),(-1,5,0.8)]:
        cylinder("Tree trunk", (x,y,0.65*s), 0.16*s, 1.3*s, mats["trunk"])
        uv("Tree crown", (x,y,1.65*s), (0.85*s,0.8*s,1.0*s), mats["leaf"])
        uv("Tree crown highlight", (x-0.28*s,y-0.15,1.95*s), (0.48*s,0.45*s,0.52*s), mats["hill"])

    # Curving stepping-stone path
    for i in range(9):
        x = -2.0 + i*0.43
        y = -1.7 - 0.18*math.sin(i*0.5)
        cube("Stepping stone", (x,y,0.02), (0.34,0.27,0.08), mats["stone"], 0.06)

    # Small timber pile
    for i in range(4):
        cylinder("Stacked timber", (-2.8+i*0.08,-0.8,0.30+i*0.13), 0.10, 1.2,
                 mats["wood"], rotation=(0,math.pi/2,math.pi/2))

    # Characters: two builders and Pip the rabbit
    milo = make_worker("Milo", -2.3, -2.2, mats["blue"], mats["yellow"], mats)
    luna = make_worker("Luna", -3.6, -2.0, mats["orange"], mats["yellow"], mats)
    # Rabbit body, head and upright ears
    uv("Pip body", (3.9,-1.9,0.48), (0.38,0.28,0.42), mats["white"])
    uv("Pip head", (3.9,-2.08,1.02), (0.34,0.30,0.34), mats["white"])
    for side in (-1,1):
        ear = uv("Pip ear", (3.9+side*0.16,-2.06,1.48), (0.11,0.13,0.39), mats["white"])
        ear.rotation_euler[1] = side*0.16
        uv("Pip inner ear", (3.9+side*0.16,-2.19,1.48), (0.055,0.025,0.29), mats["pink"])
        uv("Pip eye", (3.9+side*0.13,-2.35,1.08), (0.035,0.025,0.045), mats["dark"])
    uv("Pip nose", (3.9,-2.38,0.98), (0.055,0.035,0.04), mats["pink"])

    # Animate workers moving toward the cottage
    animate_group(milo, end_frame, 0.45)
    animate_group(luna, end_frame, 0.35)

    # Lighting and camera
    world = bpy.context.scene.world or bpy.data.worlds.new("Soft blue world")
    bpy.context.scene.world = world
    world.color = (0.12,0.16,0.22)
    bpy.ops.object.light_add(type="AREA", location=(-5,-7,11))
    key = bpy.context.object
    key.name = "Large softbox sunlight"
    key.data.energy = 1700
    key.data.shape = "DISK"
    key.data.size = 8
    bpy.ops.object.light_add(type="AREA", location=(6,3,7))
    fill = bpy.context.object
    fill.name = "Warm rim light"
    fill.data.energy = 950
    fill.data.size = 6

    bpy.ops.object.camera_add(location=(10,-17,11))
    camera = bpy.context.object
    camera.name = "Miniature World Camera"
    point_camera(camera, (0,0,1.1))
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 16.5
    bpy.context.scene.camera = camera
    camera.data.lens = 50

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 32
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = end_frame
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.compression = 20

    os.makedirs(os.path.join(output_dir, "frames"), exist_ok=True)
    scene.render.filepath = os.path.join(output_dir, "frames", "frame_")
    scene.camera.data.dof.use_dof = True
    scene.camera.data.dof.focus_distance = 18
    scene.camera.data.dof.aperture_fstop = 8

    # Save the editable Blender project alongside the image sequence.
    os.makedirs(output_dir, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(output_dir, "tiny_builders.blend"))
    bpy.context.scene.frame_set(1)
    bpy.ops.render.render(animation=True)

if __name__ == "__main__":
    opts = cli_args()
    build_scene(opts["end_frame"], opts["output_dir"])
