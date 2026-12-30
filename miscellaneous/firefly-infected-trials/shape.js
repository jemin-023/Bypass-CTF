const d=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'));
function s(x,dep){const p='  '.repeat(dep);for(const k of Object.keys(x).slice(0,Array.isArray(x)?2:40)){const v=x[k];if(v&&typeof v=='object'){console.log(p+k,Array.isArray(v)?'arr':'obj',Object.keys(v).length);if(dep<5)s(v,dep+1)}else console.log(p+k,'=',String(v).slice(0,600),'len',String(v).length)}}
s(d,0)
