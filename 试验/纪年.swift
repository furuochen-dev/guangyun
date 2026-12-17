import WebKit
let app=NSApplication.shared
let width=Int(CommandLine.arguments.dropFirst().first ?? "1280")!
let web=WKWebView(frame:NSRect(x:0,y:0,width:width,height:width<800 ? 844 : 1060))
let url=URL(fileURLWithPath:FileManager.default.currentDirectoryPath+"/廣韻靜嘉堂藏本.html")
web.loadFileURL(url,allowingReadAccessTo:url.deletingLastPathComponent())
func runTest(){
 if web.isLoading { DispatchQueue.main.asyncAfter(deadline:.now()+0.2){runTest()};return }
 web.evaluateJavaScript("""
 (()=>{
 const log=[]
 function check(test,name){if(!test)throw Error(name)}
 const fixed=new Date(2026,11,17)
 const cases=[['1008-01-02','1007 年 12 月 27 日',372167,'1018 年 11 月 15 天'],['1008-07-16','1008 年 7 月 10 日',371971,'1018 年 5 月 1 天']]
 for(const [value,julian,days,span] of cases){
   const lines=dateLines(value,fixed)
   check(lines[1].join(' ').includes(julian)&&lines[3][0].replaceAll(',','').includes(String(days))&&lines[2].join(' ').includes(span),lines)
 }
 check(dateLines('-221',fixed)[1].includes('2246'),'公元前')
 check(dateLines('1008-07-16',new Date(2024,2,1))[2].join(' ').includes('7 月 14 天'),'閏日')
 const today=new Date()
 const groups=new Set()
 for(const t of tags){
   if(!book.get(t).textContent.includes('data-era='))continue
   const tmp=document.createElement('div')
   tmp.innerHTML=reading(t)
   for(const start of tmp.querySelectorAll('[data-era][tabindex]')){
     const k=start.dataset.era
     const text=[...tmp.querySelectorAll('[data-era="'+k+'"]')].map(originalHead).join('')
     check(text===eras[k][0],text)
     groups.add(t+k)
   }
 }
 check(groups.size===67,'全書紀年 '+groups.size)
 for(const t of ['004L','005R','007R','008L','095R','178R','253R','284R']){
   go(t)
   const glyphs=[...byId('p'+t).querySelectorAll('[data-era]')]
   for(const cell of glyphs){
     cell.dispatchEvent(new PointerEvent('pointerover',{bubbles:true,pointerType:'mouse'}))
     const r=dateTip.getBoundingClientRect()
     check(!dateTip.hidden&&r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight,'位置 '+t)
     if(t==='004L'||t==='005R'){
       const rows=[...dateTip.querySelectorAll('.dateRow:not(.dateTotal)')]
       check(rows.length===3&&rows[0].textContent.includes('格里曆')&&rows[0].lastChild.textContent==='*反推','曆名')
       for(const i of [2,4,6])check(new Set(rows.map(row=>row.children[i].getBoundingClientRect().x)).size===1,'單位對齊')
       check(dateTip.querySelector('.dateTotal').lastChild.getBoundingClientRect().x===rows[2].children[6].getBoundingClientRect().x,'總天數對齊')
       check(dateTip.scrollWidth<=dateTip.clientWidth,'日期溢出')
       check(getComputedStyle(rows[0].lastChild).fontStyle==='italic','反推斜體')
     }
     check(dateTip.innerText.includes(eras[cell.dataset.era][0]),'顯示 '+t)
     cell.dispatchEvent(new PointerEvent('pointerout',{bubbles:true,pointerType:'mouse'}))
     check(dateTip.hidden,'離開')
   }
 }
 go('284R')
 const entries=byId('p284R').querySelectorAll('[data-era][tabindex]')
 const fire=(b,type)=>b.dispatchEvent(new PointerEvent(type,{bubbles:true,pointerType:'mouse'}))
 fire(entries[0],'pointerover')
 entries[0].click()
 const first=dateTip.innerText
 fire(entries[0],'pointerout')
 fire(entries[1],'pointerover')
 check(datePinned&&!dateTip.hidden&&dateTip.innerText===first,'固定')
 check(getComputedStyle(dateTip).pointerEvents==='auto','可選取')
 const sel=getSelection()
 sel.selectAllChildren(dateTip.querySelector('strong'))
 check(sel.toString()==='天賜四年','複製文字')
 sel.removeAllRanges()
 entries[1].click()
 check(datePinned&&dateTip.innerText!==first,'切換')
 dateCells.at(-1).click()
 check(dateTip.hidden&&!datePinned,'同一紀年關閉')
 entries[0].dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}))
 check(datePinned,'鍵盤固定')
 dateTip.querySelector('button').click()
 check(dateTip.hidden,'關閉按鈕')
 return JSON.stringify([innerWidth,groups.size,'OK'])
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 print(r!);exit(0)
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
