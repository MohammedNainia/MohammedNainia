"""SCP-019: collects the sound effects (all real recordings from Pixabay). Run from YTB/horror: py scp019_long/getsfx.py"""
import json,glob,os,shutil,subprocess
R='https://cdn.pixabay.com/download/audio/';S='https://pixabay.com/sound-effects/';F='film-special-effects-'
L='''acid 2022/03/24/audio_4bb48fdb08 film-special-effects-acid-bubbling-105397 Acid Bubbling by freesound_community
bang1 2026/03/02/audio_40a9e60b8a household-fist-banging-on-hollow-surface-494315 Fist Banging on Hollow Surface by DRAGON-STUDIO
bats 2022/03/10/audio_07f88a7d55 nature-bats-33995 bats by freesound_community
bones1 2026/02/10/audio_9633a544a5 film-special-effects-bones-cracking-482875 Bones Cracking by DRAGON-STUDIO
button1 2025/07/30/audio_c13eb537ea film-special-effects-button-press-382713 Button Press by DRAGON-STUDIO
button2 2022/03/10/audio_8f108947bf film-special-effects-button-press-40018 Button Press by freesound_community
ceramic1 2022/03/15/audio_208746d917 film-special-effects-ceramic-plate-set-down-71330 Ceramic Plate Set Down by freesound_community
ceramic2 2022/03/13/audio_04049ebf60 film-special-effects-ceramic-bowl-55007 Ceramic Bowl by freesound_community
chime1 2024/03/16/audio_0982f2ed69 film-special-effects-mystical-chime-196405 Mystical Chime by u_1cwn0vj1yq
chime2 2025/12/17/audio_0941b29443 musical-dream-chime-452820 Dream Chime by humordome
claw1 2022/03/14/audio_4687b844af film-special-effects-claws-on-smooth-rock-65642 Claws on smooth rock by freesound_community
claw2 2026/12/06/audio_6f605eab9c film-special-effects-sharp-dry-cat-claws-scratching-a-solid-wooden-door-647434 Cat claws scratching a wooden door by mks8319
coin1 2025/08/05/audio_92c853a122 film-special-effects-drop-coin-384921 Drop Coin by freesound_gamestudio
coin2 2025/05/31/audio_2895d0eabb film-special-effects-spinning-coin-on-table-352448 Spinning Coin on Table by Universfield
crowd_scream 2025/08/17/audio_77c2a379c0 people-crowd-panic-scream-1-390796 Crowd Panic Scream 1 by time-traveling-city
flame1 2025/10/16/audio_6cad920243 film-special-effects-flamethrower-sound-effect-421402 Flamethrower Sound Effect by Alex_Jauk
flame2 2026/07/04/audio_d512f856b7 film-special-effects-big-fire-blast-whoosh-sound-effect-561961 Big Fire Blast Whoosh by biww
ignite 2026/07/04/audio_09b02518f9 film-special-effects-fire-ignite-whoosh-sound-effect-561960 Fire Ignite Whoosh by biww
gbreath 2025/08/26/audio_6f99bdb6bc horror-horror-ghost-breath-392363 Horror Ghost Breath by TanwerAman
gbreath2 2025/02/06/audio_7c36430d1c horror-ghost-breath-297876 Ghost breath by AudioPapkin
gibber1 2022/03/14/audio_00ba5a8806 horror-monster-saying-gibberish-words-67879 Monster Saying Gibberish Words by freesound_community
gibber2 2022/03/24/audio_2283ec047c people-strained-gibberish-103110 strained gibberish by freesound_community
gibber3 2026/03/06/audio_6f33d40f03 people-demon-spirit-voice-ghost-whispers-amp-muttering-496706 Demon Spirit Voice by phatphrogstudio
glasscrack 2025/06/21/audio_d2e98a6f49 film-special-effects-glass-crack-363162 GLASS Crack by Stu9
glasshit 2024/02/20/audio_ece78daec4 film-special-effects-glass-hit-192119 Glass Hit by Universfield
growl1 2025/07/18/audio_5d680231a8 horror-monster-growl-376892 Monster Growl by DRAGON-STUDIO
growl2 2024/10/15/audio_fca66be4bf horror-monster-growl-251374 monster growl by RickWorm
growl3 2025/08/15/audio_8b0d285ed5 horror-monster-growl-390285 Monster Growl by DRAGON-STUDIO
hen1 2026/02/19/audio_c1684e9253 nature-chicken-sounds-487676 Chicken Sounds by DRAGON-STUDIO
hen2 2022/03/10/audio_a86511e9da nature-chicken-talk-30453 Chicken Talk by freesound_community
horde1 2022/03/13/audio_3b11783937 film-special-effects-zombie-horde-56106 Zombie Horde by freesound_community
horde2 2022/03/15/audio_ddae6ab053 horror-zombie-horde-87204 Zombie Horde by freesound_community
ladder1 2022/03/15/audio_7edcf249d9 film-special-effects-ladder-drop-2-88066 Ladder Drop 2 by freesound_community
mic1 2022/03/24/audio_d56f16a38c film-special-effects-microphone-feedback-100786 Microphone Feedback by freesound_community
mic2 2022/03/14/audio_f785a7582d film-special-effects-microphone-feedback-67484 Microphone feedback by freesound_community
parrot1 2022/03/10/audio_58ea7eddfd nature-parrot-31178 Parrot by freesound_community
parrot2 2025/07/30/audio_3cf7b4e8a0 nature-macaw-sound-382721 Macaw Sound by DRAGON-STUDIO
rewind 2022/03/14/audio_177459800d film-special-effects-rewind-cassette-tape-63635 Rewind_cassette_tape by freesound_community
roar1 2024/03/13/audio_6b64e6b8a9 horror-monster-warrior-roar-195877 Monster Warrior Roar by dffdv
roar2 2025/04/19/audio_cf96a02a02 horror-deep-sea-monster-roar-329857 Deep Sea Monster Roar by DRAGON-STUDIO
rumble1 2026/11/24/audio_e7c8fb9208 film-special-effects-boom-with-rumble-641768 Boom with Rumble by Chisper
rumble2 2022/12/05/audio_a92ffa8901 film-special-effects-landslide-128314 Landslide by SoundReality
screech1 2022/03/14/audio_a7691ccb23 horror-high-quality-monster-screech-65012 High Quality Monster Screech by freesound_community
screech2 2026/03/16/audio_3eacb88b42 horror-demonic-screech-03-502917 Demonic_Screech_03 by EstudioCoati
stone1 2022/03/24/audio_320d621286 film-special-effects-tomb-door-open-stone-scrape-102748 Tomb Door Open, Stone Scrape by freesound_community
stone2 2022/03/15/audio_3b55281cd4 film-special-effects-077381-scraping-stone-83768 077381_Scraping Stone by freesound_community
strike1 2022/03/14/audio_780deb325b film-special-effects-clock-strike-64020 Clock strike by freesound_community
strike2 2022/03/12/audio_9b0d1b5470 household-clock-strike-53739 Clock Strike by freesound_community
tapebtn 2024/12/05/audio_3a26f9a20f film-special-effects-walkman-button-272973 Walkman Button by soundsforstory
tick1 2022/03/10/audio_20f0473062 household-loud-clock-tick-40911 loud_clock_tick by freesound_community'''
N={l.split(' ',3)[0]:l.split(' ',3)[1:] for l in L.splitlines()}
D='scp019_long/sfx/raw/'; os.makedirs(D,exist_ok=True); P={k:[R+a+'.mp3',S+b+'/',c] for k,(a,b,c) in N.items()}
for k,v in P.items():
    if not os.path.exists(D+k+'.mp3'): subprocess.run(['curl','-sfL','-A','Mozilla/5.0','-o',D+k+'.mp3',v[0]],check=True)
