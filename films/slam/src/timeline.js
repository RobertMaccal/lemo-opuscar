// Single source of truth. 144 bpm: one beat = 5/12 s = 10 frames
export const B=5/12;// extra beats where people need time to look and read
const b=n=>+((n+(n>=21.5?2:0)+(n>=24.5?2:0)+(n>=44.5?2:0)+(n>=50.5?1:0)+(n>=69.5?1:0))*B).toFixed(4);
export const DUR=b(72);
export const CUT={hook:0,wide:b(4),wait:b(8),slow:b(10),slam:b(12),scream:b(15),replay:b(18),throb:b(22),reduce:b(25),plate:b(28),screws:b(30),check:b(34),well:b(37),bend:b(51),again:b(56),proof:b(62)};
export const HIT={fing:[b(.5),b(1),b(1.5),b(2)],push:b(6.5),see:b(9),hush:4.72,slam:5,scan:[7.6,8.15],snap:b(20),seat:b(27),plate:b(29),runs:[30.5,31,31.5,32,32.5,33].map(b),lock:b(33.5),scan2:[b(34),b(35)],ok:b(35.5),
 drop0:b(37),dropN:b(41.4),soft:b(42),bone:[46,46.75,47.5,48.25,48.75,49.25,49.6,50].map(b),clear:b(50),fists:[b(52),b(53),b(54),b(55)],land:b(57),swing:b(58.5),yank:b(60),slam2:b(60.5),beam:b(63),beamEnd:b(68),end:b(70)};
// captions: w white, y yellow, m mint, r red; R/M/Y = solid tag
export const CAPS=[
 [0,2.36,[['THESE FINGERS','w',.01]],[['HAVE','w',.12],['5 SECONDS','R',.3]]],
 [2.4,4.72,[['FRIEND','w']],[['PUSHES','Y',2.6]]],
 [CUT.replay,CUT.throb,[['X-RAY REPLAY','w']],[['BONE','w',HIT.snap+.1],['SNAPPED','R',HIT.snap+.15]]],
 [CUT.throb,CUT.reduce,[['IT HAS A','w']],[['PULSE.','r']]],
 [CUT.reduce,CUT.screws+.1,[['SURGERY','M']],[['TINY PLATE.','w',CUT.plate-.42]]],
 [CUT.screws+.1,CUT.well,[['6 SCREWS.','w']],[['LOCKED','M',HIT.lock]]],
 [CUT.well,HIT.soft,[['A CLOT','r']],[['PLUGS IT.','w']]],
 [HIT.soft,HIT.bone[0]-.02,[['SOFT CALLUS','Y']],[['GLUES IT.','w']]],
 [HIT.bone[0]-.02,CUT.bend,[['THEN BONE.','w']],[['LEVEL CLEAR','M',HIT.clear]]],
 [CUT.bend,CUT.again,[['BEND IT','w']],[['EVERY DAY','y']]],
 [CUT.again,CUT.proof,[['SAME DOOR.','w']],[['FASTER HAND','M',HIT.slam2+.05]]],
 [CUT.proof,HIT.beamEnd-.12,[['6 SCREWS','y']],[['STILL INSIDE.','w']]],
 [HIT.beamEnd-.12,DUR,[['WATCH YOUR','w']],[['FINGERS','R']]],
];
export const CHIPS=[[CUT.throb,CUT.well,'DAY 1'],[CUT.well,HIT.soft,'WEEK 1'],[HIT.soft,HIT.bone[0],'WEEK 3'],[HIT.bone[0],CUT.bend,'WEEK 6'],[CUT.bend,CUT.again,'WEEK 8'],[CUT.again,DUR+1,'6 MONTHS ON']];
