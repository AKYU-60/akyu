// node exprun.js pN [images...] : exporte le film (ou un simple apercu three.js des images donnees)
const {chromium}=require('playwright'),fs=require('fs'),zlib=require('zlib');(async()=>{const n=process.argv[2],D='../film/'+n,N=Math.round(JSON.parse(fs.readFileSync(D+'/timeline.json')).dur*24);
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();p.on('pageerror',e=>{console.log(e.stack);process.exit(1)});p.on('console',m=>m.type()==='error'&&console.log(m.text()));
await p.setContent('<body></body>');await p.addScriptTag({path:n+'.bundle.js'});await p.waitForFunction('window.ready',{timeout:60000});
const F=[];for(let f=0;f<N;f++)F.push(await p.evaluate(f=>ex(f),f));const d=await p.evaluate(()=>fin());
fs.writeFileSync(D+'/data.json.gz',zlib.gzipSync('{"base":'+d+',"frames":['+F.join(',')+']}',{level:9}));fs.writeFileSync(D+'/meta.json',await p.evaluate(()=>meta()));
fs.rmSync(D+'/ov',{recursive:true,force:true});fs.mkdirSync(D+'/ov');const crypto=require('crypto'),seen={},idx=[];
for(let f=0;f<N;f++){const u=await p.evaluate(f=>ov(f),f),h=crypto.createHash('md5').update(u).digest('hex').slice(0,8);if(!seen[h]){seen[h]=1;fs.writeFileSync(D+'/ov/'+h+'.png',Buffer.from(u.split(',')[1],'base64'))}idx.push(h)}
fs.writeFileSync(D+'/ov.json',JSON.stringify(idx));console.log(n,N,'images',Object.keys(seen).length,'titres');await b.close()})()
