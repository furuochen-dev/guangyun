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
 function input(value){
   leaf.focus()
   leaf.value=value
   leaf.dispatchEvent(new Event('input'))
 }
 function key(el,key){el.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true,cancelable:true}))}
 check(!convert.checked&&region.disabled&&when.disabled&&region.options.length===4,'轉換初值')
 go(tags[0])
 check(byId('prevVolume').disabled,'卷前邊界')
 for(const step of [1,-1]){
   for(let j=1;j<volume.length;j++){
     const i=volume.selectedIndex+step
     byId(step>0?'nextVolume':'prevVolume').click()
     check(current===tags.find(t=>part(t)===volume.options[i].value),'切卷 '+i)
   }
   check(byId(step>0?'nextVolume':'prevVolume').disabled,'切卷邊界')
 }
 for(const [i,t] of tags.entries()){
   if(i!==tags.length-1&&!tags[i+1].endsWith('C'))continue
   go(t)
   for(const n of [0,2]){
     modes[n].click()
     const frame=getComputedStyle(byId('p'+t).querySelector('.leaf'))
     check(parseFloat(frame.borderLeftWidth)>0&&frame.borderLeftWidth===frame.borderTopWidth,'冊末左框 '+t)
   }
 }
 modes[0].click()
 for(const tag of tags.filter(t=>t.endsWith('C'))){
   go(tag)
   for(const n of [0,1,2]){
     modes[n].click()
     trackPage()
     const gap=main.getBoundingClientRect().right-byId('p'+tag).querySelector('section').getBoundingClientRect().right
     check(current===tag&&Math.abs(gap-stride/8)<1.6,'封面留白 '+tag+' '+gap+' '+stride)
     next.click()
     trackPage()
     check(current===tags[positions.get(tag)+1],'跨冊頁序')
     prev.click()
   }
 }
 modes[0].click()
 check(decodeURIComponent(anchorFor('011R',1))==='#卷一-上平聲-一東-11右','可讀定位')
 check(parseAnchor('#p011R~1').join('~')==='011R~1','舊書籤')
 check([...leafLinks].every(([id,hash])=>parseAnchor(hash).join('~')===id),'全書定位')
 go('026R','h11')
 const hash=location.hash
 check(decodeURIComponent(hash).includes('六脂-芘-26右-字11')&&parseAnchor(hash).join('~')==='026R~h11','字頭定位')
 byId('downloadButton').click()
 const downloads=byId('downloads')
 check(downloads.open&&downloads.scrollWidth<=downloads.clientWidth,'下載視窗')
 const files=[...downloads.querySelectorAll('a[download]')]
 check(files.length===2&&files.every(a=>!a.hash&&decodeURIComponent(a.pathname).endsWith('/'+a.download)),'下載連結')
 downloads.close()
 check(hash===location.hash&&current==='026R','下載不改位置')
 history.replaceState(null,'','#p011R~1')
 render()
 check(current==='011R'&&rhyme.selectedIndex===1,'舊連結')
 history.replaceState(null,'',hash)
 render()
 check(current==='026R'&&rhyme.selectedIndex===6,'恢復新連結')
 input('１２１')
 leftSide.click()
 check(current==='121L'&&leaf.value==='121','左半葉輸入')
 rightSide.click()
 check(current==='121R','右半葉輸入')
 input('10')
 check(rightSide.disabled&&!leftSide.disabled,'單半葉')
 key(leaf,'Enter')
 check(current==='010L','只一半')
 input('70')
 check(leftSide.disabled&&rightSide.disabled,'空白')
 key(leaf,'Escape')
 check(leaf.value==='10','撤銷')
 go('121R')
 for(const select of pickers.keys()){
   if(select.disabled)continue
   const button=pickers.get(select)
   button.click()
   const rect=choices.getBoundingClientRect()
   check(rect.top>=button.getBoundingClientRect().bottom&&rect.bottom<=innerHeight&&rect.right<=innerWidth,'選單邊界')
   key(choices,'Escape')
 }
 byId('rhymeButton').click()
 key(choices,'End')
 key(choices,'Enter')
 check(current===rhymes.filter(r=>r[0]==='2').at(-1)[2],'韻目鍵盤')
 convert.click()
 check(!region.disabled&&region.value==='cn','啟用')
 byId('regionButton').click()
 choices.children[1].click()
 check(region.value==='tw','選地區')
 convert.click()
 check(region.disabled&&region.value==='tw'&&!main.querySelector('[data-alt]'),'關閉')
 for(const el of [grid,strip,rules,punct]){el.click();el.click()}
 for(const t of ['001C','004L','011R','121R','121L','223L','304R']){
   go(t)
   if(t!=='304R')main.scrollLeft-=stride*.34
   trackPage()
   const x=main.scrollLeft
   const box=()=>Array.from(['x','y','width','height'],k=>byId('p'+t).querySelector('.cover,.leaf,.facsimile').getBoundingClientRect()[k])
   const start=box()
   for(const n of [1,0]){
     modes[n].click()
     check(current===t&&scrolling&&x===main.scrollLeft,'滾動位置'+t)
     check(main.querySelectorAll('img').length===(n?mounted.size:0)&&mounted.size<=7,'載入範圍')
     check(box().every((v,k)=>Math.abs(start[k]-v)<1),'版框位置'+t)
   }
 }
 go('121L')
 const printNode=byId('p121L').querySelector('.leaf')
 modes[2].click()
 const scanNode=byId('p121L').querySelector('img')
 for(const n of [0,2,1,2,0,2]){
   modes[n].click()
   const article=byId('p121L')
   if(n!==1)check(article.querySelector('.leaf')===printNode,'複用排印')
   if(n!==0)check(article.querySelector('img')===scanNode,'複用書影')
   check(leafCache.size===mounted.size&&leafCache.size<=7,'半葉緩存上限')
 }
 modes[1].click()
 convert.click()
 modes[2].click()
 check(byId('p121L').querySelector('.leaf')!==printNode&&byId('p121L').querySelector('img')===scanNode,'更新轉換字形')
 convert.click()
 go('304R')
 check(!leafCache.has('121L')&&leafCache.size<=7,'釋放舊半葉')
 modes[0].click()
 go('121R')
 modes[1].click()
 next.click()
 check(current==='121L'&&prev.textContent==='上一葉','半葉前進')
 const normalHeight=byId('p121L').querySelector('.facsimile').getBoundingClientRect().height
 modes[2].click()
 const upper=byId('p121L').querySelector('.leaf').getBoundingClientRect()
 const lower=byId('p121L').querySelector('.facsimile').getBoundingClientRect()
 check(Math.abs(upper.left-lower.left)<1&&Math.abs(upper.right-lower.right)<1&&upper.bottom<lower.top,'上下對齊')
 check(Math.abs(upper.height-lower.height)<1&&Math.abs(upper.height-normalHeight/2)<2,'對照半高')
 check(Math.abs(upper.top-document.querySelector('header').offsetHeight-(innerHeight-lower.bottom))<2,'對照居中')
 check(current==='121L'&&main.querySelector('.leaf')&&main.querySelector('img'),'對照')
 check(scrolling&&mounted.size<=7,'對照長卷')
 main.dispatchEvent(new WheelEvent('wheel',{deltaY:stride*1.25,cancelable:true}))
 trackPage()
 check(current==='122R'&&mounted.size<=7,'對照滾輪')
 const pair=byId('p122R').querySelectorAll('.leaf,.facsimile')
 check(pair.length===2&&pair[0].getBoundingClientRect().left===pair[1].getBoundingClientRect().left,'對照同步')
 const offset=-main.scrollLeft/stride
 modes[0].click()
 check(Math.abs(offset+main.scrollLeft/stride)<.01,'保留半葉偏移')
 modes[2].click()
 strip.click()
 check(!scrolling&&mode===2&&current==='122R','對照分頁')
 strip.click()
 check(scrolling&&mode===2&&current==='122R','恢復對照長卷')
 go('121L')
 modes[1].click()
 strip.click()
 check(!scrolling&&mode===1&&main.querySelector('.facsimile'),'分頁書影')
 modes[0].click()
 check(current==='121L'&&main.querySelector('.leaf'),'分頁排印')
 check(document.documentElement.scrollWidth<=innerWidth,'橫向溢出')
 for(const layout of [false,true]){
   if(strip.checked!==layout)strip.click()
   for(const n of [0,1,2]){
     modes[n].click()
     go('121L')
     byId('bookHome').click()
     check(current==='001C'&&location.hash===anchorFor('001C')&&mode===n&&byId('p001C'),'標題回到封面')
     check(!scrolling||Math.abs(main.scrollLeft)<=1,'長卷回到卷首')
   }
 }
 check(document.title==='廣韻靜嘉堂藏本.html'&&document.querySelector('h1').textContent===document.title,'固定標題')
 check(JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent).mainEntity.name==='大宋重修廣韻','書目')
 document.querySelector('.skip').click()
 check(document.activeElement===main&&location.hash===anchorFor('001C'),'跳至正文')
 return JSON.stringify([innerWidth,current,'OK'])
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 print(r!);exit(0)
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
