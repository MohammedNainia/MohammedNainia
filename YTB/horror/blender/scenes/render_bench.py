"""Where does a frame's time go? Builds a scene file, then renders a few of its frames under several settings and
prints the seconds for each, so render settings are picked on numbers.
  blender -b -P scenes/render_bench.py -- <scene.py> <frames a,b,c> [--res 1080 1920] [--out DIR]
Configs: 'sync' (1 sample, no denoise: almost all of it is scene update + BVH), 'base' (the scene's own settings),
and the candidates in CONFIGS. Images land in DIR as <config>_<frame>.png to compare side by side."""
import bpy, os, sys, time, json

HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index('--') + 1:]
scene_file, frames = argv[0], [int(f) for f in argv[1].split(',')]
rest = argv[2:]
out = rest[rest.index('--out') + 1] if '--out' in rest else os.path.join(HERE, '..', 'renders', 'bench')
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], '--'] + [a for i, a in enumerate(rest) if a != '--out' and (i == 0 or rest[i - 1] != '--out')]

sys.path.insert(0, os.path.join(HERE, '..', 'puppets'))
import haru_puppet  # noqa: F401  (puts claylib on the path)
import claylib

CONFIGS = {
    'sync': dict(samples=1, use_denoising=False, use_adaptive_sampling=False),
    'base': dict(),
    's48': dict(samples=48),
    's32': dict(samples=32, adaptive_threshold=0.05),
}
if os.environ.get('BENCH_CONFIGS'):                                     # e.g. BENCH_CONFIGS='{"vol8": {"samples": 48, "volume_step_rate": 8}}'
    CONFIGS = {'sync': CONFIGS['sync'], 'base': {}, **json.loads(os.environ['BENCH_CONFIGS'])}


def bench(sc, o):
    c = sc.cycles
    keys = {k for cfg in CONFIGS.values() for k in cfg}
    keep = {k: getattr(c, k) for k in keys}
    res = {}
    for name, cfg in CONFIGS.items():
        for k, v in keep.items(): setattr(c, k, v)
        for k, v in cfg.items(): setattr(c, k, v)
        for f in frames:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(out, '%s_%04d.png' % (name, f))
            t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
            res['%s_%d' % (name, f)] = round(dt, 2)
            print('BENCH', name, f, round(dt, 2), flush=True)
    json.dump(res, open(os.path.join(out, 'bench.json'), 'w'), indent=1)
    print('BENCHJSON', json.dumps(res), flush=True)


claylib.run = bench
g = {'__file__': os.path.abspath(scene_file), '__name__': '__main__'}
exec(compile(open(scene_file, encoding='utf-8').read(), scene_file, 'exec'), g)
