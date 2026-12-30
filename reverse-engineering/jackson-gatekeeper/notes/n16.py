from collections import Counter
def candidates(d, base=0):
    imp=d['impulses']; T=len(imp); R=d['readings']
    out=[]
    for dv in range(d['divisors'][0],d['divisors'][1]+1):
        for vf in range(d['final_velocity_bounds'][0],d['final_velocity_bounds'][1]+1):
            x=d['final_position']; v=vf; pos=[0]*T
            for t in range(T-1,-1,-1):
                pos[t]=x
                x=x-v; v=v-imp[t]+x//dv
            if not(d['initial_x_bounds'][0]<=x<=d['initial_x_bounds'][1] and d['initial_v_bounds'][0]<=v<=d['initial_v_bounds'][1]): continue
            for k in range(d['clock_shifts'][0],d['clock_shifts'][1]+1):
                for g in d['gain_options']:
                    c=Counter(); 
                    for r in R:
                        t=r['tick']+k-base
                        if 0<=t<T: c[r['sensor']-g*pos[t]]+=1
                    if not c: continue
                    b,n=c.most_common(1)[0]
                    if n>=len(R)-d['corrupt_count'] and d['bias_bounds'][0]<=b<=d['bias_bounds'][1]:
                        bad=sorted(r['tick'] for r in R if not(0<=r['tick']+k-base<T) or r['sensor']-g*pos[r['tick']+k-base]!=b)
                        out.append((x,v,dv,vf,k,g,b,bad))
    return out
def solve(j):
    d=j['evidence'][0]['json']
    c=candidates(d)
    assert len(c)==1, c
    x,v,dv,vf,k,g,b,bad=c[0]
    return f'{x},{v},{dv},{vf},{k},{g},{b}|'+','.join(map(str,bad))
