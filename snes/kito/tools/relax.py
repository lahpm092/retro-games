"""Turn branches that are out of reach into an inverted branch over a jump."""
import re,subprocess,sys
INV={'bcs':'$90','bcc':'$b0','beq':'$d0','bne':'$f0','bmi':'$10','bpl':'$30','bvs':'$50','bvc':'$70'}
for n in range(12):
    r=subprocess.run(['./build.sh'],capture_output=True,text=True); t=r.stdout+r.stderr
    e=re.findall(r'(rom/\S+?):(\d+): error: \(Erelative_branch_out_of_bounds\).*?\[(\w+) (\S+)\]',t)
    if not e: break
    fs={}
    for f,l,op,lab in e:
        L=fs.setdefault(f,open(f).read().split('\n')); i=int(l)-1
        assert re.search(rf'\b{op}\s+{re.escape(lab)}(\s|$)',L[i]),(f,l,L[i])
        new=f'jmp {lab}' if op=='bra' else f'db {INV[op]},$03 : jmp {lab}'
        L[i]=re.sub(rf'\b{op}\s+{re.escape(lab)}(?=\s|$)',lambda m:new,L[i],count=1)
    for f,L in fs.items(): open(f,'w').write('\n'.join(L))
    print('relaxed',len(e))
print('\n'.join(x for x in t.split('\n') if 'deprecated' not in x))
