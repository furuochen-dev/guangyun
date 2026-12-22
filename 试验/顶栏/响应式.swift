import WebKit
let app=NSApplication.shared
let widths=CommandLine.arguments.dropFirst().compactMap{Int($0)}
let web=WKWebView(frame:NSRect(x:0,y:0,width:widths.first!,height:800))
let url=URL(fileURLWithPath:FileManager.default.currentDirectoryPath+"/廣韻靜嘉堂藏本.html")
web.loadFileURL(url,allowingReadAccessTo:url.deletingLastPathComponent())
func test(_ i:Int){
 if web.isLoading {DispatchQueue.main.asyncAfter(deadline:.now()+0.25){test(i)};return}
 if i==widths.count {exit(0)}
 let w=widths[i]
 web.frame=NSRect(x:0,y:0,width:w,height:w>=650&&w<=960 ? 390:800)
 web.evaluateJavaScript("document.body.offsetWidth")
 DispatchQueue.main.asyncAfter(deadline:.now()+1.1){
 web.evaluateJavaScript("""
 (()=>{
 const check=(ok,msg)=>{if(!ok)throw Error(innerWidth+' '+msg)}
 const rect=n=>n.getBoundingClientRect()
 if(!window.started){go('131L');window.started=true}
 check(current==='131L','position '+current)
 byId('showContents').click()
 check(contents.open,'contents')
 contents.close()
 byId('openSearch').click()
 check(byId('search').open,'search')
 byId('search').close()
 const orig=current
 const rows=[...readerBar.querySelectorAll('.locate,nav')].map(n=>[rect(n).top,n.clientWidth,n.scrollWidth])
 check(document.documentElement.scrollWidth<=innerWidth,'width '+JSON.stringify(rows))
 if(compactBar.matches){
   check(new Set(rows.map(a=>a[0])).size===2,'rows '+JSON.stringify(rows))
   check(rows.every(a=>a[2]<=a[1]+1),'overflow '+JSON.stringify(rows))
   check(settings.hidden&&!gear.hidden,'settings')
   check((pageNav.offsetWidth>0)===(innerWidth>=620),'volume location')
   gear.click()
   check(pageNav.offsetWidth>0&&grid.parentNode.offsetWidth>0,'options')
   const label=byId('rhymeButton')
   label.textContent='四十九敢'
   check(label.scrollWidth<=label.clientWidth,'long rhyme')
   syncMenus()
   check(settings.clientWidth>=settings.scrollWidth-1&&!settings.hidden,'panel overflow')
   byId('typefaceButton').click()
   check(rect(choices).right<=innerWidth&&rect(choices).bottom<=innerHeight&&rect(choices).height>30,'choices')
   closeMenu()
   byId('hideBar').click()
   check(readerBar.offsetHeight===0&&!restoreBar.hidden,'hide')
   restoreBar.click()
   check(readerBar.offsetHeight>0&&restoreBar.hidden,'restore')
   const tap=(target,move=0)=>{
    target.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,isPrimary:true,clientX:30,clientY:140}))
    target.dispatchEvent(new MouseEvent('click',{bubbles:true,clientX:30+move,clientY:140}))
   }
   const frame=main.querySelector('.leaf')
   const head=byId('p131L').querySelector('[data-head]:not([data-back])')
   tap(head)
   check(!readerBar.hidden&&!byId('wordCard').hidden,'lookup')
   tap(head)
   tap(frame,32)
   check(!readerBar.hidden,'drag')
   tap(frame)
   check(!readerBar.hidden,'blank')
   for(const modeIndex of [1,2]){
     modes[modeIndex].click()
     const img=byId('p131L').querySelector('.facsimile img')
     const height=rect(img.parentElement).height
     tap(img)
     check(height>0&&rect(img.parentElement).height===height&&!readerBar.hidden&&current===orig&&mode===modeIndex,'scan tap')
   }
   modes[0].click()
 }else check(!gear.offsetWidth&&byId('typefaceButton').offsetWidth>0&&byId('downloadButton').closest('nav'),'desktop')
 return [innerWidth,readerBar.offsetHeight,JSON.stringify(rows)]
 })()
 """){result,error in
 if let e=error{print((e as NSError).userInfo);exit(1)}
 print(result!)
 if let dir=ProcessInfo.processInfo.environment["BAR_SNAP"]{
 let config=WKSnapshotConfiguration()
 config.rect=NSRect(x:0,y:0,width:w,height:150)
 web.takeSnapshot(with:config){img,_ in
 if let data=img?.tiffRepresentation,let png=NSBitmapImageRep(data:data)?.representation(using:.png,properties:[:]){try? png.write(to:URL(fileURLWithPath:dir+"/bar-\(w).png"))}
 test(i+1)
 }
 } else {test(i+1)}
 }
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+0.6){test(0)}
app.run()
