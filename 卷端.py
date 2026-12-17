from pathlib import Path
# 卷首目录和卷末题记另存，正文按已辨认的各栏末串切开。
ends={
'073R':['前先也','又漢複','遠也芊'],
'131L':[],
'183R':['𠑆行'],
'192R':['龜背魚尾','馬氏羌所居','贛賜也','杯笿名','古縣名在益州','冰凍又音','似羊一角','紅切𤗇'],
'244R':['作㸥䳻','去聲一','輕也䀀','鏌鋣','青冥六曰','今借爲欠','富春渚上也'],
'252R':['𡲃籀文'],
'301R':['田甲器𩋊','巨業切五㭘','其輒二切','滅齊子孫','恐受'],
}
start={'073R':6,'131L':9,'192R':1,'252R':8}
def special(g,t,a,b):
    body=[];i=a
    for hint in ends[t]:
        j=g.S.index(hint,i,b)+len(hint)
        body.append(g.render(i,j));i=j
    if i<b:body.append(g.render(i,b))
    if t in start:
        n=start[t]
        p=Path('补录',t+'.txt')
        toc=p.read_text().splitlines() if p.exists() else ['']*n
        assert len(toc)==n
        return toc+body
    if t=='183R':return body+['','#廣韻上聲卷第三','','#　　新添類隔更音和切','否[並鄙|切]貯[知呂|切]縹[偏小|切]摽[頻小|切]票[邊小|切]','','','']
    if t=='244R':return body+['#廣韻去聲卷第四','#　　新添類隔更音和切','俵[賓廟|切]窆[班驗|切]']
    if t=='301R':return body+['','#廣韻入聲卷第五','','']
