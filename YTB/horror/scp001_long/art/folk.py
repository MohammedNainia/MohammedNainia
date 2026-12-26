"""The people of SCP-001 as paper puppets in the Shorts' style: built like Haru's rig (rig/puppet.py), limbs from limb(),
hands from the shared hand skeleton, a real face (eye whites, irises, brows, nose, mouth), shading on every card.
    Man(x, y, k, **pose).draw(layer)   x, y = the neck point; k = scale (1.0 is about 1750 px tall)
pose: joint angles in degrees from straight down (positive = toward screen right) like Haru: head, sh_r, el_r, sh_l, el_l,
hip_r, kn_r, hip_l, kn_l; hand_r / hand_l (a POSES name); look: (-1..1, -1..1) for the irises.
dress: shirt, shirt_d, pants, pants_d, boots, skin, hair ('short', 'bald', 'long', 'helmet', 'hood'), beard, face
('normal', 'blank', 'calm', 'grin', 'stern', 'afraid'), back (seen from behind), robe (a long robe over the legs), tag (text on the chest).
    py folk.py  ->  out/folk_lineup.jpg (everyone, standing)"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import concepts as C                                                   # 1920x1080 canvas first
sys.path.insert(0, os.path.join(HERE, '..', '..', 'rig'))
from puppet import limb, hand, add, rot, mix_, SKIN_D
from paper import Layer, put, background, glow, finish, R, SS

SKIN_M = (214, 178, 150); SKIN_O = (176, 138, 110); HAIR_B = (46, 34, 28)
INKL = (60, 44, 40)


class Man:
    def __init__(s, x, y, k=0.35, **p):
        s.x, s.y, s.k = x, y, k
        s.p = dict(head=0, sh_r=-10, el_r=-4, sh_l=10, el_l=4, hip_r=-3, kn_r=0, hip_l=3, kn_l=0, hand_r='relaxed', hand_l='relaxed',
                   shirt=(96, 100, 80), shirt_d=(66, 70, 56), pants=(86, 88, 72), pants_d=(60, 62, 50), boots=(34, 30, 28),
                   skin=SKIN_M, hair='short', hair_c=HAIR_B, beard=None, face='normal', look=(0, 0), back=False, robe=None, tag=None,
                   mark=False, collar=True, kneel=False)
        s.p.update(p)

    def J(s):
        k, p = s.k, s.p; X, Y = s.x, s.y
        def go(o, ang, L): return add(o, rot((0, L * k), -math.radians(ang)))
        J = dict(neck=(X, Y), sh_r=(X - 130 * k, Y + 70 * k), sh_l=(X + 130 * k, Y + 70 * k), hip_r=(X - 82 * k, Y + 560 * k), hip_l=(X + 82 * k, Y + 560 * k))
        for sd in ('r', 'l'):
            J['el_' + sd] = go(J['sh_' + sd], p['sh_' + sd], 310); J['wr_' + sd] = go(J['el_' + sd], p['sh_' + sd] + p['el_' + sd], 285)
            J['kn_' + sd] = go(J['hip_' + sd], p['hip_' + sd], 390); J['an_' + sd] = go(J['kn_' + sd], p['hip_' + sd] + p['kn_' + sd], 360)
        return J

    def draw(s, l):
        k, p = s.k, s.p; J = s.J(); X, Y = s.x, s.y
        sk, skd = p['skin'], mix_(p['skin'], (60, 40, 34), 0.3)
        # legs and boots (under a robe they are hidden)
        if not p['robe'] and not p['kneel']:
            for sd in ('l', 'r'):
                ux, uy, nx, ny, _ = limb(l, J['hip_' + sd], J['kn_' + sd], 62 * k, 40 * k, p['pants'], bulge=6 * k, at=0.2)
                limb(l, J['kn_' + sd], J['an_' + sd], 42 * k, 30 * k, p['pants'], bulge=5 * k, at=0.3)
                l.stroke([add(J['kn_' + sd], (-26 * k, -6 * k)), add(J['kn_' + sd], (20 * k, 4 * k))], 2.2 * k + 0.6, p['pants_d'])
                l.stroke([J['hip_' + sd], J['kn_' + sd], J['an_' + sd]], 1.4 * k + 0.5, p['pants_d'])
                ax, ay = J['an_' + sd]; toe = -1 if sd == 'r' else 1
                l.fill([(ax - 40 * k, ay - 30 * k), (ax + 40 * k, ay - 30 * k), (ax + 44 * k + toe * 20 * k, ay + 34 * k), (ax - 46 * k + toe * 20 * k, ay + 36 * k)], p['boots'])
        # torso
        sr, sl, hr, hl = J['sh_r'], J['sh_l'], J['hip_r'], J['hip_l']
        torso = [(sr[0] - 10 * k, sr[1] - 4 * k), (X, Y - 8 * k), (sl[0] + 10 * k, sl[1] - 4 * k), (sl[0] + 4 * k, sl[1] + 180 * k), (hl[0] + 22 * k, hl[1] + 20 * k),
                 (hr[0] - 22 * k, hr[1] + 20 * k), (sr[0] - 4 * k, sr[1] + 180 * k)]
        if p['robe']:                                                   # a long robe to the ground, wider at the hem
            fy = (hr[1] + 230 * k) if p['kneel'] else max(J['an_r'][1], J['an_l'][1]) + 30 * k
            w = 150 if p['kneel'] else 60
            torso = torso[:4] + [(sl[0] + w * k, fy), (sr[0] - w * k, fy)] + torso[-1:]
            l.fill(torso, p['robe'], smooth=False)
            for dx in (-80, -30, 30, 80): l.stroke([(X + dx * 0.6 * k, Y + 300 * k), (X + dx * k, fy - 4)], 2 * k + 0.6, mix_(p['robe'], (0, 0, 0), 0.3))
        else:
            l.fill(torso, p['shirt'], smooth=False)
            l.fill([(hr[0] - 22 * k, hr[1] + 4 * k), (hl[0] + 22 * k, hl[1] + 4 * k), (hl[0] + 22 * k, hl[1] + 28 * k), (hr[0] - 22 * k, hr[1] + 28 * k)], p['shirt_d'], smooth=False)   # belt
            if not p['back']:
                l.stroke([(X, Y + 40 * k), (X, hr[1])], 1.6 * k + 0.5, p['shirt_d'])
                for kk in (-1, 1): l.fill([(X + kk * 40 * k, Y + 170 * k), (X + kk * 104 * k, Y + 170 * k), (X + kk * 104 * k, Y + 240 * k), (X + kk * 40 * k, Y + 240 * k)], p['shirt_d'], smooth=False)   # pockets
            if p['collar'] and not p['back']:
                for kk in (-1, 1): l.fill([(X, Y + 50 * k), (X + kk * 70 * k, Y - 4 * k), (X + kk * 30 * k, Y - 10 * k)], p['shirt_d'], smooth=False)
        l.shade([(X + 30 * k, Y), (sl[0] + 10 * k, sl[1]), (hl[0] + 30 * k, hl[1] + 30 * k), (X + 30 * k, hl[1] + 30 * k)], k=(0.78, 0.76, 0.8), blur=30 * k)
        # arms and hands
        cloth = p['robe'] or p['shirt']
        for sd, side in (('r', 1), ('l', -1)):
            limb(l, J['sh_' + sd], J['el_' + sd], 50 * k, 40 * k, cloth, bulge=8 * k, at=0.3)
            limb(l, J['el_' + sd], J['wr_' + sd], 40 * k, 30 * k, cloth, bulge=4 * k, at=0.3)
            l.stroke([add(J['el_' + sd], (-18 * k, 0)), add(J['el_' + sd], (18 * k, 6 * k))], 1.6 * k + 0.5, mix_(cloth, (0, 0, 0), 0.3))
            wx, wy = J['wr_' + sd]; ex, ey = J['el_' + sd]
            ang = -math.degrees(math.atan2(wx - ex, wy - ey))
            hand(l, (wx, wy), ang, p['hand_' + sd], 1.3 * k, sk, side=side if not p['back'] else -side, view='palm' if p['back'] else 'back')
        # neck and head
        hx, hy = add((X, Y), rot((0, -150 * k), -math.radians(p['head'])))
        l.fill([(X - 34 * k, Y - 60 * k), (X + 34 * k, Y - 60 * k), (X + 38 * k, Y + 10 * k), (X - 38 * k, Y + 10 * k)], sk, smooth=False)
        l.oval(hx - 104 * k, hy + 6 * k, 18 * k, 30 * k, skd); l.oval(hx + 104 * k, hy + 6 * k, 18 * k, 30 * k, skd)   # ears
        l.oval(hx, hy, 104 * k, 130 * k, sk)
        if p['beard']:
            l.fill([(hx - 96 * k, hy + 10 * k), (hx - 80 * k, hy + 120 * k), (hx - 30 * k, hy + 200 * k), (hx, hy + 214 * k), (hx + 30 * k, hy + 200 * k), (hx + 80 * k, hy + 120 * k), (hx + 96 * k, hy + 10 * k), (hx + 50 * k, hy + 70 * k), (hx - 50 * k, hy + 70 * k)], p['beard'])
        if not p['back']: s.face(l, hx, hy)
        s.hair(l, hx, hy)
        if p['mark'] and not p['back']:                                 # Cain's mark on the brow
            l.fill([(hx - 22 * k, hy - 74 * k), (hx + 22 * k, hy - 74 * k), (hx, hy - 40 * k)], (30, 20, 20), smooth=False)
            l.stroke([(hx, hy - 90 * k), (hx, hy - 74 * k)], 3 * k + 0.6, (30, 20, 20))
        l.shade(oval=(hx + 60 * k, hy + 20 * k, 60 * k, 120 * k), k=(0.82, 0.8, 0.82), blur=26 * k)
        l.light(oval=(hx - 40 * k, hy - 30 * k, 50 * k, 70 * k), k=(1.1, 1.08, 1.04), blur=24 * k)

    def face(s, l, hx, hy):
        k, p = s.k, s.p; f = p['face']; lx, ly = p['look']
        for sd in (-1, 1):
            ex, ey = hx + sd * 42 * k, hy + 4 * k
            if f == 'calm':                                              # lids half shut
                l.oval(ex, ey, 20 * k, 8 * k, (246, 244, 238)); l.oval(ex + lx * 4 * k, ey + 2 * k, 8 * k, 6 * k, (60, 50, 44))
                l.stroke([(ex - 22 * k, ey - 4 * k), (ex + 22 * k, ey - 4 * k)], 3 * k + 0.6, INKL)
            else:
                l.oval(ex, ey, 20 * k, 13 * k, (246, 244, 238))
                if f != 'blank':
                    l.oval(ex + lx * 6 * k, ey + ly * 3 * k, 9 * k, 10 * k, (64, 70, 60)); l.dot(ex + lx * 6 * k, ey + ly * 3 * k, 4 * k, (14, 10, 10))
                    l.dot(ex + lx * 6 * k - 3 * k, ey - 3 * k, 2 * k, (255, 255, 255))
                if f == 'afraid': l.oval(ex, ey, 21 * k, 15 * k, (246, 244, 238)); l.dot(ex, ey, 4 * k, (14, 10, 10))
            brow = {'stern': (sd * 6, -6 * sd), 'grin': (sd * 4, -8 * sd), 'afraid': (0, 8), 'blank': (0, 0)}.get(f, (0, 0))
            l.stroke([(ex - 22 * k, ey - 34 * k + brow[1] * k * (1 if sd < 0 else -1) * 0.5), (ex + 22 * k, ey - 34 * k - brow[1] * k * 0.5 * (1 if sd < 0 else -1))], 5 * k + 0.6, p['hair_c'] if p['hair'] != 'bald' else INKL)
        l.stroke([(hx - 4 * k, hy + 20 * k), (hx - 12 * k, hy + 60 * k), (hx + 6 * k, hy + 66 * k)], 3 * k + 0.5, mix_(p['skin'], (0, 0, 0), 0.35))
        my = hy + 92 * k
        if f == 'grin':
            l.fill([(hx - 50 * k, my - 6 * k), (hx + 50 * k, my - 6 * k), (hx + 36 * k, my + 22 * k), (hx - 36 * k, my + 22 * k)], (240, 236, 224))
            for i in range(-4, 5): l.stroke([(hx + i * 10 * k, my - 6 * k), (hx + i * 9 * k, my + 20 * k)], 1.2 * k + 0.4, (120, 100, 90))
            l.stroke([(hx - 54 * k, my - 10 * k), (hx, my + 26 * k), (hx + 54 * k, my - 10 * k)], 3 * k + 0.6, (120, 50, 50))
        elif f == 'afraid': l.oval(hx, my + 4 * k, 16 * k, 20 * k, (60, 24, 24))
        elif f == 'blank': l.stroke([(hx - 30 * k, my), (hx + 30 * k, my)], 3 * k + 0.5, (140, 90, 84))
        else: l.stroke([(hx - 34 * k, my), (hx, my + (4 if f == 'calm' else 2) * k), (hx + 34 * k, my - 2 * k)], 4 * k + 0.5, (150, 84, 80))

    def hair(s, l, hx, hy):
        k, p = s.k, s.p; h, c = p['hair'], p['hair_c']
        if h == 'helmet':
            l.fill([(hx - 122 * k, hy - 20 * k), (hx - 112 * k, hy - 110 * k), (hx - 50 * k, hy - 160 * k), (hx + 50 * k, hy - 160 * k), (hx + 112 * k, hy - 110 * k), (hx + 122 * k, hy - 20 * k), (hx + 130 * k, hy - 6 * k), (hx - 130 * k, hy - 6 * k)], (76, 82, 62))
            l.stroke([(hx - 126 * k, hy - 14 * k), (hx + 126 * k, hy - 14 * k)], 4 * k + 0.6, (50, 54, 42), taper=False)
            if not p['back']: l.stroke([(hx - 90 * k, hy - 10 * k), (hx - 80 * k, hy + 110 * k), (hx, hy + 140 * k), (hx + 80 * k, hy + 110 * k), (hx + 90 * k, hy - 10 * k)], 2 * k + 0.5, (40, 40, 36))
        elif h == 'hood':
            l.fill([(hx - 140 * k, hy + 160 * k), (hx - 130 * k, hy - 60 * k), (hx - 60 * k, hy - 170 * k), (hx + 60 * k, hy - 170 * k), (hx + 130 * k, hy - 60 * k), (hx + 140 * k, hy + 160 * k), (hx + 100 * k, hy + 40 * k), (hx + 90 * k, hy - 70 * k), (hx, hy - 120 * k), (hx - 90 * k, hy - 70 * k), (hx - 100 * k, hy + 40 * k)], p['robe'] or c)
        elif h == 'long':
            l.fill([(hx - 112 * k, hy + 120 * k), (hx - 118 * k, hy - 60 * k), (hx - 70 * k, hy - 140 * k), (hx + 70 * k, hy - 140 * k), (hx + 118 * k, hy - 60 * k), (hx + 112 * k, hy + 120 * k), (hx + 96 * k, hy - 30 * k), (hx + 50 * k, hy - 90 * k), (hx - 50 * k, hy - 90 * k), (hx - 96 * k, hy - 30 * k)], c)
        elif h == 'short':
            l.fill([(hx - 108 * k, hy - 20 * k), (hx - 100 * k, hy - 100 * k), (hx - 40 * k, hy - 142 * k), (hx + 40 * k, hy - 146 * k), (hx + 100 * k, hy - 100 * k), (hx + 110 * k, hy - 20 * k), (hx + 90 * k, hy - 70 * k), (hx + 30 * k, hy - 100 * k), (hx - 30 * k, hy - 96 * k), (hx - 90 * k, hy - 70 * k)], c)
            for q in range(6): l.stroke([(hx - 80 * k + q * 32 * k, hy - 130 * k), (hx - 72 * k + q * 32 * k, hy - 96 * k)], 2.4 * k + 0.5, mix_(c, (255, 255, 255), 0.15))
        if p['back'] and h in ('short', 'long', 'bald'):
            l.oval(hx, hy, 104 * k, 130 * k, c if h != 'bald' else p['skin'])


if __name__ == '__main__':
    cv = background((40, 34, 32), (16, 14, 14), 9)
    cast = [dict(), dict(hair='helmet', face='blank'), dict(shirt=(196, 104, 46), shirt_d=(150, 72, 30), pants=(190, 100, 44), pants_d=(140, 70, 30), face='afraid'),
            dict(robe=(110, 86, 62), hair='hood', beard=(220, 214, 200), skin=SKIN_O, face='stern', sh_r=-150, el_r=10, hand_r='open'),
            dict(shirt=(60, 50, 50), shirt_d=(40, 32, 32), pants=(50, 42, 42), pants_d=(34, 28, 28), face='grin', hair='long', skin=SKIN_O, hand_r='fist', hand_l='fist'),
            dict(robe=(190, 182, 164), face='calm', mark=True, skin=(190, 154, 126)), dict(back=True, hair='helmet')]
    for i, p in enumerate(cast):
        l = Layer(30 + i); Man(150 + i * 270, 330, 0.36, **p).draw(l); put(cv, l, rim_rgb=(170, 160, 150))
    finish(cv, os.path.join(HERE, 'out', 'folk_lineup.jpg'))
