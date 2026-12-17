// 日期表中完整日期采用逆推格里历。以读者当地的今天为准，按民用日历计日。
const eras={dates}
const dateTip=el('aside',null,'dateTip')
dateTip.id='dateTip'
dateTip.setAttribute('role','tooltip')
dateTip.hidden=true
document.body.append(dateTip)
let dateCells=[],datePinned=false
function hideDate(){
 datePinned=false
 dateTip.classList.remove('fixed')
 dateTip.setAttribute('role','tooltip')
 dateCells[0]?.setAttribute('aria-expanded','false')
 for(const cell of dateCells)cell.classList.remove('dateLit')
 dateCells=[]
 dateTip.hidden=true
}
function dateLines(value,today=new Date()){
 const now=today.getFullYear(),month=today.getMonth(),day=today.getDate()
 if(value==='?')return []
 if(value.includes(':')){
   const [start,end]=value.split(':').map(Number)
   return ['年號行用於 '+start+'–'+end+' 年','距今約 '+(now-end)+'–'+(now-start)+' 年']
 }
 if(!value.includes('-',1)){
   const y=Number(value)
   return ['公元'+(y<0?'前 ':' ')+Math.abs(y)+' 年','距今約 '+(now-y-(y<0?1:0))+' 年']
 }
 const [y,m,d]=value.split('-').map(Number)
 const ms=86400000
 const start=Date.UTC(y,m-1,d),end=Date.UTC(now,month,day)
 // 先数已满的月，再算余日。本书两个完整日期均在每月 16 日以前。
 const months=(now-y)*12+month-(m-1)-(day<d?1:0)
 const days=(end-Date.UTC(y,m-1+months,d))/ms
 const julian=new Date(start-ms*(Math.floor(y/100)-Math.floor(y/400)-2))
 return [
   ['格里曆',y,'年',m,'月',d,'日','*反推'],
   ['儒略曆',julian.getUTCFullYear(),'年',julian.getUTCMonth()+1,'月',julian.getUTCDate(),'日'],
   ['距今',Math.floor(months/12),'年',months%12,'月',days,'天'],
   [((end-start)/ms).toLocaleString('zh-Hant'),'天']]
}
function dateRow(line){
 if(!Array.isArray(line))return el('div',line)
 const row=el('div',null,line.length===2?'dateRow dateTotal':'dateRow')
 line.forEach((field,i)=>row.append(el(i===7?'em':'span',String(field))))
 return row
}
function showDate(cell){
 if(dateCells.includes(cell))return
 hideDate()
 if(!pinned&&!selectionCard)closeWord()
 const key=cell.dataset.era
 const [text,value,note]=eras[key]
 dateCells=[...cell.closest('article').querySelectorAll('[data-era="'+key+'"]')]
 for(const glyph of dateCells)glyph.classList.add('dateLit')
 const close=el('button','×')
 close.setAttribute('aria-label','關閉紀年')
 close.onclick=hideDate
 dateTip.replaceChildren(el('strong',text),close)
 for(const line of dateLines(value))dateTip.append(dateRow(line))
 dateTip.append(el('small',note))
 dateTip.hidden=false
 const r=cell.getBoundingClientRect()
 const w=dateTip.offsetWidth,h=dateTip.offsetHeight
 let x=r.right+8,y=r.top-h/2
 if(x+w>innerWidth-6)x=r.left-w-8
 if(x<6){
   x=(innerWidth-w)/2
   y=r.top>h+8?r.top-h-8:r.bottom+8
 }
 dateTip.style.left=x+'px'
 dateTip.style.top=Math.max(6,Math.min(y,innerHeight-h-6))+'px'
}
function toggleDate(cell){
 if(datePinned&&dateCells.includes(cell)){
   hideDate()
   return
 }
 closeWord()
 showDate(cell)
 datePinned=true
 dateTip.classList.add('fixed')
 dateTip.setAttribute('role','region')
 dateCells[0].setAttribute('aria-expanded','true')
}
for(const event of ['pointerover','focusin']){
 main.addEventListener(event,e=>{
   const cell=e.target.closest('[data-era]')
   if(!datePinned&&cell&&!selectedGlyph())showDate(cell)
 })
}
main.addEventListener('click',e=>{
 const cell=e.target.closest('[data-era]')
 if(cell&&!selectedGlyph())toggleDate(cell)
})
main.addEventListener('keydown',e=>{
 const cell=e.target.closest('[data-era]')
 if(cell&&!e.repeat&&(e.key==='Enter'||e.key===' ')){
   e.preventDefault()
   toggleDate(cell)
 }
})
for(const event of ['pointerout','focusout']){
 main.addEventListener(event,e=>{
   if(datePinned||e.pointerType==='touch')return
   if(dateCells.includes(e.target)&&!dateCells.includes(e.relatedTarget))hideDate()
 })
}
document.addEventListener('pointerdown',e=>{
 if(dateCells.length&&!e.target.closest('[data-era],#dateTip'))hideDate()
})
document.addEventListener('selectionchange',()=>{if(dateCells.length&&selectedGlyph())hideDate()})
window.addEventListener('keydown',e=>{if(e.key==='Escape')hideDate()})
window.addEventListener('resize',hideDate)
function scrollDate(){if(!datePinned&&dateCells.length)hideDate()}
window.addEventListener('scroll',scrollDate,{passive:true})
main.addEventListener('scroll',scrollDate,{passive:true})
