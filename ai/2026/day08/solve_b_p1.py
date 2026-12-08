import re
t=open("input.txt").read()
seed=re.search(r"Seed:\s*(\S+)",t).group(1)
st=int(re.search(r"start:\s*(\d+)",t).group(1))
ln=int(re.search(r"length:\s*(\d+)",t).group(1))
s=list(seed)
n=1
while len(s)<st-1+ln:
    s+=s[n-1:2*n-1][::-1]
    n+=1
print("".join(s[st-1:st-1+ln]))
