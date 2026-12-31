import sys; from PIL import Image, ImageDraw
o, cols, *fs = sys.argv[1:]; cols = int(cols); w, h = 800, 450
S = Image.new('RGB', (cols*w, -(-len(fs)//cols)*h))
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGB').resize((w, h)); ImageDraw.Draw(im).text((8, 6), f.replace('\\','/').split('/')[-1], fill=(255, 255, 0)); S.paste(im, (i%cols*w, i//cols*h))
S.save(o, quality=85)
