import WebKit
let app=NSApplication.shared
let web=WKWebView(frame:NSRect(x:0,y:0,width:1280,height:980))
let url=URL(fileURLWithPath:FileManager.default.currentDirectoryPath+"/廣韻靜嘉堂藏本.html")
web.loadFileURL(url,allowingReadAccessTo:url.deletingLastPathComponent())
func run(){
 if web.isLoading { DispatchQueue.main.asyncAfter(deadline:.now()+0.2){run()};return }
 web.callAsyncJavaScript("""
 const check=(ok,msg)=>{if(!ok)throw Error(msg)}
 const log=[]
 check(tags.length===548&&Object.keys(scanFrames).length===543,'頁數')
 check([...leafCache.values()].every(x=>!x.img.hasAttribute('src')),'排印不下載書影')
 for(const t of tags){
   if(t.endsWith('C'))continue
   const [w,h,x,y]=scanFrames[t]
   check(x<=0&&y<=0&&x+w>=99.999&&y+h>=99.999,'裁切 '+t)
 }
 if(strip.checked)strip.click()
 modes[1].click()
 for(const tag of ['001C','011R','132R','304R']){
   go(tag)
   const a=byId('p'+tag)
   const img=a.querySelector('img')
   for(let n=0;n<200&&!img.naturalWidth&&!img.hidden;n++)await new Promise(r=>setTimeout(r,100))
   check(img.naturalWidth>0&&img.src.startsWith('https://upload.wikimedia.org/')&&img.src.includes('page'+number(tag)+'-'),'下載 '+tag+' '+img.src)
   log.push([tag,img.naturalWidth,img.naturalHeight])
   if(tag==='011R')check(byId('p011L').querySelector('img').src===img.src,'左右共用')
   modes[2].click()
   const rect=q=>a.querySelector(q).getBoundingClientRect()
   const print=rect('.leaf,.cover'),scan=rect('.facsimile')
   check(Math.abs(print.width-scan.width)<1&&Math.abs(print.height-scan.height)<1,'對照 '+tag)
   check(img===a.querySelector('img'),'切換重用')
   modes[1].click()
 }
 const img=byId('p304R').querySelector('img')
 img.onerror()
 check(img.src.includes('-1280px-'),'降級')
 img.onerror()
 check(img.hidden&&img.nextElementSibling.matches('.scanRetry'),'失敗提示')
 img.nextElementSibling.click()
 check(!img.hidden&&img.src.includes('-1920px-'),'重試')
 return JSON.stringify(log)
 """,arguments:[:],in:nil,in:.page){res in
 switch res{case .success(let msg):print(msg);exit(0)
 case .failure(let err):print((err as NSError).userInfo);exit(1)}
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+1){run()}
DispatchQueue.main.asyncAfter(deadline:.now()+110){exit(2)}
app.run()
