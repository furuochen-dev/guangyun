// 只给在读半叶绑定全书格序。首字和反切可以分处不同半叶。
const [bookOffsets,smallRhymes]={smallRhymes}
const rhymeCells=new WeakMap()
let litGroup,litCells=[]
function bindGroups(article){
 const offset=bookOffsets[article.id.slice(1)]
 const cells=article.querySelectorAll('.col.active:not(.meta) > :is(b[data-head],i)')
 if(!cells.length)return
 let lo=0,hi=smallRhymes.length
 while(lo<hi){
   const mid=(lo+hi)>>1
   if(smallRhymes[mid][0]<=offset)lo=mid+1
   else hi=mid
 }
 let group=lo-1
 cells.forEach((cell,i)=>{
   if(smallRhymes[group+1]?.[0]===offset+i)group++
   if(group<0)return
   const row=smallRhymes[group]
   if(cell.matches('b'))rhymeCells.set(cell,row)
   const [start,,sound,reading]=row
   if(offset+i===start||offset+i>=sound&&offset+i<sound+Array.from(reading).length){
     cell.dataset.small=start
     if(offset+i!==start&&reading.endsWith('切')&&offset+i<sound+2)cell.dataset.fan=offset+i-sound
   }
 })
 if(litGroup)lightGroup(litGroup,true)
}
function lightGroup(row,refresh=false){
 if(row===litGroup&&!refresh)return
 for(const cell of litCells)cell.classList.remove('smallLit')
 litGroup=row
 litCells=row?[...main.querySelectorAll('[data-small="'+row[0]+'"]')]:[]
 for(const cell of litCells)cell.classList.add('smallLit')
}
// 只在正文大字上停留后联网。音韵工具由当前页面共享，辞典结果仅在本页内存中复用。
const card=byId('wordCard')
let pinned=false,hoveredHead,hideDelay,activeQuery,phonology
const dictRoot='https://www.moedict.tw/'
const remoteTools='https://esm.sh/tshet-uinh-examples@20260629.0.1/es2022/tshet-uinh-examples.bundle.mjs'
const integrity='sha384-T3+NJjlh1K3i1OJzay8OjN61Nog8eYbKdnxN46zs5CiTEfAghk8sF++ZBum+wqC6'
const cooldown=new Map(),dictCache=new Map(),dictPending=new Map()
let nextLookup=0
function checkLimit(origin){
 const remaining=cooldown.get(origin)-Date.now()
 if(remaining>0)throw Error('查詢過於頻繁，請在 '+Math.ceil(remaining/1000)+' 秒後再試。')
}
async function request(url,hash){
 const origin=new URL(url).origin
 checkLimit(origin)
 const controller=new AbortController()
 const timeout=setTimeout(()=>controller.abort(),12000)
 try{
   const response=await fetch(url,{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',
     signal:controller.signal,integrity:hash||''})
   if(response.status===429){
     const retry=response.headers.get('Retry-After')?.trim()
     const until=retry&&/^\d+$/.test(retry)?Date.now()+Number(retry)*1000:Date.parse(retry)
     cooldown.set(origin,Math.max(cooldown.get(origin)||0,until>Date.now()?until:Date.now()+60000))
     checkLimit(origin)
   }
   if(response.status===404&&!hash)return null
   if(!response.ok)throw Error(String(response.status))
   return hash?await response.blob():await response.json()
 }finally{clearTimeout(timeout)}
}
function lookupError(error,fallback){
 return error.message?.startsWith('查詢過於頻繁')?error.message:fallback
}
async function lookupModern(char,signal){
 const url=dictRoot+'uni/'+encodeURIComponent(char)
 // 已发出的请求由页面共享。等待期间换字，则跳过尚未发出的请求。
 while(!signal.aborted){
   if(dictCache.has(url)){
     const entry=dictCache.get(url)
     dictCache.delete(url)
     dictCache.set(url,entry)
     return entry
   }
   if(dictPending.has(url))return dictPending.get(url)
   checkLimit(new URL(url).origin)
   const wait=nextLookup-Date.now()
   if(wait>0){
     await new Promise(resolve=>setTimeout(resolve,wait))
     continue
   }
   nextLookup=Date.now()+500
   const pending=request(url).then(entry=>{
     dictCache.set(url,entry)
     if(dictCache.size>512)dictCache.delete(dictCache.keys().next().value)
     return entry
   }).finally(()=>dictPending.delete(url))
   dictPending.set(url,pending)
   return pending
 }
}
async function loadPhonology(){
 const file=await request(remoteTools,integrity)
 const url=URL.createObjectURL(new Blob([file],{type:'text/javascript'}))
 try{return await import(url)}
 finally{URL.revokeObjectURL(url)}
}
function originalHead(cell){
 return cell.dataset.original||cell.textContent.trim()
}
function localRhyme(cell){
 const t=cell.closest('article').id.slice(1)
 const col=cell.closest('.col')
 const k=Array.prototype.indexOf.call(col.parentElement.children,col)+1
 for(let i=rhymes.length-1;i>=0;i--){
   const [v,title,tag,start]=rhymes[i]
   if(v===part(t)&&(positions.get(tag)<positions.get(t)||tag===t&&start<=k))return title.slice(-1)
 }
}
function el(tag,text,css){
 const node=document.createElement(tag)
 if(text)node.textContent=text
 if(css)node.className=css
 return node
}
function cardRow(label,text){
 const line=el('div',null,'wordRow')
 line.append(el('span',label),el('div',text))
 return line
}
function placeCard(){
 if(card.hidden||!hoveredHead)return
 const r=hoveredHead.getBoundingClientRect()
 const width=card.offsetWidth, height=card.offsetHeight
 const right=r.right
 let x=right+width<=innerWidth-8?right:r.left-width
 let y=r.top-15
 if(x<8){
   x=Math.max(8,(innerWidth-width)/2)
   const below=innerHeight-r.bottom>r.top
   card.style.maxHeight=Math.max(80,(below?innerHeight-r.bottom:r.top)-18)+'px'
   y=below?r.bottom+8:r.top-card.offsetHeight-8
 }
 card.style.left=x+'px'
 card.style.top=Math.max(6,Math.min(y,innerHeight-card.offsetHeight-8))+'px'
}
async function showSounds(char,rhymeName,signal,panel){
 try{
   phonology??=loadPhonology().catch(e=>{phonology=null;throw e})
   const lib=await phonology
   if(signal.aborted)return
   const find=x=>lib.from字頭([],x).filter(r=>r.來源?.文獻==='廣韻'&&r.音韻地位)
   let rows=find(char)
   const regular=regions.maps.tw[char]
   let note=''
   if(!rows.length&&regular){
     rows=find(regular)
     if(rows.length)note='參「'+regular+'」'
   }
   const same=rows.filter(r=>r.來源.韻目===rhymeName)
   if(!same.length&&rows.length)note+=' 未見本韻，列他韻'
   panel.replaceChildren()
   if(!rows.length)panel.textContent='音韻資料未收此字'
   if(note)panel.append(el('div',note,'wordNote'))
   for(const r of same.length?same:rows){
     const pos=r.音韻地位
     const item=el('div',null,'sound')
     const line=cardRow('廣韻地位',pos.描述+'　')
     if(r.反切){
       for(const [i,c] of Array.from(r.反切).entries()){
         const mark=el('span',c)
         mark.dataset.fan=i
         mark.soundPosition=pos
         line.lastChild.append(mark)
       }
       line.lastChild.append('切')
     }
     line.lastChild.append('〔'+r.來源.韻目+'韻〕')
     item.append(line)
     for(const [key,label] of [['wangli','王力擬音'],['panwuyun','潘悟雲擬音'],['baxter','白一平轉寫']]){
       try{item.append(cardRow(label,lib[key]()(pos,r.字頭)))}catch{}
     }
     panel.append(item)
   }
 }catch(error){
   if(!signal.aborted)panel.textContent=lookupError(error,'音韻資料暫時無法載入')
 }
 if(!signal.aborted)placeCard()
}
function external(label,url){
 const a=el('a',label+' ↗')
 a.href=url
 a.target='_blank'
 a.rel='noopener noreferrer'
 return a
}
function moeEntry(data){
 const senses=[]
 for(const sense of data?.heteronyms||[]){
   const definitions=(sense.definitions||[]).filter(d=>d.def?.trim())
   if(definitions.length)senses.push({...sense,definitions})
 }
 return senses.length?{title:data.title,senses}:null
}
function renderDefinition(entry,panel){
 const words=new Set()
 for(const sense of entry.senses){
   const defs=sense.definitions
   panel.append(cardRow(sense.pinyin||sense.bopomofo||'釋義',defs.slice(0,3).map(d=>d.def).join(' ')))
   for(const d of defs)for(const example of d.example||[]){
     for(const [,word] of example.matchAll(/「(\p{Script=Han}{2,4})」/gu)){
       if(word.includes(entry.title))words.add(word)
     }
   }
 }
 if(words.size){
   const line=cardRow('組詞','')
   for(const word of [...words].slice(0,8))line.lastChild.append(external(word,dictRoot+encodeURIComponent(word)))
   panel.append(line)
 }
}
async function showModern(char,signal,panel,link){
 try{
   for(const c of new Set([char,regions.maps.tw[char]].filter(Boolean))){
     const data=await lookupModern(c,signal)
     if(signal.aborted)return
     const entry=moeEntry(data)
     if(!entry)continue
     const title=entry.title||c
     link.href=dictRoot+encodeURIComponent(title)
     panel.replaceChildren()
     if(title!==char)panel.append(el('div','參「'+title+'」','wordNote'))
     renderDefinition(entry,panel)
     return
   }
   panel.textContent='萌典未找到釋義'
 }catch(error){
   if(!signal.aborted)panel.textContent=lookupError(error,'萌典暫時無法連線')
 }finally{
   if(!signal.aborted)placeCard()
 }
}
let viewingLeader=false
function openWord(cell,leader=false){
 if(!cell.isConnected||mode===1)return
 const group=rhymeCells.get(cell)
 viewingLeader=leader
 const char=leader?group[1]:originalHead(cell)
 const isHead=cell.matches('b[data-head]')
 const rhymeName=isHead?localRhyme(cell):null
 activeQuery=new AbortController()
 const {signal}=activeQuery
 const title=el('div',null,'wordTop')
 title.append(el('strong',char))
 const trace=!leader&&cell.querySelector('.variant-trace')
 if(trace)title.append(el('span','摹字 · 依此字查詢'))
 if(rhymeName)title.append(el('span',rhymeName+'韻'))
 const close=el('button','×')
 close.setAttribute('aria-label','關閉查字')
 close.onclick=closeWord
 if(cell.dataset.back){
   const back=el('button','目錄','back')
   back.onclick=()=>{closeWord();cell.click()}
   title.append(back)
 }
 const pin=el('button','固定','pin')
 pin.onclick=()=>pinned?closeWord():pinWord()
 title.append(pin,close)
 const sounds=el('div','正在查詢音韻…','sounds')
 const modern=el('div','正在查詢釋義…','modern')
 const heading=el('div','現代釋義','wordTitle')
 const link=external('萌典',dictRoot+encodeURIComponent(char))
 heading.append(link)
 const info=el('div',null,'groupInfo')
 if(group){
   const head=el('b',group[1])
   info.append('小韻 ')
   if(group[1]!==originalHead(cell)){
     const jump=el('button',null,'leaderLink')
     jump.append(head)
     jump.setAttribute('aria-label',leader?'返回'+originalHead(cell):'查小韻首字'+group[1])
     if(leader)jump.append('　返回「'+originalHead(cell)+'」')
     jump.onclick=()=>{
       // 保持原字作為定位點，首字在另一半葉時也不必翻頁。
       activeQuery?.abort()
       hideFan()
       openWord(cell,!leader)
       pinWord()
     }
     info.append(jump)
   }else info.append(head)
   info.append('　')
   for(const [i,c] of Array.from(group[3]).entries()){
     const glyph=el('span',c)
     if(group[3].endsWith('切')&&i<2)glyph.dataset.fan=i
     info.append(glyph)
   }
 }
 card.replaceChildren(title)
 if(trace){
   const {ids,sbgy,candidate}=trace.dataset
   const code=candidate.codePointAt(0).toString(16).toUpperCase()
   const note=el('div','原刻 IDS　'+ids,'traceInfo')
   note.append(el('div','索引候選　'+candidate+' U+'+code+' · kSBGY '+sbgy))
   note.title='依 Unihan 17.0 的《宋本廣韻》字位索引列出，原刻字形與候選字形有別，尚未確認統合。'
   card.append(note)
 }
 if(isHead)card.append(info,sounds)
 card.append(heading,modern)
 card.style.maxHeight=''
 card.hidden=false
 card.scrollTop=0
 placeCard()
 if(isHead)showSounds(char,rhymeName,signal,sounds)
 showModern(char,signal,modern,link)
}
// 只响应正文里实际选中的一个汉字。非字头没有所属韵目的读音信息。
let selecting=false,selectionCard=false
function selectedGlyph(){
 const selection=window.getSelection()
 if(!selection?.rangeCount||selection.isCollapsed||mode===1)return
 const text=selection.toString().trim()
 if(!/^\p{Script=Han}$/u.test(text))return
 const range=selection.getRangeAt(0)
 const node=range.startContainer
 const start=node.nodeType===Node.TEXT_NODE?node.parentElement:node.childNodes[range.startOffset]||node
 const cell=(start.nodeType===Node.TEXT_NODE?start.parentElement:start).closest('.col b,.col i')
 if(cell&&main.contains(cell)&&cell.textContent.trim()===text)return cell
}
function showSelection(){
 if(selecting||pinned)return
 const cell=selectedGlyph()
 if(selectionCard&&cell!==hoveredHead)closeWord()
 if(!cell||selectionCard||document.querySelector('dialog[open]'))return
 if(hoveredHead===cell&&!card.hidden){
   clearTimeout(hideDelay)
   selectionCard=true
   return
 }
 closeWord()
 hoveredHead=cell
 selectionCard=true
 lightGroup(rhymeCells.get(cell))
 openWord(cell)
}
// 拖选过程中不查询途经的字，松手时直接显示结果。
main.addEventListener('pointerdown',()=>{selecting=true})
document.addEventListener('pointerup',()=>{
 if(!selecting)return
 selecting=false
 showSelection()
})
document.addEventListener('pointercancel',()=>{selecting=false})
window.addEventListener('blur',()=>{selecting=false})
document.addEventListener('selectionchange',showSelection)
function pinWord(){
 clearTimeout(hideDelay)
 pinned=true
 card.querySelector('.pin').textContent='已固定'
 hoveredHead.classList.add('pinned')
}
function closeWord(){
 viewingLeader=false
 selectionCard=false
 lightGroup(null)
 hideFan()
 pinned=false
 hoveredHead?.classList.remove('pinned')
 clearTimeout(hideDelay)
 activeQuery?.abort()
 activeQuery=null
 hoveredHead=null
 card.hidden=true
 card.replaceChildren()
}
function leaveWord(){
 if(pinned||selectionCard)return
 clearTimeout(hideDelay)
 hideDelay=setTimeout(closeWord,180)
}
main.addEventListener('pointerover',e=>{
 const cell=e.target.closest('b[data-head]')
 if(!cell||e.pointerType==='touch'||cell.contains(e.relatedTarget))return
 if(pinned){lightGroup(rhymeCells.get(cell));return}
 if(datePinned||e.buttons||selectedGlyph())return
 if(hoveredHead===cell&&!card.hidden){clearTimeout(hideDelay);return}
 closeWord()
 hoveredHead=cell
 lightGroup(rhymeCells.get(cell))
 openWord(cell)
})
main.addEventListener('pointerout',e=>{
 if(pinned){
   const cell=e.target.closest('b[data-head]')
   if(cell&&!cell.contains(e.relatedTarget))lightGroup(rhymeCells.get(hoveredHead))
   return
 }
 if(hoveredHead&&hoveredHead.contains(e.target)&&!hoveredHead.contains(e.relatedTarget))leaveWord()
})
// 按下浮窗按钮时保留原选区，避免按钮在 click 前随选区消失。
card.addEventListener('mousedown',e=>{
 if(selectionCard&&e.target.closest('button,a'))e.preventDefault()
})
card.onpointerenter=()=>clearTimeout(hideDelay)
card.onpointerleave=leaveWord
main.addEventListener('click',e=>{
 const selected=selectedGlyph()
 if(selected&&selected.contains(e.target)){
   e.stopPropagation()
   showSelection()
   return
 }
 const cell=e.target.closest('b[data-head]')
 if(!cell||e.target.closest('.inspect')||cell.dataset.back&&!pinned){
   closeWord()
   return
 }
 e.stopPropagation()
 if(pinned&&cell===hoveredHead&&!viewingLeader){closeWord();return}
 if(viewingLeader||cell!==hoveredHead||card.hidden){
   closeWord()
   hoveredHead=cell
   lightGroup(rhymeCells.get(cell))
   openWord(cell)
 }
 pinWord()
},true)
function onBookScroll(){
 hideFan()
 if(!pinned)closeWord()
}
main.addEventListener('scroll',onBookScroll,{passive:true})
window.addEventListener('scroll',onBookScroll,{passive:true})
window.addEventListener('resize',closeWord)
window.addEventListener('keydown',e=>{if(e.key==='Escape')closeWord()})
document.querySelector('header').addEventListener('pointerdown',closeWord)

