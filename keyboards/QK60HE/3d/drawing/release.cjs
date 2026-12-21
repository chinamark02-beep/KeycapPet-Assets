const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const dir=__dirname,out=path.resolve(dir,'../../../../../..');
const a=execFileSync(path.resolve(process.env.NODE_PATH.split(path.delimiter)[0],'esbuild/esbuild.exe'),[path.join(dir,'scene.js'),'--bundle','--minify','--format=iife','--legal-comments=eof','--target=es2021'],{maxBuffer:55e6,encoding:'utf8'});
fs.writeFileSync(path.join(out,'QK60HE-D.html'),fs.readFileSync(path.join(dir,'page.html'),'utf8').replace('/*PROGRAM*/',()=>a.replace(/<\/script/ig,'<\\/script')));
console.log('D bundle',a.length)