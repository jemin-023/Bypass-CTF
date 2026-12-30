exec(open('chain.py').read())
dispatch=open('dispatch.txt').read().strip()
open('r01.html','w').write(dec(1,dispatch))
