import WebKit
let app=NSApplication.shared
let web=WKWebView(frame:NSRect(x:0,y:0,width:1280,height:1060))
let url=URL(fileURLWithPath:FileManager.default.currentDirectoryPath+"/廣韻靜嘉堂藏本.html")
web.loadFileURL(url,allowingReadAccessTo:url.deletingLastPathComponent())
func runTest(){
 if web.isLoading { DispatchQueue.main.asyncAfter(deadline:.now()+0.2){runTest()};return }
 web.evaluateJavaScript("""
 (()=>{
 const log=[]
 function check(test,label){if(!test)throw Error(label)}
 const choose=k=>{convert.checked=!!k;if(k)region.value=k;region.onchange()}
 byId('showContents').click()
 const links=Array.from(toc.querySelectorAll('a')).filter(a=>parseAnchor(a.hash)[1])
 check(links.length===206,'目錄數')
 const original=tags.flatMap(t=>Array.from(reading(t).matchAll(/data-jump="([^"]+)" role="link"/g),m=>m[1]))
 check(original.join()==links.map(a=>parseAnchor(a.hash).join('~')).join(),'目錄與原書不同')
 const box=document.createElement('div')
 const orderByVolume={}
 for(const [v,title,t,k,source] of rhymes){
   const n=orderByVolume[v]=(orderByVolume[v]||0)+1
   box.innerHTML=reading(source,true)
   const entry=box.querySelector('[data-jump="'+t+'~'+n+'"]')
   check(entry&&entry.querySelectorAll('i').length>=2&&entry.textContent.includes('第'+title.slice(0,-1)),title+' 目錄未成組')
 }
 for(const [i,[v,title,t,k]] of rhymes.entries()){
   box.innerHTML=reading(t,true)
   bindHeadings(box.firstElementChild)
   const column=box.querySelectorAll('.col')[k-1]
   const start=column.textContent.replaceAll('○','')
   const back=Array.from(column.querySelectorAll('[data-back]'))
   check(back.map(b=>b.textContent).join('').replaceAll('○','')===(title==='一東'?'東':title.replace('魂','䰟')),title+' 返回範圍')
   check(back.every(b=>b.dataset.back===rhymes[i][4]+'~m'+original[i].split('~')[1]),title+' 返回頁面')
   check(start.startsWith(title==='一東'?'東':title.replace('魂','䰟')),title)
 }
 links.at(-1).click()
 check(current==='301R'&&rhyme.selectedIndex===34&&!contents.open,'目錄末韻')
 byId('p301R').querySelector('[data-back]').click()
 check(contents.open&&toc.querySelector('[aria-current]')===links.at(-1),'返回全書目錄')
 contents.close()
 go('010L')
 const first=byId('p010L').querySelector('[data-jump]')
 check(first.textContent.replaceAll('　','')==='德紅東第一獨用','首項範圍')
 first.querySelector('i').click()
 check(current==='011R'&&rhyme.selectedIndex===1,'原書目錄')
 byId('p011R').querySelector('[data-back]').click()
 check(current==='010L'&&location.hash===anchorFor('010L','m1'),'返回東第一')
 const returned=byId('p010L').querySelector('[data-jump]')
 check([...returned.children].every(c=>c.getAnimations().length),'整項高亮')
 returned.querySelectorAll('b')[1].click()
 check(current==='011R','序號點擊')
 choose('cn')
 byId('p011R').querySelector('[data-back]').click()
 check(current==='010L','簡體回跳')
 choose('')
 for(const ch of '二十五○添'){
   go('121R',25)
   const cells=[...byId('p121R').querySelectorAll('[data-back$="~m25"]')]
   check(cells.map(c=>c.textContent).join('')==='二十五○添'&&cells.every(c=>c.getAnimations().length),'添韻高亮')
   cells.find(c=>c.textContent===ch).click()
   check(current==='073R'&&location.hash===anchorFor('073R','m25'),'添韻回跳'+ch)
 }
 go('012R')
 const baseline=byId('p012R').innerHTML
 const left=main.scrollLeft
 const count=main.querySelectorAll('#p012R .col :is(b,i)').length
 for(const k of ['cn','tw','hk','jp','']){
   choose(k)
   check(!main.hasAttribute('lang')&&main.classList.contains('song'),'字體及語言固定')
   for(const [src,dst] of Object.entries(regions.maps[k]||{}))check(src.normalize()!==dst.normalize(),'等價字誤轉')
   check(main.scrollLeft===left&&current==='012R','跳頁')
   check(main.querySelectorAll('#p012R .col :is(b,i)').length===count,'格數')
   check(!main.querySelector('[data-merged]:not(b[data-head])'),'誤標非字頭')
   log.push([k,main.querySelectorAll('[data-merged]').length])
 }
 check(byId('p012R').innerHTML===baseline,'底本還原')
 choose('cn')
 check(regions.maps.cn['發']==='发'&&regions.maps.cn['髮']==='发','發髮')
 const point=(el,type,related=null)=>el.dispatchEvent(new PointerEvent(type,{bubbles:true,pointerType:'mouse',relatedTarget:related}))
 for(const timing of ['away','over','away']){
   when.value=timing;when.onchange()
   const page=byId('p012R')
   for(const selector of ['b[data-alt]','i[data-alt]','b[data-merged][data-alt]']){
     const cell=page.querySelector(selector)
     check(cell,selector)
     const before=cell.textContent,alt=cell.dataset.alt
     const source=timing==='over'?before:alt
     check(regions.maps.cn[source]===(timing==='over'?alt:before),'轉換方向')
     const other=page.querySelector('i[data-alt]:last-of-type')||page.querySelector('i[data-alt]')
     const neighbor=other.textContent
     point(cell,'pointerover')
     check(cell.textContent===alt&&(cell===other||other.textContent===neighbor),'單字懸停')
     point(cell,'pointerout')
     check(cell.textContent===before&&main.scrollLeft===left,'移開還原')
   }
 }
 const hit=main.querySelector('b[data-merged]')
 hit.querySelector('.inspect').click()
 check(byId('mergeInfo').open&&byId('mergedText').textContent.includes(hit.dataset.merged),'合併字')
 log.push(byId('groupText').textContent)
 byId('mergeInfo').close()
 main.scrollLeft=-stride*stripStarts[positions.get('016R')];trackPage()
 check(current==='016R'&&byId('p016R').querySelector('b[data-merged]'),'動態載入')
 go('223L')
 check(byId('p223L').querySelectorAll('.supplied').length===49,'補字')
 modes[2].click()
 check(byId('p223L').querySelectorAll('.supplied').length===49,'對照')
 modes[0].click()
 go('001C')
 check(main.querySelector('#p004L .col').textContent.includes('广韵'),'卷前')
 log.push([tags.length,links.length,main.clientWidth,document.documentElement.scrollWidth])
 return JSON.stringify(log)
 })()
 """){r,e in
 if let e=e{print(e as NSError);print((e as NSError).userInfo);exit(1)}
 print(r!)
 exit(0)
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