REUSE='amb_drone amb_room amb_facility amb_village heartbeat boom stamp marker gen_hum strings_dark gasp creak_metal door_slam blast_door switch_off lever hit_whoosh whoosh swoosh steps2 run_concrete footsteps_sand metal_hit quill phone paper page beep beep_ok glass ice_crack2 ice_crack rock_crack explosion drop wind dark_wind polar clock typewriter pop chains fire furnace door_creak door_creak2 chess breath ring clatter thunder_clap riser riser2 dent1 dent2 dent3 pipe_a pipe_big body_fall perc music_fast music_tense laugh_man tape record_end gunshot wings_many whisper murmur panic laugh cloth_fold crawl clicks voice_rev choir kettle fill bubble gas_ignite grind safe wheel locker chair sizzle steam bang_far zap lights_off'.split()
for f in sorted(glob.glob('scp*_long/sfx/picks.json')):
    if '019' in f: continue
    for k,v in json.load(open(f,encoding='utf8')).items():
        s=os.path.dirname(f)+'/raw/'+k+'.mp3'
        if k in REUSE and k not in N and os.path.exists(s): shutil.copy(s,D+k+'.mp3'); P[k]=v
json.dump(P,open('scp019_long/sfx/picks.json','w',encoding='utf8'),indent=1,ensure_ascii=False); print(len(P),set(REUSE)-set(P))
