"""Independent state-transition model used for model-based tests."""
import json
import random
from pathlib import Path

class Model:
    def __init__(self):
        self.reset()

    def reset(self):
        self.phase=1
        self.player=15
        self.shot_x=15
        self.shot_y=-1
        self.score=0
        self.clock=0
        self.remaining=6
        self.x=[3,8,13,18,23,28]
        self.y=[1,3,0,2,1,3]
        self.alive=[1]*6

    def step(self, action):
        if action&8:
            self.reset()
            return
        if self.phase!=1:
            return
        if action&3==1:
            self.player=max(0,self.player-1)
        elif action&3==2:
            self.player=min(31,self.player+1)
        if self.shot_y>=0:
            self.shot_y-=1
        elif action&4:
            self.shot_x=self.player
            self.shot_y=17
        if self.shot_y>=0:
            for i,(x,y,is_alive) in enumerate(zip(self.x,self.y,self.alive)):
                if is_alive and x==self.shot_x and y in (self.shot_y,self.shot_y+1):
                    self.alive[i]=0
                    self.score+=10
                    self.remaining-=1
                    self.shot_y=-1
                    if self.remaining==0:
                        self.phase=2
                        return
                    break
        self.clock+=1
        if self.clock==12:
            self.clock=0
            for i,is_alive in enumerate(self.alive):
                if is_alive:
                    self.y[i]+=1
                    if self.y[i]>=18:
                        self.phase=3
                        return

    def state(self):
        return [self.phase,self.player,self.shot_x,self.shot_y,self.score,self.clock,self.remaining,
                *self.x,*self.y,*self.alive]

    def bot(self):
        candidates=[x for x,live in zip(self.x,self.alive) if live]
        if not candidates or self.phase!=1:
            return 0
        target=min(candidates,key=lambda x:abs(x-self.player))
        return 1 if self.player>target else 2 if self.player<target else 4

STATE_ADDRESSES=[1,2,3,4,5,6,7,*range(16,22),*range(24,30),*range(32,38)]

def sequences():
    yield "idle_loss", [0]*230
    yield "walls_and_restart", [1]*45+[2]*80+[3]*20+[8]+[4]*25
    m=Model(); actions=[]
    for _ in range(220):
        if m.phase!=1: break
        action=m.bot(); actions.append(action);m.step(action)
    yield "bot_win",actions
    for seed in range(32):
        rng=random.Random(seed)
        yield f"random_{seed}",[8 if rng.randrange(50)==0 else rng.randrange(8) for _ in range(450)]

def traces():
    result=[]
    for label,actions in sequences():
        model=Model()
        states=[model.state()]
        for action in actions:
            model.step(action);states.append(model.state())
        result.append({"name":label,"inputs":actions,"states":states})
    return {"addresses":STATE_ADDRESSES,"traces":result}

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(traces(),separators=(",",":")),encoding="utf-8")
    print("Generated independent model traces")
