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
 go('026R')
 const cell=[...byId('p026R').querySelectorAll('b[data-head]')].find(b=>originalHead(b)==='芘')
 cell.click()
 const panel=card.querySelector('.modern')
 check(!card.querySelector('select,input'),'只保留萌典')
 check([...card.querySelectorAll('a')].every(a=>a.href.startsWith(dictRoot)),'僅保留萌典連結')
 const link=card.querySelector('.wordTitle a')
 check(link.href.startsWith(dictRoot),'釋義來源')
 window.dictTest='pending'
 ;(async()=>{
   const signal=activeQuery.signal
   await showModern('芘',signal,panel,link)
   check(panel.querySelector('.wordRow')&&panel.innerText.trim(),'萌典 '+panel.innerText.slice(0,40))
   const original=window.fetch
   window.fetch=async url=>{
     log.push(new URL(url).hostname)
     return new Response('{}')
   }
   await showModern('甲',signal,panel,link)
   check(log.length===1&&log[0]==='www.moedict.tw'&&panel.innerText.includes('未找到'),'未收字 '+log)
   window.fetch=original
   window.dictTest='OK'
 })().catch(e=>window.dictTest=String(e))
 return link.textContent
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 print(r!)
 DispatchQueue.main.asyncAfter(deadline:.now()+10){
 web.evaluateJavaScript("window.dictTest"){r,e in
 print(r ?? e.debugDescription);exit(r as? String=="OK" ? 0 : 1)
 }}
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
