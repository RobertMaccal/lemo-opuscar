FPS=24; DUR=29.5
VO=[('l1',.35,["OCTOBER 1918",'FIVE HUNDRED MEN','TRAPPED IN A RAVINE'],[0,1.95,3.0]),
    ('l2',5.65,['THEN THE SHELLS START TO FALL','THEIR OWN SHELLS'],[0,2.0]),
    ('l3',9.6,['ONE WAY LEFT TO CALL FOR HELP','ONE PIGEON'],[0,2.55]),
    ('l4',13.75,['EVERY RIFLE ON THE RIDGE','OPENS FIRE'],[0,1.75]),
    ('l5',17.75,['THE BIRD IS HIT'],[0]),
    ('l6',21.1,['AND THEN','HE GETS BACK UP'],[0,.85]),
    ('l7',24.7,['194 MEN','WALKED OUT'],[0,2.15])]
CUT=[0,5.4,9.3,13.4,19.3,23.9,DUR]
BURST=[(5.55,800,430,1.0),(6.75,250,520,.8),(7.85,560,330,1.25)]   # t,x,y,size
SHOTS=[(13.7+i*(.36 if i<4 else .2)-(0 if i<4 else (i-4)*0)+(.36*4-.2*4 if i>=4 else 0)) for i in range(15)]
HIT=17.35; WAKE=21.0; OPEN=22.15; LIFT=22.7
