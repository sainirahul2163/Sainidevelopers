# 2) join the shots with short dissolves; the tail dissolves into the head so the loop has no jump
import subprocess,sys,json
S=['trowel','set','level','end']; F=.3
CX=json.loads(sys.argv[1]) if len(sys.argv)>1 else {'trowel':470,'set':660,'level':250,'end':540}
def dur(s): return int(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=nb_read_frames','-of','csv=p=0',f'cut/{s}.mp4']).split(b',')[0])/30
D={s:dur(s) for s in S}; print(D)
def make(out,crop,crf,maxr):
    f=[];inp=[]
    for i,s in enumerate(S):
        inp+=['-i',f'cut/{s}.mp4']
        c=f'crop=680:810:{CX[s]}:0,' if crop else ''
        f.append(f'[{i}:v]{c}settb=1/30,setpts=PTS-STARTPTS'+(',split[h][v0]' if i==0 else f'[v{i}]'))
    # head piece (first F seconds of shot 1) goes on the end; shot 1 itself starts after it
    f.append(f'[h]trim=0:{F},setpts=PTS-STARTPTS,settb=1/30[head]')
    f.append(f'[v0]trim=start={F},setpts=PTS-STARTPTS,settb=1/30[a0]')
    t=D[S[0]]-F; last='a0'
    for i in range(1,len(S)):
        f.append(f'[{last}][v{i}]xfade=transition=fade:duration={F}:offset={t-F:.4f}[a{i}]'); last=f'a{i}'; t+=D[S[i]]-F
    f.append(f'[{last}][head]xfade=transition=fade:duration={F}:offset={t-F:.4f},format=yuv420p[o]')
    subprocess.check_call(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(f),'-map','[o]','-an','-c:v','libx264','-profile:v','high','-preset','slow','-crf',str(crf),'-maxrate',maxr,'-bufsize','6M','-g','60','-movflags','+faststart','-map_metadata','-1',out])
make('cut/hero.mp4',False,22,'3400k'); make('cut/hero-m.mp4',True,23,'1800k')
