import json
import math
import os
from pathlib import Path

import bpy

ROOT = Path(__file__).parent
BUILD = ROOT / "build"
TEX_DIR = BUILD / "textures"
FRAMES_DIR = BUILD / "frames"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load_image(name: str, colorspace: str = "sRGB"):
    path = TEX_DIR / name
    img = bpy.data.images.load(str(path), check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def make_pbr_mat(name: str, prefix: str | None = None, base_color=(0.8, 0.8, 0.8, 1.0),
                 metallic=0.0, roughness=0.4, sss=0.0, transmission=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if prefix and (TEX_DIR / f"{prefix}_albedo.png").exists():
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        alb = nt.nodes.new("ShaderNodeTexImage")
        alb.image = load_image(f"{prefix}_albedo.png", "sRGB")
        nt.links.new(tex_coord.outputs["UV"], alb.inputs["Vector"])

        ao_tex = nt.nodes.new("ShaderNodeTexImage")
        ao_tex.image = load_image(f"{prefix}_ao.png", "Non-Color")
        nt.links.new(tex_coord.outputs["UV"], ao_tex.inputs["Vector"])

        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.65
        nt.links.new(alb.outputs["Color"], mix_ao.inputs[6])
        nt.links.new(ao_tex.outputs["Color"], mix_ao.inputs[7])
        nt.links.new(mix_ao.outputs[2], bsdf.inputs["Base Color"])

        rgh = nt.nodes.new("ShaderNodeTexImage")
        rgh.image = load_image(f"{prefix}_roughness.png", "Non-Color")
        nt.links.new(tex_coord.outputs["UV"], rgh.inputs["Vector"])
        nt.links.new(rgh.outputs["Color"], bsdf.inputs["Roughness"])

        nrm_tex = nt.nodes.new("ShaderNodeTexImage")
        nrm_tex.image = load_image(f"{prefix}_normal.png", "Non-Color")
        nt.links.new(tex_coord.outputs["UV"], nrm_tex.inputs["Vector"])
        nrm_map = nt.nodes.new("ShaderNodeNormalMap")
        nrm_map.inputs["Strength"].default_value = 0.9
        nt.links.new(nrm_tex.outputs["Color"], nrm_map.inputs["Color"])
        nt.links.new(nrm_map.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = base_color

    return mat


def setup_world_and_render(scene, fps: int, res_x: int, res_y: int, total_frames: int, engine: str, samples: int):
    scene.render.engine = engine
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(FRAMES_DIR / "frame_")
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.45

    if engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 6
        scene.cycles.diffuse_bounces = 3
        scene.cycles.glossy_bounces = 3
        scene.cycles.transmission_bounces = 4

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.15

    world = bpy.data.worlds.new("SunsetWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.35
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = load_image("sunset_sky.png", "sRGB")
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    scene.use_nodes = True
    cnt = scene.node_tree
    cnt.nodes.clear()
    rl = cnt.nodes.new("CompositorNodeRLayers")
    glare = cnt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "MEDIUM"
    glare.threshold = 1.05
    glare.size = 7
    cb = cnt.nodes.new("CompositorNodeColorBalance")
    cb.correction_method = "LIFT_GAMMA_GAIN"
    cb.lift = (0.98, 0.99, 1.02)
    cb.gamma = (1.02, 1.01, 0.99)
    cb.gain = (1.05, 1.01, 0.96)
    comp = cnt.nodes.new("CompositorNodeComposite")
    cnt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    cnt.links.new(glare.outputs["Image"], cb.inputs["Image"])
    cnt.links.new(cb.outputs["Image"], comp.inputs["Image"])


def add_box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    return obj


def add_sphere(name, loc, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc, radius=radius, segments=24, ring_count=16)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def build_character(name: str, x_pos: float, y_pos: float, suit_color, accent_color, has_glasses=False, has_mustache=False):
    root = bpy.data.objects.new(f"{name}_Root", None)
    bpy.context.collection.objects.link(root)
    root.location = (x_pos, y_pos, 0.0)

    skin_mat = make_pbr_mat(f"{name}_Skin", base_color=(0.94, 0.78, 0.65, 1.0), roughness=0.45, sss=0.22)
    suit_mat = make_pbr_mat(f"{name}_Suit", base_color=suit_color, roughness=0.58)
    acc_mat = make_pbr_mat(f"{name}_Acc", base_color=accent_color, roughness=0.35, metallic=0.15)
    dark_mat = make_pbr_mat(f"{name}_Dark", base_color=(0.06, 0.07, 0.09, 1.0), roughness=0.25)

    def parent(obj):
        obj.parent = root
        return obj

    parent(add_box(f"{name}_LegL", (-0.18, 0, 0.45), (0.12, 0.12, 0.45), dark_mat))
    parent(add_box(f"{name}_LegR", (0.18, 0, 0.45), (0.12, 0.12, 0.45), dark_mat))
    parent(add_box(f"{name}_Torso", (0, 0, 1.28), (0.36, 0.22, 0.48), suit_mat))
    parent(add_box(f"{name}_Tie", (0, -0.23, 1.32), (0.06, 0.02, 0.30), acc_mat))
    arm_l = parent(add_box(f"{name}_ArmL", (-0.48, 0, 1.30), (0.10, 0.10, 0.40), suit_mat))
    arm_r = parent(add_box(f"{name}_ArmR", (0.48, 0, 1.30), (0.10, 0.10, 0.40), suit_mat))
    parent(add_sphere(f"{name}_Head", (0, 0, 2.08), 0.36, skin_mat))
    parent(add_sphere(f"{name}_EyeL", (-0.12, -0.32, 2.15), 0.055, dark_mat))
    parent(add_sphere(f"{name}_EyeR", (0.12, -0.32, 2.15), 0.055, dark_mat))
    mouth = parent(add_box(f"{name}_Mouth", (0, -0.34, 1.96), (0.11, 0.03, 0.03), dark_mat))
    if has_glasses:
        parent(add_box(f"{name}_GlassL", (-0.12, -0.36, 2.15), (0.10, 0.02, 0.07), dark_mat))
        parent(add_box(f"{name}_GlassR", (0.12, -0.36, 2.15), (0.10, 0.02, 0.07), dark_mat))
    if has_mustache:
        parent(add_box(f"{name}_Mustache", (0, -0.35, 2.03), (0.16, 0.03, 0.035), dark_mat))

    return {"root": root, "arm_l": arm_l, "arm_r": arm_r, "mouth": mouth}


def build_stage_set():
    marble = make_pbr_mat("AirportMarble", prefix="marble", metallic=0.05, roughness=0.14)
    wood = make_pbr_mat("OfficeWood", prefix="wood", roughness=0.32)
    cork = make_pbr_mat("CorkBoard", prefix="cork", roughness=0.86)
    world_map = make_pbr_mat("WorldMap", prefix="world_map", roughness=0.45)
    gold = make_pbr_mat("GoldPass", prefix="gold_card", metallic=0.88, roughness=0.16, emission=(1.0, 0.78, 0.25, 1.0), emission_strength=0.45)
    glass = make_pbr_mat("TerminalGlass", base_color=(0.75, 0.88, 1.0, 1.0), roughness=0.05, transmission=0.82)
    red_glow = make_pbr_mat("RedString", base_color=(0.95, 0.16, 0.18, 1.0), emission=(1.0, 0.15, 0.18, 1.0), emission_strength=3.5)
    cyan_glow = make_pbr_mat("RouteArc", base_color=(0.15, 0.92, 1.0, 1.0), emission=(0.15, 0.95, 1.0, 1.0), emission_strength=4.2)

    add_box("Floor_Marble", (0, 0, -0.05), (18, 18, 0.05), marble)
    add_box("Terminal_Window", (0, 4.8, 3.6), (12, 0.08, 3.6), glass)
    add_box("Office_Desk", (0, -0.9, 0.55), (1.8, 0.55, 0.55), wood)
    gold_card = add_box("Gold_Card_Prop", (-0.65, -0.55, 1.55), (0.34, 0.02, 0.22), gold)
    add_box("Map_Board", (18, 1.5, 2.2), (2.8, 0.08, 2.8), world_map)
    for i in range(5):
        add_box(f"Route_Line_{i}", (17.0 + i * 0.45, 1.38, 1.8 + math.sin(i) * 0.7), (0.55, 0.04, 0.04), cyan_glow, rot=(0, 0.35 - i * 0.15, 0))
    add_box("Cork_Wall", (-18, 1.5, 2.2), (2.8, 0.08, 2.8), cork)
    for i in range(4):
        add_box(f"Loss_Pin_{i}", (-19.2 + i * 0.75, 1.36, 1.7 + (i % 2) * 0.9), (0.55, 0.03, 0.03), red_glow, rot=(0, 0.4 * (i - 1.5), 0))

    for i in range(28):
        px = math.sin(i * 1.9) * 3.8
        py = math.cos(i * 1.3) * 2.5
        pz = 0.7 + (i % 7) * 0.55
        p = add_sphere(f"Particle_{i}", (px, py, pz), 0.035, gold)
        p.keyframe_insert(data_path="location", frame=1)
        p.location.z += 0.65 * (1 if i % 2 == 0 else -1)
        p.keyframe_insert(data_path="location", frame=2000)

    bpy.ops.object.light_add(type="AREA", location=(-3.5, -4.5, 5.2))
    key = bpy.context.active_object
    key.data.energy = 680
    key.data.size = 4.2
    key.data.color = (1.0, 0.92, 0.80)
    key.rotation_euler = (math.radians(52), 0, math.radians(-32))

    bpy.ops.object.light_add(type="AREA", location=(4.2, 2.5, 4.4))
    rim = bpy.context.active_object
    rim.data.energy = 420
    rim.data.size = 3.0
    rim.data.color = (0.48, 0.76, 1.0)
    rim.rotation_euler = (math.radians(58), 0, math.radians(140))

    return {"gold_card": gold_card}


def main():
    meta = json.loads((BUILD / "timeline.json").read_text(encoding="utf-8"))
    fps = meta["fps"]
    res_x, res_y = meta["resolution"]
    total_frames = meta["total_frames"]
    engine = os.environ.get("BLENDER_ENGINE", "CYCLES")
    samples = int(os.environ.get("BLENDER_SAMPLES", "16"))

    clear_scene()
    scene = bpy.context.scene
    setup_world_and_render(scene, fps, res_x, res_y, total_frames, engine, samples)
    props = build_stage_set()

    bima = build_character("Bima", -0.85, 0.0, (0.08, 0.56, 0.62, 1.0), (1.0, 0.76, 0.22, 1.0), has_glasses=True)
    hendra = build_character("Hendra", 0.85, 0.0, (0.10, 0.14, 0.30, 1.0), (0.85, 0.16, 0.20, 1.0), has_mustache=True)

    bpy.ops.object.camera_add(location=(0.0, -5.6, 1.85), rotation=(math.radians(84), 0, 0))
    cam = bpy.context.active_object
    cam.data.lens = 35
    scene.camera = cam

    scene_cam = {
        "airport_hook": ((0.0, -4.6, 1.95), (math.radians(85), 0, 0)),
        "office_deal": ((0.0, -5.8, 2.05), (math.radians(83), 0, 0)),
        "map_cutaway": ((18.0, -4.4, 2.2), (math.radians(90), 0, 0)),
        "cabin_luxury": ((-0.9, -4.1, 1.9), (math.radians(85), 0, math.radians(-8))),
        "corkboard_loss": ((-18.0, -4.4, 2.2), (math.radians(90), 0, 0)),
        "gate_twist": ((0.0, -4.8, 1.92), (math.radians(85), 0, 0)),
    }

    for seg in meta["timeline"]:
        f_start = max(1, int(round(seg["start"] * fps)) + 1)
        f_end = min(total_frames, max(f_start + 1, int(round(seg["end"] * fps))))
        sc = seg["scene"]
        loc, rot = scene_cam.get(sc, scene_cam["airport_hook"])
        cam.location = loc
        cam.rotation_euler = rot
        cam.keyframe_insert(data_path="location", frame=f_start)
        cam.keyframe_insert(data_path="rotation_euler", frame=f_start)
        cam.location = (loc[0], loc[1] + 0.35, loc[2] + 0.05)
        cam.keyframe_insert(data_path="location", frame=f_end)

        hidden = sc in ("map_cutaway", "corkboard_loss")
        for ch in (bima, hendra):
            ch["root"].hide_render = hidden
            ch["root"].keyframe_insert(data_path="hide_render", frame=f_start)
            ch["root"].keyframe_insert(data_path="hide_render", frame=f_end)

        speaker = seg["speaker"]
        target = bima if speaker == "bima" else (hendra if speaker == "hendra" else None)
        if target:
            env = seg.get("rms_envelope", [])
            for i, amp in enumerate(env):
                fr = min(f_end, f_start + i)
                target["mouth"].scale.z = 0.025 + amp * 0.11
                target["mouth"].keyframe_insert(data_path="scale", frame=fr)
            target["arm_r"].rotation_euler.x = -0.75
            target["arm_r"].keyframe_insert(data_path="rotation_euler", frame=f_start)
            target["arm_r"].rotation_euler.x = 0.0
            target["arm_r"].keyframe_insert(data_path="rotation_euler", frame=f_end)

        props["gold_card"].location = (-0.52, -0.58, 1.55 + (0.25 if sc == "airport_hook" else 0.0))
        props["gold_card"].rotation_euler = (0.0, 0.0, 0.25 if sc == "gate_twist" else -0.15)
        props["gold_card"].keyframe_insert(data_path="location", frame=f_start)
        props["gold_card"].keyframe_insert(data_path="rotation_euler", frame=f_start)

    render_step = int(os.environ.get("RENDER_FRAME_STEP", "1"))
    scene.frame_step = render_step
    bpy.ops.render.render(animation=True)
    print(f"[BLENDER] Rendered {total_frames} frames (step={render_step}) to {FRAMES_DIR}")


if __name__ == "__main__":
    main()
