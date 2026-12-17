// 只索引正文大字，按本半叶的字头序号定位，不受转换影响。
const headColumns={headColumns},headTraces={headTraces},pairs={pairs}
const searchBox=byId('search'),query=byId('query'),exactOnly=byId('exactOnly')
const matches=byId('matches'),summary=byId('summary')
const headIndex=new Map(),relations=new Map()
function prepareIndex(){
 if(headIndex.size)return
 for(const t of tags){
   let i=0
   headColumns[t]?.forEach((s,k)=>{
     for(const ch of s){
       if(!headIndex.has(ch))headIndex.set(ch,[])
       i++
       headIndex.get(ch).push({t,k:k+1,i,trace:headTraces[t+'-'+i]})
     }
   })
 }
 function relate(a,b,kind,source){
   if(!relations.has(a))relations.set(a,new Map())
   if(!relations.get(a).has(b))relations.get(a).set(b,{kind,source})
 }
 pairs.groups.forEach((data,i)=>{
   const seq=Array.from(data)
   for(let j=0;j<seq.length;j+=3){
     const source=pairs.sources[seq[j+2]]
     relate(seq[j],seq[j+1],i+1,source)
     relate(seq[j+1],seq[j],i+1,source)
   }
 })
 for(const [regionKey,map] of Object.entries(regions.maps)){
   for(const [a,b] of Object.entries(map)){relate(a,b,2,regionKey);relate(b,a,2,regionKey)}
 }
}
const tableNames={
 STCharacters:'OpenCC 簡繁表',TSCharacters:'OpenCC 繁簡表',
 TWVariants:'OpenCC 臺灣異體表',HKVariants:'OpenCC 香港異體表',
 JPShinjitaiCharacters:'OpenCC 日本新字體表',
 variants:'《通用規範漢字表》','twedu-variants':'臺灣教育部異體字表（CJKVI）',
 cn:'本書大陸簡體轉換表',tw:'本書臺灣用字轉換表',hk:'本書香港用字轉換表',jp:'本書日本用字轉換表',
 NFC:'Unicode NFC 正規化'
}
function indexRhyme(t,k){
 const list=rhymes.filter(r=>r[0]===part(t))
 for(let i=list.length-1;i>=0;i--){
   const [,title,tag,start]=list[i]
   if(positions.get(tag)<positions.get(t)||tag===t&&start<=k)return {title,order:i+1}
 }
}
function searchOrder(t,selected){
 let offset=Number(selected.slice(1))
 for(const [k,s] of (headColumns[t]||[]).entries()){
   offset-=Array.from(s).length
   if(offset<=0)return indexRhyme(t,k+1)?.order
 }
}
function variantsFor(char){
 const found=new Map([[char,{rank:0,path:[]}]])
 if(!exactOnly.checked){
   function add(from,to,rank,source){
     if(!found.has(to))found.set(to,{rank,path:[...found.get(from).path,{from,to,source}]})
   }
   const base=char.normalize('NFC')
   if(base!==char)add(char,base,2,'NFC')
   for(const [x,edge] of relations.get(base)||[])add(base,x,edge.kind,edge.source)
   // 只延伸一层，保留实际走过的字表和中间字。
   for(const c of [...found.keys()]){
     for(const [x,edge] of relations.get(c)||[])add(c,x,3,edge.source)
   }
   // 地区转换表可能合并了两步。能查到原始字表时，展开显示。
   for(const [x,hit] of found){
     if(!['cn','tw','hk','jp'].includes(hit.path.at(-1)?.source))continue
     for(const [mid,first] of relations.get(base)||[]){
       const second=relations.get(mid)?.get(x)
       if(!second||!pairs.sources.includes(first.source)||!pairs.sources.includes(second.source))continue
       hit.path=[...found.get(base).path,{from:base,to:mid,source:first.source},{from:mid,to:x,source:second.source}]
       break
     }
   }
 }
 return [...found].filter(([x])=>headIndex.has(x)).sort((a,b)=>a[1].rank-b[1].rank)
}
function explainPath(path){
 const box=el('div',null,'matchPath')
 for(const {from,to,source} of path){
   const line=el('div')
   line.append(el('span',from+' → '+to),el('small',tableNames[source]))
   box.append(line)
 }
 return box
}
function searchHeads(){
 matches.replaceChildren()
 const raw=query.value.trim()
 summary.textContent='只查五卷正文大字，依底本原字列出。'
 if(!raw)return
 prepareIndex()
 const hex=raw.match(/^U\+([0-9a-f]{4,6})$/i)
 const input=hex&&Number.parseInt(hex[1],16)<=0x10ffff?String.fromCodePoint(parseInt(hex[1],16)):raw
 const wanted=[...new Set(Array.from(input).filter(c=>headIndex.has(c)||relations.has(c)||/\p{Script=Han}/u.test(c)))].slice(0,12)
 if(!wanted.length){summary.textContent='請輸入漢字或 Unicode 碼位。';return}
 let count=0,groups=0
 for(const char of wanted){
   const results=variantsFor(char)
   if(wanted.length>1)matches.append(el('h3',char+(results.length?'':'　未收此字')))
   for(const [x,{rank,path}] of results){
     const hits=headIndex.get(x).filter(hit=>!exactOnly.checked||!hit.trace)
     if(!hits.length)continue
     const row=el('div',null,'result')
     row.append(el('strong',x),el('span',hits.every(h=>h.trace)?'摹字':['原字','繁簡','異體','相關字形'][rank]))
     const dest=el('div')
     for(const {t,k,i,trace} of hits){
       const {title}=indexRhyme(t,k)
       const a=el('a',names[part(t)].split(' ')[1]+' · '+title+'　'+pageName(t)+(trace?' · 摹字 '+trace:''))
       a.href=anchorFor(t,'h'+i)
       a.title='跳至「'+x+'」 · '+pageName(t)+' · 右起第 '+k+' 欄'
       a.setAttribute('aria-label',a.title+' · '+title)
       a.onclick=e=>{
         if(e.metaKey||e.ctrlKey||e.shiftKey)return
         e.preventDefault()
         searchBox.close()
         if(mode===1)modes[0].click()
         go(t,'h'+i)
       }
       dest.append(a)
       count++
     }
     row.append(dest)
     if(path.length)row.append(explainPath(path))
     matches.append(row)
     groups++
   }
 }
 summary.textContent=count?groups+' 個字形，'+count+' 處字頭。'+(exactOnly.checked?'':'箭頭表示查找方向，字義未必相同。'):'正文未見匹配的字頭。'
}
function openSearch(){
 closeWord()
 closeMenu()
 searchBox.showModal()
 query.select()
 searchHeads()
}
byId('openSearch').onclick=openSearch
query.oninput=e=>{if(!e.isComposing)searchHeads()}
query.oncompositionend=searchHeads
exactOnly.onchange=searchHeads
query.onkeydown=e=>{
 if(e.key==='Enter'&&!e.isComposing)matches.querySelector('a')?.click()
}
window.addEventListener('keydown',e=>{
 if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.target.matches('input')&&!document.querySelector('dialog[open]')){
   e.preventDefault()
   openSearch()
 }
})
function showHit(order){
 const head=byId('p'+current)?.querySelectorAll('b[data-head]')[Number(order.slice(1))-1]
 if(!head)return
 if(scrolling){
   const bounds=head.getBoundingClientRect()
   const view=main.getBoundingClientRect()
   if(bounds.left<view.left)main.scrollLeft-=Math.min(stride-main.clientWidth,view.left-bounds.left+main.clientWidth/3)
 }else requestAnimationFrame(()=>head.scrollIntoView({block:'center'}))
 head.animate([{background:'#eac585',color:'#812412'},{background:'#f4d8a3',color:'#812412',offset:.72},{background:'transparent'}],{duration:3700})
}
