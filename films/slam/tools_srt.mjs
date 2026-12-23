import fs from 'fs';const u=new URL('./src/timeline.js',import.meta.url);const m=await import('data:text/javascript,'+encodeURIComponent(fs.readFileSync(u,'utf8')));
fs.writeFileSync(new URL('./out/cues.json',import.meta.url),JSON.stringify(m.CAPS.map(([t0,t1,...L])=>({t0,t1:Math.min(t1,m.DUR),text:L.map(l=>l.map(w=>w[0]).join(' ')).join('\n')}))));
