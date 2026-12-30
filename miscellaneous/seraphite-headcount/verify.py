from lib import *
for n in range(1,22):p=dec(n,open(f'{D}/a{n-1}.txt',encoding='utf-8',newline='').read())
print('all 21 SHA-256 OK ->',p.decode())
