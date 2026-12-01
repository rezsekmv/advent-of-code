from util import *

data = get_data().split('\n')

D = defaultdict(int)
for i in data:
    D[i]+=1

S=dict(sorted(D.items(), key=lambda item: item[1]))
K=list(S.keys())

print(int(K[-1])*int(K[-2])*int(K[-3]))
print(int(K[0])*int(K[1])*int(K[2]))