const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const script=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
const nodes={};let surfaceDraws=0,changes=0,sample=0;
const gl=new Proxy({createShader:()=>({}),createBuffer:()=>({}),createFramebuffer:()=>({}),createProgram:()=>({}),createTexture:()=>({}),
  createVertexArray:()=>({}),TEXTURE0:1,ARRAY_BUFFER:3,TRIANGLES:4,FRAMEBUFFER_COMPLETE:1,checkFramebufferStatus:()=>1,
  getProgramParameter:()=>true,getShaderParameter:()=>true,drawElements:(kind,n)=>{assert.ok(n>0&&n%3===0);changes++},
  drawArrays:(kind,start,n)=>{if(kind===4&&n>1000)surfaceDraws++},
  bufferData:(k,v)=>{if(v instanceof Float32Array)sample++}}, {get:(o,k)=>k in o?o[k]:()=>{}});
const elem=()=>({pause(){},play(){return Promise.resolve()},addEventListener(){},width:1152,height:648,hidden:false,value:1,setAttribute(){},getContext:()=>gl,children:[],append(b){this.children.push(b)}});
let run;
const scope={Blob,Response,DecompressionStream,window:{DecompressionStream},requestAnimationFrame:f=>{run=f},document:{createElement:elem,getElementById:id=>(nodes[id]||=elem())},console,atob,assert};
vm.createContext(scope);
const check=script.slice(0,script.lastIndexOf('startup().catch'))+`
(async function(){
 await startup();
 assert(ready);assert.equal($('shots').children.length,5);assert.equal(stamp,0);
 loop(10);loop(70);assert(time>2);
 $('play').onclick();assert(!playing);
 for(let j=0;j<5;j++){
   $('shots').children[j].onclick();assert.equal(stamp,j);assert(playing);
 }
 for(let f=1;f<=720;f++){
   $('seek').oninput({target:{value:String(f)}});assert.equal(time,f);assert(!playing);
 }
 assert.equal(stamp,4);
 for(let i=0;i<data.actors.length;i++){
  let a=data.actors[i];assert(a.frames.length>0);
  if(a.name.includes('拾级')||a.name.includes('风幡')||a.name.includes('掠壁')||a.name.includes('归云')){
   const offsets=new Set(a.frames.map(f=>JSON.stringify(f.slice(16))));
   assert(offsets.size>12)
  }
 }
 console.log('720 frame indices, five shot buttons, play/pause and dynamic tracks verified')
})()`;
vm.runInContext(check,scope).then(()=>console.log('mesh submissions (simulated)',surfaceDraws,changes)).catch(e=>{console.error(e);process.exitCode=1});
