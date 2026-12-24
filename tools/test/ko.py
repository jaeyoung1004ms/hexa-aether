import sys
s=open('/home/claude/t/rec.py').read()
WHO=sys.argv[1]
MASTER='true' if WHO in('warlord','summoner','paladin','thief','mage','ranger','assassin','eclipse') else 'false'
s=s.replace("const def=g.SUMMON_DEFS[0];","const def=g.SUMMON_DEFS[0];")
i=s.index("     await W(350);await g.performAttack(M,L");j=s.index("on=false;return o}",i)
s=s[:i]+"     M.def=0;const hx=[];await W(350);M.hp=50;await g.performAttack(L,M,{ignoreCounter:true});await W(700);M.hp=1;M.isMaster=@@M@@;M.team='ai';g.performAttack(L,M,{ignoreCounter:true}).catch(()=>{});await W(3300);"+s[j:]
s=s.replace("f'attack_{WHO}.gif'","f'hit_{WHO}.gif'").replace("f'ai_{WHO}.png'","f'hi_{WHO}.png'")
a=s.index("idx=[next(");b=s.index("Image.fromarray(np.vstack",a)
s=s[:a]+"n=len(R);b=int(n*.33);idx=[b+int((n-b)*k/12) for k in range(12)]\n"+"Image.fromarray(np.vstack([np.hstack([im[i] for i in idx[r:r+4]]) for r in(0,4,8)])).save(f'hi_{WHO}.png')\n"
s=s.replace('@@M@@',MASTER)
exec(compile(s,'ko','exec'))
