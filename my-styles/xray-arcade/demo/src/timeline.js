// Single source of truth: 120 bpm, one beat = 0.5 s
export const DUR=42.6;
export const CUT={slope:0,goggles:2,hit:4,snap:5,scream:9,surgeon:10.5,reduce:12.5,plate:16,drill:18,screws:22.5,check:26,clot:28,soft:30.5,brick:32.5,carve:35.5,again:38};
export const HIT={rock:4,crackle:5.5,hush:6,snap:6.5,color:7.5,clampClose:13.5,seat:14.5,plate:16.75,drillOn:18.25,wall1:18.75,wall2:19.5,drillOff:20,screwOn:20.25,tight:22,runs:[22.5,23,23.5,24,24.25,24.5,24.75],lock:25,scan:26,scanEnd:26.75,launch:39,apex:39.75,xray:[39.75,41],land:41.25};
// captions: w = white, y = yellow, m = mint, r = red ; tag = keyword sits in a solid slab
export const CAPS=[
 [0,2,[['LAST RUN','w']],[['TODAY.','y']]],
 [2,4,[['HIDDEN','w']],[['ROCK.','r']]],
 [6.7,9,[['THE STRONGEST','w']],[['BONE','w'],['SNAPPED','R']]],
 [10.5,12.5,[['TIME FOR','w']],[['SURGERY','M']]],
 [12.5,15.4,[['OPEN REDUCTION','Y']],[['LINE IT BACK UP.','w']]],
 [15.4,18,[['INTERNAL FIXATION','Y']],[['ADD A PLATE.','w']]],
 [18,20.2,[['DRILL BOTH','w']],[['WALLS.','y']]],
 [20.2,22.5,[['THREADS','Y'],['BITE','w']],[['THE BONE.','w']]],
 [23.75,26,[['8 SCREWS.','w']],[['LOCKED','M',25]]],
 [26,28.2,[['X-RAY CHECK','w']],[['PERFECT.','m',26.9]]],
 [28.2,30.4,[['A CLOT','r'],['FILLS','w']],[['THE GAP.','w']]],
 [30.4,32.6,[['SOFT CALLUS','Y']],[['BRIDGES IT.','w']]],
 [32.6,35.5,[['BONE CELLS','m'],['BUILD','w']],[['BRICK BY BRICK.','y']]],
 [35.5,38,[['OTHERS CARVE IT','w']],[['SMOOTH AGAIN.','m']]],
 [38,40.15,[['SAME ROCK.','w']],[['NEW LEG.','y']]],
 [40.15,42.6,[['BONE','w'],['+ TITANIUM','M']]],
];
export const CHIPS=[[10.5,28,'DAY 1'],[28,30.5,'WEEK 1'],[30.5,32.5,'WEEK 3'],[32.5,35.5,'WEEK 12'],[35.5,38,'MONTHS'],[38,43,'1 YEAR ON']];
