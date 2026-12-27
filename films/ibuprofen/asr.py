import sys,json,subprocess,numpy as np; from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,'f4').copy()
S,_=WhisperModel('small.en',compute_type='int8',cpu_threads=2).transcribe(a,word_timestamps=True,beam_size=5); W=[(w.word.strip(),round(float(w.start),2),round(float(w.end),2)) for s in S for w in s.words]; json.dump(W,open(sys.argv[2],'w')); print(' '.join(f'{a}@{b}' for a,b,c in W))
