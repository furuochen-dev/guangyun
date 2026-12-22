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
 const first=main.querySelector('b[data-head]')
 window.fontTest='pending'
 ;(async()=>{
   for(const [i,opt] of Array.from(typeface.options).entries()){
     openMenu(typeface)
     check(choices.querySelectorAll('.fontCoverage').length===6&&choices.scrollWidth<=choices.clientWidth+1,'覆蓋率標記')
     const labels=[...choices.querySelectorAll('.fontCoverage')]
     check(labels.every(el=>parseFloat(el.textContent.match(/[0-9.]+/)[0])>=99),'字頭覆蓋不足')
     check(choices.textContent.split('遍黑體').length===2&&choices.textContent.includes('思源黑體＋遍黑體'),'黑體組合')
     chooseOption(i)
     const family=getComputedStyle(first).fontFamily.split(',')[0]
     if(opt.value==='hei')check(getComputedStyle(first).fontFamily.replaceAll(' ','').startsWith('SourceHanSansSC,PlangothicP1,PlangothicP2'),'黑體次序')
     if(opt.value==='kai'){
       check(getComputedStyle(first).fontFamily.replaceAll(' ','').includes('WenJinP0,WenJinP2,WenJinP3'),'文津補字')
       check(choices.textContent.includes('原楷體＋文津'),'原楷體說明')
     }
     log.push(family)
     window.fontTest='pending '+log.join(' ')
     check(document.documentElement.scrollWidth<=innerWidth,'頂欄溢出 '+family)
     check(current==='026R','換頁')
     if(['hei','kai','song'].includes(opt.value))continue
     check(family==='gy'+opt.value+'0','字體 '+opt.text+' '+family)
     const files=[...document.fonts].filter(f=>f.family.startsWith('gy'+opt.value)&&/^[0-9]+$/.test(f.family.slice(opt.value.length+2)))
     check(files.length>0,'缺字體')
     for(const file of files)await file.load()
   }
   window.fontTest=log.join(' ')
 })().catch(e=>window.fontTest='error '+String(e)+' '+log.join(' '))
 return typeface.options.length
 })()
 """){r,e in
 if let e=e{print((e as NSError).userInfo);exit(1)}
 print(r!)
 poll(40)
 }
}
func poll(_ n:Int){
 DispatchQueue.main.asyncAfter(deadline:.now()+1){
 web.evaluateJavaScript("window.fontTest"){r,e in
 let status=r as? String ?? e.debugDescription
 if status.hasPrefix("pending") && n>0 {poll(n-1);return}
 print(status);exit(status.hasPrefix("WenJin") ? 0 : 1)
 }}
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){runTest()}
app.run()
