import sys,subprocess,re,os
src,n,prefix=sys.argv[1],int(sys.argv[2]),sys.argv[3]
out=subprocess.run(['ffmpeg','-i',src,'-af','silencedetect=noise=-38dB:d=0.35','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
sil=sorted(zip(st,en),key=lambda p:-(p[1]-p[0]))[:n-1]; sil.sort()
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
cuts=[0]+[ (a+b)/2 for a,b in sil]+[dur]
print('silenzi scelti',[(round(a,2),round(b-a,2)) for a,b in sil])
for i in range(n):
    o=f'{prefix}{i}.mp3'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(cuts[i]),'-to',str(cuts[i+1]),'-i',src,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.15','-ar','44100','-b:a','128k',o])
    print(o,round(cuts[i+1]-cuts[i],2))
