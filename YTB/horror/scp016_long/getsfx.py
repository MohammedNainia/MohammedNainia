import json,glob,os,shutil,subprocess
R='https://cdn.pixabay.com/download/audio/';S='https://pixabay.com/sound-effects/'
N={'cough_m':('2022/03/15/audio_f5a2f3258a','people-man-cough-91622','man cough by freesound_community'),
'cough_m2':('2022/03/24/audio_81bb071e7f','people-man-coughing-cough-101979','Man Coughing Cough by freesound_community'),
'cough_m3':('2022/03/19/audio_e59e3f0b23','people-cough-man-95610','Cough Man by freesound_community'),
'cough_f':('2022/03/26/audio_f39d5be805','people-woman-cough-107517','woman cough by freesound_community'),
'cough_f2':('2024/11/28/audio_53e231f7c7','people-single-cough-woman-269716','single cough woman by FreeEverythingxx'),
'cough_many':('2022/03/15/audio_bfa9427853','people-coughing-82093','Coughing by freesound_community'),
'sneeze':('2025/05/29/audio_5dc138b37f','people-sneeze-sfx-351566','Sneeze SFX by DRAGON-STUDIO'),
'sneeze2':('2025/09/03/audio_8b0cc70626','people-female-sneeze-399203','Female Sneeze by u_quur7tvo6p'),
'pickaxe':('2025/04/28/audio_4aeebc6e8a','film-special-effects-pickaxe-blow-333695','Pickaxe Blow by CreatorsHome'),
'sonar':('2022/03/19/audio_2542614b50','film-special-effects-sonar-ping-95840','Sonar Ping by freesound_community'),
'drain':('2023/11/17/audio_7a834caf1c','household-water-goes-down-the-drain-176707','Water goes down the drain by 40727898'),
'page':('2025/05/05/audio_ca4220361e','film-special-effects-turn-a-page-336933','Turn a Page by CreatorsHome'),
'timer':('2022/03/15/audio_308ab52b30','film-special-effects-analog-timer-74998','Analog Timer by freesound_community'),
'truck':('2022/03/09/audio_3fcab4306d','city-truck-passing-2-27104','TRUCK (PASSING) - 2 by freesound_community'),
'panic':('2022/03/14/audio_d29f9b4e6f','people-029586-crowd-in-panic-66480','029586_Crowd in panic by freesound_community'),
'fill':('2022/03/14/audio_03d596ca6a','household-filling-bathtub-with-water-70449','Filling Bathtub with Water by freesound_community'),
'gasp':('2021/08/09/audio_7423ff42df','people-gasp-male-6780','Gasp Male by freesound_community')}
P={k:[R+a+'.mp3',S+b+'/',c] for k,(a,b,c) in N.items()}
for k,v in P.items(): subprocess.run(['curl','-sfL','-A','Mozilla/5.0','-o','scp016_long/sfx/raw/%s.mp3'%k,v[0]],check=True)
REUSE='amb_drone amb_room amb_facility heartbeat boom stamp marker wind city_night dark_wind gen_hum lamp_buzz clock strings_dark whisper breath sizzle flesh squish eye_wet creak_metal door_creak door_slam blast_door switch_off lever glass explosion rock_crack splash bubble underwater trickle beep alarm gunshot gunshot_far static hit_whoosh whoosh steps steps2 run_concrete pipe_big metal_hit wheel paper quill chains breaker lights_off birds kids murmur scream crickets ice_crack rain heater choir photo snip door_creak2 pulse space2 keys_jingle padlock drop crawl crawl2 keyboard'.split()
for f in sorted(glob.glob('scp*_long/sfx/picks.json')):
    if '016' in f: continue
    for k,v in json.load(open(f,encoding='utf8')).items():
        s=os.path.dirname(f)+'/raw/'+k+'.mp3'
        if k in REUSE and os.path.exists(s): shutil.copy(s,'scp016_long/sfx/raw/'+k+'.mp3'); P[k]=v
json.dump(P,open('scp016_long/sfx/picks.json','w',encoding='utf8'),indent=1,ensure_ascii=False); print(len(P),set(REUSE)-set(P))
