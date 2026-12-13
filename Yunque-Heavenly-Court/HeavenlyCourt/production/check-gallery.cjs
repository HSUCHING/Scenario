const {chromium}=require('playwright');
const path=require('node:path'), fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const complete=fs.existsSync('review/Refined/F0432.png') && fs.existsSync('review/Refined/F0621.png');
(async()=>{
  const b=await chromium.launch({channel:'chrome',headless:true});
  try {
    for(const w of [1180,390]){
      const p=await b.newPage({viewport:{width:w,height:900}});
      await p.goto(pathToFileURL(path.resolve('天宫对照.html')).href);
      const refs=await p.locator('a[href]').evaluateAll(arr=>arr.map(a=>a.getAttribute('href')));
      const miss=refs.filter(a=>!a.startsWith('#')&&!fs.existsSync(a));
      console.log(w,'links',refs.length,'missing',miss);
      assert.equal(await p.locator('figure:visible').count(),3);
      if(complete) {
        assert.equal(miss.length,0);
        assert.equal(await p.evaluate(()=>Array.from(document.images).filter(im=>im.naturalWidth>0).length),10);
        await p.screenshot({path:'review/gallery-'+w+'.jpg',quality:86});
      }
      await p.locator('summary').click();
      assert.equal(await p.evaluate(()=>document.body.scrollWidth<=innerWidth),true);
      await p.locator('.plan').screenshot({path:'review/plan-'+w+'.png'});
      for(const opt of await p.locator('label').all()){
         await opt.click();
         assert.equal(await p.locator('figure:visible').count(),3);
         const id=await opt.getAttribute('for');
         assert.equal(await p.locator('#'+id).isChecked(),true);
         const matches=await opt.evaluate(o=>o.closest('section').querySelector('figure.'+o.htmlFor.slice(-1)).offsetHeight>0);
         assert.equal(matches,true);
      }
      console.log(w,'checked',await p.locator('label').count(),'selection states');
      await p.close();
    }
  } finally {await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1;});