// 切上字与切下字独立查音，不替换已经固定的字头。
const fanTip=el('div',null,'fanTip')
fanTip.hidden=true
document.body.append(fanTip)
let fanCell,fanDelay
function hideFan(){
 clearTimeout(fanDelay)
 fanCell=null
 fanTip.hidden=true
 fanTip.replaceChildren()
}
function placeFan(cell){
 const r=cell.getBoundingClientRect()
 fanTip.hidden=false
 fanTip.style.left=Math.max(6,Math.min(r.left,innerWidth-fanTip.offsetWidth-6))+'px'
 fanTip.style.top=(r.top>fanTip.offsetHeight+6?r.top-fanTip.offsetHeight-5:r.bottom+5)+'px'
}
async function showFan(cell){
 const char=originalHead(cell),upper=cell.dataset.fan==='0',pos=cell.soundPosition
 fanTip.append(el('strong',char),upper?'　反切上字':'　反切下字')
 const panel=el('div','正在查詢擬音…')
 fanTip.append(panel)
 placeFan(cell)
 try{
   phonology??=loadPhonology().catch(e=>{phonology=null;throw e})
   const lib=await phonology
   if(fanCell!==cell||!cell.isConnected)return
   const find=c=>lib.from字頭([],c).filter(r=>r.來源?.文獻==='廣韻'&&r.音韻地位)
   let rows=find(char)
   const regular=regions.maps.tw[char]
   panel.replaceChildren()
   if(!rows.length&&regular){
     rows=find(regular)
     if(rows.length)panel.append('參「'+regular+'」')
   }
   if(pos){
     const same=rows.filter(({音韻地位:p})=>upper?p.母===pos.母:p.韻===pos.韻&&p.聲===pos.聲)
     if(same.length)rows=same
   }
   if(!rows.length)panel.append('未見此字的廣韻資料')
   for(const r of rows){
     const p=r.音韻地位
     const line=el('div',p.描述)
     for(const [key,label] of [['wangli','王力'],['panwuyun','潘悟雲']]){
       try{line.append('　'+label+' '+lib[key]()(p,r.字頭))}catch{}
     }
     panel.append(line)
   }
 }catch(error){panel.textContent=lookupError(error,'音韻資料暫時無法載入')}
 if(fanCell===cell&&cell.isConnected)placeFan(cell)
}
document.addEventListener('pointerover',e=>{
 const cell=e.target.closest('[data-fan]')
 if(!cell||cell===fanCell||e.pointerType==='touch')return
 hideFan()
 fanCell=cell
 fanDelay=setTimeout(()=>showFan(cell),180)
})
document.addEventListener('pointerout',e=>{
 if(fanCell?.contains(e.target)&&!fanCell.contains(e.relatedTarget))hideFan()
})
card.addEventListener('scroll',hideFan)
