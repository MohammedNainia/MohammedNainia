"""Mother's first line again, said the Moroccan way: bradti (one light r, no vowel after the b). py others2.py -> takes/m1{c,d,e}_*.wav"""
import os; from others import gen, V, T
ref = os.path.join(T, 'mom_seed_7.wav'); rt = V['mom'][1]
for tag, text in (('m1c', 'وليدي... واش بْرَدْتي؟'), ('m1d', 'وليدي... واش برَدتي؟'), ('m1e', 'وليدي... واش بْردْتِي؟')):
    for sd in (7, 107, 207, 307, 407, 507): gen(tag, text, sd, ref=ref, rt=rt)
for tag, text in (('q1', 'واش بْرَدْتي؟'), ('q2', 'واش برَدتي؟')):                      # the question alone: joined after the old slow "welidi..."
    for sd in (7, 107, 207, 307, 407, 507, 607, 707): gen(tag, text, sd, ref=ref, rt=rt)
