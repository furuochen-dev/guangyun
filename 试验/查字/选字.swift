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
 window.selectionTest='pending'
 const delay=ms=>new Promise(r=>{window.stage=ms;setTimeout(r,ms)})
 const select=b=>{
   const range=document.createRange()
   range.selectNodeContents(b)
   const sel=getSelection()
   sel.removeAllRanges()
   sel.addRange(range)
 }
 window.fetch=async url=>{
   const ch=decodeURIComponent(url.split('/').pop())
   log.push(ch)
   return new Response(JSON.stringify({title:ch,heteronyms:[{definitions:[{def:'ok'}]}]}))
 }
 ;(async()=>{
   for(const [t,kind] of [['006R','b'],['011R','i']]){
     go(t)
     await delay(300)
     const cells=[...byId('p'+t).querySelectorAll('.col '+kind)].filter(b=>b.textContent.trim()&&!b.closest('[data-jump]'))
     const cell=cells[0]
     select(cell)
     check(selectedGlyph()===cell,'選字 '+t)
     document.dispatchEvent(new Event('selectionchange'))
     check(!card.hidden,'立即顯示')
     await delay(650)
     check(!card.hidden&&card.innerText.includes('ok')&&!card.querySelector('.sounds'),'單字釋義 '+t)
     getSelection().removeAllRanges()
     await delay(120)
     check(card.hidden,'取消選區')
     cells[1].dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))
     select(cells[1])
     await delay(100)
     check(card.hidden,'拖選中')
     getSelection().removeAllRanges()
     document.dispatchEvent(new PointerEvent('pointerup'))
   }
   await delay(250)
   check(card.hidden&&log.length===2,'取消拖選 '+log)
   window.selectionTest='OK'
 })().catch(e=>window.selectionTest=String(e))
 return true
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 poll(42)
 }
}
func poll(_ n:Int){
 DispatchQueue.main.asyncAfter(deadline:.now()+0.5){
 web.evaluateJavaScript("[window.selectionTest,window.stage,current,card.hidden]"){r,e in
 let status=r as? [Any] ?? []
 if status.first as? String=="pending" && n>0 {if n%6==0 {print(status)};poll(n-1);return}
 print(status);exit(status.first as? String=="OK" ? 0 : 1)
 }}
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
