import sys
from faster_whisper import WhisperModel
m=WhisperModel('small.en' if len(sys.argv)>2 else 'base.en',compute_type='int8',cpu_threads=1); s,_=m.transcribe(sys.argv[1]); print('ASR:',' '.join(x.text for x in s))
