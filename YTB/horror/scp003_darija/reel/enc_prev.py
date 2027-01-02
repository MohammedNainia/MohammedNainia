import subprocess,sys,imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe(); a,b,o,crf=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]
subprocess.run([FF,'-y','-v','error','-framerate','12','-start_number',str(a),'-i','fin/%04d.png','-ss',str((a-1)/12),'-i','mix.wav','-frames:v',str((b-a+1)*2),'-t',str((b-a+1)/12),'-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','slow','-crf',crf,'-maxrate','2100k','-bufsize','4200k','-c:a','aac','-b:a','192k','-movflags','+faststart',o],check=True)
