const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
const code=html.split('<script>')[1].split('</script>')[0];
const elem=()=>({ children:[],events:{},play(){this.played=true;return Promise.resolve()},click(){this.onclick()},addEventListener(e,f){this.events[e]=f},setAttribute(k,v){this[k]=v},appendChild(x){this.children.push(x)}});
const v=elem();v.currentTime=0;v.playbackRate=1;v.muted=true;v.src='movie';
const nodes={film:v,nav:elem(),still:elem()};nodes.still.children=Array.from({length:7},elem);
const scope={document:{getElementById:id=>(nodes[id]||=elem()),querySelector:k=>nodes[k],createElement:elem},console};
vm.createContext(scope);
vm.runInContext(code,scope);
assert(nodes.nav.children.length===5);
for(let i=0;i<5;i++){
 nodes.nav.children[i].click();
 assert.equal(v.currentTime,[0,5,11,15,22][i]);assert(v.played);
 assert.equal(nodes.count.textContent,['F001','F121','F265','F361','F529'][i]);
}
for(let i=0;i<7;i++){
 nodes.picks.children[i].click();
 assert(nodes.still.children[i].hidden===false);
 assert.equal(nodes.still.children.filter(n=>!n.hidden).length,1);
}
nodes.slow.click();assert.equal(v.playbackRate,.5);nodes.slow.click();assert.equal(v.playbackRate,1);
nodes.audio.click();assert(!v.muted);
console.log('All five chapter seeks, speed and audio controls, seven still toggles verified in DOM simulation');
