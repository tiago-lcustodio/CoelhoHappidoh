"""A introdução de cada família de obstáculos é deliberadamente gradual."""
RELIEF=(.10,.23,.46,.55,.67,.76,.84,.91,.97,1.)
ALTITUDE=(0,0,.075,.12,.17,.21,.25,.28,.31,1/3)
def relief(stage):return RELIEF[stage-1] if stage<=10 else 1.
def altitude_ratio(stage):return ALTITUDE[stage-1] if stage<=10 else 1/3
def districts(stage):return 0 if stage<4 else 1 if stage<6 else 2 if stage<8 else 3
def rock_limit(stage):return 0 if stage<3 else 1 if stage<5 else 2 if stage<7 else 3 if stage<10 else 4
def soil_limit(stage,seed):
    if stage<3:return 0
    if stage<5:return 1
    if stage<7:return 2
    if stage<10:return 3+(seed%2)
    return 3+((stage+seed)%3)+(stage>=12)
