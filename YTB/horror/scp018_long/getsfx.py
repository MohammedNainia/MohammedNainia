"""SCP-018: collects the sound effects (all real recordings from Pixabay). Run from YTB/horror: py scp018_long/getsfx.py"""
import json,glob,os,shutil,subprocess
R='https://cdn.pixabay.com/download/audio/';S='https://pixabay.com/sound-effects/';F='film-special-effects-'
N={'ball1':('2025/08/22/audio_5b3c9cfd7e','hard-rubber-ball-393211','Hard Rubber Ball'),
'ball2':('2025/08/22/audio_943741bd5b','bouncy-ball-393212','Bouncy Ball'),
'ball3':('2025/08/22/audio_8acb144fc2','rubber-bounce-ball-393222','Rubber Bounce Ball'),
'ball4':('2022/03/14/audio_c3980894c4','hit-ball-rubber-68646','Hit Ball Rubber by freesound_community'),
'laugh':('2024/09/19/audio_1d323fdd7a','men-laughing-03-242216','Men Laughing 03'),
'roof':('2022/03/15/audio_80045a1f2e','tiles-smashing-90254','Tiles Smashing by freesound_community'),
'car_alarm':('2025/06/06/audio_c643ea17b3',F+'car-alarm-355144','car alarm by u_xg7ssi08yr'),
'whistle':('2025/08/12/audio_b428f24dda','people-happy-whistle-388714','Happy_whistle by MagiaZ'),
'riser':('2026/11/13/audio_da0087f83d','horror-horror-suspense-riser-636236','Horror Suspense Riser by Universfield'),
'riser2':('2026/11/03/audio_e7f953d1d7',F+'dramatic-riser-631472','Dramatic Riser by DRAGON-STUDIO'),
'dent1':('2024/10/04/audio_d1793c56a0',F+'metal-impact-247482','metal impact by u_ml52e3xzf7'),
'dent2':('2025/09/28/audio_aad057bf66',F+'impact-on-metal-411695','Impact on metal by spinopel'),
'dent3':('2025/12/20/audio_eef1deb265','hammer-steel-impact-454390','Hammer Steel Impact by Universfield'),
'zip':('2022/03/10/audio_aaad450728',F+'whizzby-41134','Whizzby by freesound_community'),
'ricochet':('2022/03/26/audio_a07b71c3b4',F+'bullet-ricochet-108110','bullet ricochet by freesound_community'),
'swoosh':('2022/08/24/audio_4b5d7c0bb9',F+'fast-whoosh-118248','Fast Whoosh by StudioKolomna'),
'whip':('2022/10/23/audio_3a2110a5e3',F+'whip-crack-123738','Whip Crack by Universfield'),
'sandfall':('2022/03/15/audio_80dcfa2455',F+'sandfall5-83468','sandfall5 by freesound_community'),
'jungle':('2025/05/09/audio_b9f27663a4','nature-jungle-ambience-339096','jungle ambience by _Emycutiepants_'),
'chalk':('2022/03/14/audio_abf4079b13','people-chalk-on-blackboard-68086','Chalk on Blackboard by freesound_community'),
'laugh_man':('2025/06/06/audio_3107f5a7c1','people-man-laughing-355974','man laughing by KoiRoylers'),
'traffic':('2025/09/26/audio_d1470615ab','city-street-ambience-traffic-410714','Street Ambience traffic by Yuk1to'),
'body_fall':('2025/05/31/audio_1505a8a7fb',F+'heavy-body-fall-352446','Heavy Body Fall by Universfield'),
'music_fast':('2023/07/02/audio_f197e69e78','musical-running-out-of-time-156457','Running Out of Time by SoundReality'),
'music_tense':('2026/04/11/audio_1263bd82a4',F+'tense-suspense-ambience-514632','Tense Suspense Ambience by AbsoluteSound'),
'perc':('2026/06/26/audio_0f7bf05c8c','musical-powerful-percussion-version-3-551821','Powerful Percussion Version 3 by BombinSound')}
D='scp018_long/sfx/raw/'; os.makedirs(D,exist_ok=True); P={k:[R+a+'.mp3',S+b+'/',c] for k,(a,b,c) in N.items()}
for k,v in P.items():
    if not os.path.exists(D+k+'.mp3'): subprocess.run(['curl','-sfL','-A','Mozilla/5.0','-o',D+k+'.mp3',v[0]],check=True)
REUSE='amb_drone amb_room amb_facility heartbeat boom stamp marker gen_hum strings_dark gasp creak_metal door_slam blast_door switch_off lever hit_whoosh whoosh steps2 run_concrete run_grass metal_hit quill phone paper page beep beep_ok alarm glass ice_crack2 ice_crack rock_crack explosion splash drop underwater sea birds wind polar clock typewriter keyboard squish bubble pop chains robot rain door_creak chess breath ring clatter knock crickets sonar thunder_clap'.split()
for f in sorted(glob.glob('scp*_long/sfx/picks.json')):
    if '018' in f: continue
    for k,v in json.load(open(f,encoding='utf8')).items():
        s=os.path.dirname(f)+'/raw/'+k+'.mp3'
        if k in REUSE and k not in N and os.path.exists(s): shutil.copy(s,D+k+'.mp3'); P[k]=v
json.dump(P,open('scp018_long/sfx/picks.json','w',encoding='utf8'),indent=1,ensure_ascii=False); print(len(P),set(REUSE)-set(P))
