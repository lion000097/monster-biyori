// Lossless distribution-only JavaScript minification. Keep the original licensed
// inflater and unmodified base64 strings for the existing launcher packer.
const fs = require('node:fs');
const terser = require('terser');
async function main(){
  const [input,output]=process.argv.slice(2);
  const html=fs.readFileSync(input,'utf8');
  const begin=html.indexOf("<script>\n(async()=>{");
  if(begin<0)throw Error('Launcher game script missing');
  const start=begin+'<script>'.length,end=html.indexOf('</script>',start);
  let js=html.slice(start,end);
  const ia=js.indexOf('/* Embedded, unmodified pako '), iz=js.indexOf('\n})();',js.indexOf('  return module.exports.inflate;',ia))+6;
  if(ia<0||iz<ia)throw Error('Inflater missing');
  const inflater=js.slice(ia,iz);
  js=js.slice(0,ia)+'__KEEP_ORIGINAL_INFLATER__'+js.slice(iz);
  const pieces=[];
  js=js.replace(/[A-Za-z0-9+/=]{200,}/g,s=>{const key=pieces.length;pieces.push(s);return '__GAME_LITERAL_'+key+'__'});
  const m=await terser.minify(js,{
    ecma:2022,compress:false,
    mangle:{reserved:['GAME_APP_VERSION','inflateCharacter12523','__KEEP_ORIGINAL_INFLATER__'],keep_fnames:true},
    format:{comments:/@license|@preserve|^!/,quote_style:1,keep_numbers:true}
  });
  let result=m.code.replace(/__GAME_LITERAL_(\d+)__/g,(_,n)=>pieces[n]);
  result=result.replace('__KEEP_ORIGINAL_INFLATER__',()=>inflater);
  if(!result.includes("GAME_APP_VERSION='1.26.2'")||!result.includes(inflater))throw Error('Version or inflater lost');
  fs.writeFileSync(output,html.slice(0,start)+result+html.slice(end));
}
main().catch(e=>{console.error(e);process.exitCode=1});
