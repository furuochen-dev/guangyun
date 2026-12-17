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
 const over=b=>b.dispatchEvent(new PointerEvent('pointerover',{bubbles:true,pointerType:'mouse'}))
 const lit=()=>[...main.querySelectorAll('.smallLit')].map(originalHead).join('')
 go('026R')
 const cell=[...byId('p026R').querySelectorAll('b[data-head]')].find(b=>originalHead(b)==='芘')
 over(cell)
 check(!card.hidden&&lit()==='𣬈房脂切','芘 '+lit())
 go('014R')
 fill(positions.get('013L'))
 fill(positions.get('014L'))
 const gong=main.querySelector('b[data-small="2343"]')
 over(gong)
 check(lit()==='公古紅切','跨葉 '+lit())
 closeWord()
 window.cacheTest='pending'
 window.fetch=async url=>{
   const c=decodeURIComponent(url.split('/').pop())
   log.push(c)
   return c==='乙'?new Response('',{status:429,headers:{'Retry-After':'30'}}):new Response('{}')
 }
 const signal=new AbortController().signal
 ;(async()=>{
   await Promise.all([lookupModern('甲',signal),lookupModern('甲',signal)])
   await lookupModern('甲',signal)
   const start=performance.now()
   try{await lookupModern('乙',signal)}catch{}
   check(performance.now()-start>400,'節流')
   try{await lookupModern('丙',signal)}catch{}
   await lookupModern('甲',signal)
   check(log.join('')==='甲乙'&&cooldown.get(new URL(dictRoot).origin)>Date.now()+25000,'緩存 '+log)
   window.cacheTest='OK'
 })().catch(e=>window.cacheTest=String(e))
 return '小韻 OK'
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 print(r!)
 DispatchQueue.main.asyncAfter(deadline:.now()+2){
 web.evaluateJavaScript("window.cacheTest"){r,e in
 print(r ?? e.debugDescription);exit(r as? String=="OK" ? 0 : 1)
 }}
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
