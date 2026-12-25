// Films graphics.html (canvas) frame by frame. See README.md for the commands.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),{spawn}=require('child_process');
const P=+process.env.P||8123;
(async()=>{const root=process.cwd();const sv=http.createServer((q,r)=>{const p=root+(q.url=='/'?'/graphics.html':q.url);fs.readFile(p,(e,d)=>{r.writeHead(e?404:200,{'content-type':p.endsWith('html')?'text/html':p.endsWith('js')?'text/javascript':'application/octet-stream'});r.end(d)})}).listen(P);
const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('http://localhost:'+P+'/');await p.evaluate('init()');
const [,,mode,n,...a]=process.argv;const get=async t=>Buffer.from((await p.evaluate(([n,t])=>{draw(n,t);return cv.toDataURL('image/jpeg',.95)},[n,t])).split(',')[1],'base64');
if(mode=='PNG'){fs.mkdirSync(a[1],{recursive:true});for(let i=0;i<Math.round(a[0]*30);i++)fs.writeFileSync(`${a[1]}/${String(i).padStart(3,'0')}.png`,Buffer.from((await p.evaluate(([n,t])=>{draw(n,t);return cv.toDataURL('image/png')},[n,i/30])).split(',')[1],'base64'))}else if(mode=='s')for(const t of a)fs.writeFileSync(`${n}_${t}.jpg`,await get(+t));
else{const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',a[1]],{stdio:['pipe','inherit','inherit']});for(let i=0;i<Math.round(a[0]*30);i++)if(!f.stdin.write(await get(i/30)))await new Promise(r=>f.stdin.once('drain',r));f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close();sv.close()})()
