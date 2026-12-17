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
 for(const font of ['song','kai']){
   typeface.value=font
   applyTypeface()
   for(const t of ['006R','011R','011L','026R','132R','065R','073R','131L','244R','301R']){
     go(t)
     for(const mode of [0,2]){
       modes[mode].click()
       const article=byId('p'+t)
       const leafBox=article.querySelector('.leaf')
       const w=parseFloat(getComputedStyle(article.querySelector('.frame')).width)/100
       const cells=[...leafBox.querySelectorAll('b')].filter(b=>b.textContent.trim())
       const sizes=cells.map(b=>{
         const rows=Number(getComputedStyle(b.closest('.col')).getPropertyValue('--rows'))
         const big=Number(b.closest('.col').style.getPropertyValue('--big'))
         const size=big?Math.min(font==='kai'?7.6:6.65,125.04/rows*big*.95):b.querySelector('.circle')?Math.min(7,192/rows):Math.min(7.9,216/rows)
         return size*w*.9
       })
       const mean=sizes.reduce((sum,n)=>sum+n,0)/sizes.length
       const actual=cells.map(b=>parseFloat(getComputedStyle(b).fontSize))
       check(actual.length&&actual.every((n,i)=>Math.abs(Math.min(mean,sizes[i])-n)<.05),[font,t,mode,mean,actual[0]].join(' '))
       if(!mode)log.push([t,font,...[Math.min(...sizes),mean,Math.max(...sizes)].map(n=>n.toFixed(1))])
     }
   }
 }
 return JSON.stringify(log)
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 print(r!);exit(0)
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
