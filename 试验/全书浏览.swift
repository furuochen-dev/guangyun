import WebKit
let app = NSApplication.shared
let web = WKWebView(frame:NSRect(x:0,y:0,width:1360,height:965))
let url = URL(fileURLWithPath:FileManager.default.currentDirectoryPath+"/廣韻靜嘉堂藏本.html")
web.loadFileURL(url,allowingReadAccessTo:url.deletingLastPathComponent())
let js = """
(()=>{
 const errors=[]
 const check=(ok,msg)=>{if(!ok)errors.push(msg)}
 window.removeEventListener('hashchange',render)
 const show=t=>{go(t);render()}
 check(tags.length===543 && rhymes.length===206,'總數')
 let traced=0,tails=0
 for(const t of tags){
   show(t)
   const a=main.querySelector('#p'+t)
   check(a&&a.querySelectorAll('.col').length===10&&leaf.value===t,t)
   check(a?.querySelector('img')?.getAttribute('src')==='书影/'+t+'.jpg','圖'+t)
   check(a?.getAttribute('aria-current')==='page'&&volume.value===part(t),'卷'+t)
   for(const dot of a.querySelectorAll('.tail-circle')){
      tails++
      const r=dot.getBoundingClientRect(),col=dot.parentElement,box=col.getBoundingClientRect()
      check(box.bottom-r.bottom>=-1&&box.bottom-r.top<=box.height/27+1&&Math.abs(r.left+r.right-box.left-box.right)<2,'欄底圈'+t)
      check([...col.children].every(c=>c===dot||c.getBoundingClientRect().bottom<=r.top+1),'圈疊字'+t)
   }
   if(t==='132R'){
      const cols=a.querySelectorAll('.col')
      check(cols[0].textContent.endsWith('鼓鳴也○')&&cols[0].lastElementChild.matches('.tail-circle')&&cols[1].textContent.startsWith('蠓列子'),'蠓圈')
   }
   for(const svg of a.querySelectorAll('.trace')){
      traced++
      const r=svg.getBoundingClientRect(),box=svg.parentElement.getBoundingClientRect()
      check(svg.querySelector('path')&&r.width>0&&r.height>0&&r.width<=box.width+1&&r.height<=box.height+1,'摹字'+t)
   }
   if(a)for(const c of a.querySelectorAll('.col'))check(c.scrollWidth<=c.clientWidth+1&&c.scrollHeight<=c.clientHeight+1,'溢出'+t)
 }
 check(tails===45,'欄底圈總數')
 check(traced===7,'摹字數量')
 for(const [v,name,t] of rhymes){
   if(volume.value!==v)show(tags.find(tag=>part(tag)===v))
   const option=[...rhyme.options].find(o=>o.text===name)
   if(!option){errors.push('無選項'+name);continue}
   rhyme.selectedIndex=option.index
   rhyme.onchange();render()
   const title=name==='一東'?'東':name.replace('魂','䰟')
   check(current===t&&rhyme.selectedOptions[0]?.text===name&&[...main.querySelectorAll('#p'+t+' .col')].some(c=>c.textContent.replaceAll('○','').startsWith(title)),'韻'+name)
 }
 show('017R')
 for(let i=0;i<3;i++){
   modes[i].click()
   check(main.children.length===[2,2,1][i]&&main.querySelectorAll('section:not([hidden])').length===[2,0,1][i]&&main.querySelectorAll('img:not([hidden])').length===[0,2,1][i],'視圖'+i)
 }
 grid.click();check(document.body.classList.contains('guides'),'字格')
 return JSON.stringify([tags.length,rhymes.length,errors])
})()
"""
func test() {
 if web.isLoading { DispatchQueue.main.asyncAfter(deadline:.now()+0.1){test()};return }
 web.evaluateJavaScript(js){ result,error in
   print(result ?? error.debugDescription)
   exit((result as? String) == "[543,206,[]]" ? 0 : 1)
 }
}
DispatchQueue.main.asyncAfter(deadline:.now()+0.5){test()}
app.run()
