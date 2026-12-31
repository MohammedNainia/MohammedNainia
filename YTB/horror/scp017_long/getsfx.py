"""SCP-017: collects the sound effects (all real recordings from Pixabay). Run from YTB/horror: py scp017_long/getsfx.py"""
import json,glob,os,shutil,subprocess
R='https://cdn.pixabay.com/download/audio/';S='https://pixabay.com/sound-effects/'
N={'cape':('2025/08/16/audio_51a304b6f8','film-special-effects-whoosh-super-cape-390707','Whoosh Super Cape by SoundReality'),
'cape2':('2024/09/22/audio_8a65ee3868','film-special-effects-whoosh-clothes-cape-243486','Whoosh Clothes Cape by SoundReality'),
'cloth_fold':('2022/03/15/audio_bdc7ec2f92','film-special-effects-fabric-flap-80054','Fabric Flap by freesound_community'),
'cloth_pass':('2022/03/24/audio_ca786c2d4e','film-special-effects-comforter-cloth-pass-101831','Comforter Cloth Pass by freesound_community'),
'cloth_big':('2022/03/13/audio_95cfe12b95','film-special-effects-violent-fluttering-57855','Violent Fluttering by freesound_community'),
'cloth_line':('2021/08/04/audio_aabaa4af3a','household-cloth-flapping-on-a-clothesline-thickly-6025','Cloth Flapping On A Clothesline Thickly by freesound_community'),
'polar':('2025/11/30/audio_46a2e30c46','nature-howling-polar-wind-445023','Howling polar wind by TanwerAman'),
'polar2':('2026/03/10/audio_e37c77487c','nature-freezing-winter-wind-499654','Freezing Winter Wind by DRAGON-STUDIO'),
'heli':('2026/04/06/audio_3087f770ca','film-special-effects-helicopter-flying-by-515262','Helicopter Flying By by DRAGON-STUDIO'),
'heli_hover':('2026/09/05/audio_ffba3ea0f9','film-special-effects-helicopter-hovering-598081','helicopter hovering by flutie8211'),
'gen_start':('2022/03/14/audio_980d0064ee','technology-small-diesel-generator-61728','Small Diesel Generator by freesound_community'),
'spot_on':('2022/03/19/audio_bf5be5a640','film-special-effects-spotlight-on-96516','Spotlight on by freesound_community'),
'spot_on2':('2022/03/15/audio_b53a44f5d7','film-special-effects-spotlight-91359','Spotlight by freesound_community'),
'clatter':('2022/03/15/audio_33885a40ea','film-special-effects-metal-clatter-2-82551','Metal Clatter 2 by freesound_community'),
'chair':('2022/03/24/audio_3727de32c9','household-chair-scrape-104875','chair scrape by freesound_community'),
'tent':('2025/05/28/audio_36c8b2aaf9','film-special-effects-tent-flapping-in-wind-350429','Tent Flapping in wind by TanwerAman')}
P={k:[R+a+'.mp3',S+b+'/',c] for k,(a,b,c) in N.items()}
for k,v in P.items(): subprocess.run(['curl','-sfL','-A','Mozilla/5.0','-o','scp017_long/sfx/raw/%s.mp3'%k,v[0]],check=True)
REUSE='amb_drone amb_room amb_facility heartbeat boom stamp marker wind dark_wind gen_hum lamp_buzz clock strings_dark whisper breath gasp creak_metal door_slam blast_door switch_off lever static hit_whoosh whoosh steps steps2 metal_hit quill lights_off gen_die gen_die2 breaker breaker phone glove snow_steps typewriter page paper space space2 beep alarm glass knock zap choir photo radio voice_rev pulse ice_crack sizzle murmur inhale locker'.split()
for f in sorted(glob.glob('scp*_long/sfx/picks.json')):
    if '017' in f: continue
    for k,v in json.load(open(f,encoding='utf8')).items():
        s=os.path.dirname(f)+'/raw/'+k+'.mp3'
        if k in REUSE and os.path.exists(s): shutil.copy(s,'scp017_long/sfx/raw/'+k+'.mp3'); P[k]=v
json.dump(P,open('scp017_long/sfx/picks.json','w',encoding='utf8'),indent=1,ensure_ascii=False); print(len(P),set(REUSE)-set(P))
