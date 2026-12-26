#!/usr/bin/env python3
"""Render shots to denoised HDR EXR frames (resumable).

  python render.py s01 s02            full-quality frames of chosen shots
  python render.py all --quality preview --step 12
  python render.py s07 --blend        save the animated .blend instead of rendering
"""
import argparse
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from stoptime import shots, textures, materials, vehicles
from stoptime.script import SHOTS, FPS

QUALITY = {  # width, samples, volumetric interior, foliage density, particle multiplier
    "preview": dict(w=640, spp=4, foliage=.6, particles=.6, motion_blur=False), "draft": dict(w=960, spp=6, foliage=.8, particles=1., motion_blur=False),
    "film": dict(w=1280, spp=4, foliage=1., particles=1., motion_blur=True), "film1080": dict(w=1920, spp=4, foliage=1., particles=1., motion_blur=True), "ultra": dict(w=1920, spp=64, foliage=1., particles=1., motion_blur=True)}


def setup(q, engine):
    s = bpy.context.scene; r = s.render; r.resolution_x = q["w"]; r.resolution_y = q["w"] * 9 // 16; r.fps = FPS; r.use_persistent_data = True; r.film_transparent = False
    if engine == "EEVEE":                                                   # rasteriser path: shadow maps, froxel volumetrics, screen-space GI (needs a GPU to be quick)
        r.engine = "BLENDER_EEVEE"; s.eevee.taa_render_samples = max(16, q["spp"]); s.eevee.use_shadows = True; s.eevee.use_volumetric_shadows = True; s.eevee.use_raytracing = True
    else:
        r.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = q["spp"]; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; c.volume_bounces = 0; c.transparent_max_bounces = 8
        c.use_fast_gi = True; c.ao_bounces_render = 1; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 0.; c.use_light_tree = False; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.; c.use_animated_seed = True
        if "FAST" in c.bl_rna.properties["denoising_quality"].enum_items: c.denoising_quality = "BALANCED"
    s.view_layers[0].use_pass_z = True; i = r.image_settings
    if hasattr(i, "media_type"): i.media_type = "MULTI_LAYER_IMAGE"
    i.file_format = "OPEN_EXR_MULTILAYER"; i.color_depth = "16"; i.exr_codec = "DWAA"; return s


def main():
    a = argparse.ArgumentParser(); a.add_argument("shots", nargs="+"); a.add_argument("--quality", default="film", choices=QUALITY); a.add_argument("--engine", default="CYCLES", choices=["CYCLES", "EEVEE"]); a.add_argument("--step", type=int, default=1); a.add_argument("--at", type=float, nargs="*", help="only these seconds inside the shot"); a.add_argument("--out", default=os.path.join(HERE, "build", "frames")); a.add_argument("--threads", type=int, default=0); a.add_argument("--blend", action="store_true"); a = a.parse_args(); q = QUALITY[a.quality]; textures.build_all(); os.makedirs(a.out, exist_ok=True); sel = [s for s in SHOTS if a.shots == ["all"] or s[0] in a.shots]
    for sid, t0, t1, desc in sel:
        f0, f1 = round(t0 * FPS), round(t1 * FPS); frames = [f0 + round(t * FPS) for t in a.at] if a.at else list(range(f0, f1, a.step)); todo = [f for f in frames if not os.path.exists(f"{a.out}/f{f:05d}.exr")]
        if not todo and not a.blend: continue
        T = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); materials._cache.clear(); vehicles._parts.clear(); s = setup(q, a.engine); s.frame_start = f0; s.frame_end = f1 - 1
        if a.threads: s.render.threads_mode = "FIXED"; s.render.threads = a.threads
        x = shots.Ctx(q); up = shots.ALL[sid](x)
        if getattr(x, "interior", False): w = bpy.data.worlds.new("Int"); s.world = w; w.color = (.10, .16, .30); g = materials.Graph(w.node_tree) if w.node_tree else None; s.world.light_settings.distance = 1.2
        if g_ := (s.world and s.world.node_tree):
            if getattr(x, "interior", False): b = next((n for n in g_.nodes if n.type == "BACKGROUND"), None); b and (setattr(b.inputs[0], "default_value", (.45, .62, 1., 1)), setattr(b.inputs[1], "default_value", .35))
        s.world.light_settings.ao_factor = 1.; s.world.light_settings.distance = 10. if getattr(x, "interior", False) else 6.; s.render.use_motion_blur = bool(q["motion_blur"] and x.mb); s.render.motion_blur_shutter = .45
        for m in bpy.data.materials:                                        # decorative emitters glow and bloom; real lamps do the lighting
            if m.name.split(".")[0] not in ("TruckLamp", "Bulb"): m.cycles.emission_sampling = "NONE"
        keys = range(f0, f1) if (a.blend or not a.at) else sorted({k for f in todo for k in (f - 1, f, f + 1)})
        for f in keys: up((f - f0) / FPS, f / FPS, f)
        print(f"{sid} built {time.time() - T:.1f}s  {desc}", flush=True)
        if a.blend:
            s.frame_set(f0); d = os.path.join(HERE, "build", "blend"); os.makedirs(d, exist_ok=True); [p.update(f0 / FPS) for p in x.parts]; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{d}/{sid}.blend", compress=True); continue
        for f in todo:
            t = time.time(); s.frame_set(f); g = f / FPS
            for p in x.parts: p.update(g)
            if hasattr(x, "water"):
                x.w = bpy.data.node_groups and next((n.nodes["WindTime"].outputs[0].default_value for n in bpy.data.node_groups if "WindTime" in n.nodes), 0); shots.water_update(x)
            s.render.filepath = f"{a.out}/tmp_{os.getpid()}.exr"; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath, f"{a.out}/f{f:05d}.exr"); print(f"{sid} f{f} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__": main()
