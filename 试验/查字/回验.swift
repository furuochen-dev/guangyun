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
 for(const [t,cp] of [['133R','219BC'],['173R','208AB'],['267L','20B38']]){
   go(t)
   const cell=byId('p'+t).querySelector('.variant-trace').closest('b')
   openWord(cell)
   check(card.querySelector('.traceInfo')?.textContent.includes('U+'+cp),'索引候選 '+t)
   closeWord()
 }
 go('121L')
 modes[2].click()
 const a=main.querySelector('.leaf').getBoundingClientRect(),b=main.querySelector('.facsimile').getBoundingClientRect()
 log.push([innerWidth,a.width,a.height,b.width,b.height,a.top,b.top,innerHeight-a.bottom,document.querySelector('header').offsetHeight])
 check(Math.abs(a.height-b.height)<1&&Math.abs(a.width-b.width)<1,'版框')
 check(document.documentElement.scrollWidth<=innerWidth,'溢出')
 modes[0].click()
 openSearch()
 prepareIndex()
 for(const [t,cols] of Object.entries(headColumns)){
   const heads=Array.from(book.get(t).textContent.matchAll(/<b data-head [^>]*>(.*?)<[/]b>/gu),m=>m[1].replace(/<[^>]*>/gu,''))
   check(heads.join('')===cols.join(''),t)
 }
 query.value='整'
 searchHeads()
 check(matches.textContent.includes('摹字 ⿱⿰来攵正'),'整的俗體')
 exactOnly.checked=true
 searchHeads()
 check(!matches.textContent.includes('摹字')&&matches.querySelector('a'),'摹字不作原字')
 exactOnly.checked=false
 for(const [q,expected] of [['发','發髮'],['钟','鐘鍾'],['U+6771','東'],['芘','芘']]){
   query.value=q
   searchHeads()
   const found=matches.querySelectorAll('strong')
   if(q==='发'){
     const rows=new Map([...found].map(h=>[h.textContent,h.closest('.result')]))
     check([...rows.keys()].join('')==='發髮友𩑛𩠖㕛犮','保留關聯字')
     for(const [x,mid] of [['犮','友'],['𩑛','髮']]){
       const steps=[...rows.get(x).querySelectorAll('.matchPath span')].map(n=>n.textContent)
       check(steps.join(' ')==='发 → '+mid+' '+mid+' → '+x,'字形路徑 '+steps)
       check(rows.get(x).innerText.includes('CJKVI'),'異體字來源')
     }
     check(matches.scrollWidth<=matches.clientWidth,'字形路徑溢出')
   }
   log.push([q,matches.innerText.slice(0,105)])
   for(const c of expected)check([...found].some(h=>h.textContent===c),q)
 }
 exactOnly.click()
 check(matches.querySelectorAll('a').length===2,'芘')
 matches.querySelector('a').click()
 check(current==='026R','跳轉')
 const cell=Array.from(byId('p026R').querySelectorAll('[data-head]')).find(b=>originalHead(b)==='芘')
 window.over=b=>b.dispatchEvent(new PointerEvent('pointerover',{bubbles:true,pointerType:'mouse'}))
 const other=cell.closest('.col').querySelector('b[data-head]:not([data-back])')
 other.click()
 over(cell)
 check(pinned&&hoveredHead===other,'固定')
 cell.click()
 check(pinned&&hoveredHead===cell,'切換')
 const x=main.scrollLeft
 card.querySelector('.leaderLink').click()
 check(pinned&&card.querySelector('strong').textContent==='𣬈'&&current==='026R'&&main.scrollLeft===x,'小韻首字')
 check(card.querySelector('.wordTitle a').href.endsWith(encodeURIComponent('𣬈')),'首字辭典')
 card.querySelector('.leaderLink').click()
 check(card.querySelector('strong').textContent==='芘'&&pinned,'返回原字')
 cell.click()
 check(!pinned&&card.hidden,'關閉')
 window.testCell=cell
 setTimeout(()=>over(cell),1000)
 return JSON.stringify(log)
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 print(r!)
 DispatchQueue.main.asyncAfter(deadline:.now()+6){
 web.evaluateJavaScript("""
 (()=>{
 if(card.hidden)throw Error('懸停')
 testCell.click()
 const chars=card.querySelectorAll('[data-fan]')
 if(chars.length<2)throw Error(card.innerText)
 over(chars[0])
 return [pinned,card.innerText.includes('王力擬音'),card.innerText.includes('正在查詢'),chars[0].textContent,chars[1].textContent]
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 print(r!)
 DispatchQueue.main.asyncAfter(deadline:.now()+1){
 web.evaluateJavaScript("!fanTip.hidden&&fanTip.innerText.includes('王力')&&pinned"){r,e in
 if r as? Bool != true{print("反切查音失敗");exit(1)}
 print("OK");exit(0)
 }}}
 }}
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
