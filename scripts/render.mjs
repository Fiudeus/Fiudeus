// Optional development dependency: sharp. No Node dependency reaches README.
import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const sharp=require(process.env.PROFILE_NODE_MODULES?path.join(process.env.PROFILE_NODE_MODULES,'sharp'):'sharp');
const args=process.argv.slice(2);
const root=path.resolve(args.includes('--root') ? args[args.indexOf('--root')+1] : '.');
const out=path.resolve(process.env.PROFILE_QA_OUT || path.join(root,'previews/qa'));
// The local viewer embeds release metadata directly so file:// previews also work.
const viewer = await fs.readFile(path.join(root, 'previews/index.html'), 'utf8');
const {order: themes, appearances, release} = JSON.parse(
  viewer.match(/<script id="profile-settings" type="application\/json">([^<]+)<\/script>/)[1]
);
const assets=new Set(await fs.readdir(path.join(root,'profile')));
const platforms=['contact-kaggle','contact-codeforces'].filter(name=>assets.has(`${name}-${release.theme}.svg`));
const scenes=[
  ['session',['contact-telegram','contact-discord','contact-vk']],
  ['fastfetch',['ansi-palette']],
  ['toolbox',platforms],
];
if(assets.has(`achievements-${release.theme}.svg`))scenes.push(['achievements',[]]);
await fs.mkdir(out,{recursive:true});
for(const compact of [false,true])for(const theme of themes){
  const width=compact?540:900;let top=16;const layers=[];
  for(const [name,separator] of scenes){
    const source=await fs.readFile(path.join(root,'profile',`${name}${compact?'-compact':''}${name==='session'?'-still':''}-${theme}.svg`));
    const img=sharp(source),meta=await img.metadata();
    layers.push({input:await img.png().toBuffer(),left:16,top});top+=meta.height+16;
    if(!separator.length)continue;
    const badges=await Promise.all(separator.map(async badge=>{
      const image=sharp(await fs.readFile(path.join(root,'profile',`${badge}-${theme}.svg`)));
      return{input:await image.png().toBuffer(),meta:await image.metadata()};
    }));
    const rowWidth=badges.reduce((total,badge)=>total+badge.meta.width,0)+8*(badges.length-1);
    let left=16+Math.round((width-rowWidth)/2);
    for(const badge of badges){layers.push({input:badge.input,left,top});left+=badge.meta.width+8;}
    top+=28+16;
  }
  const output=path.join(out,`profile${compact?'-compact':''}-${theme}.png`);
  await sharp({create:{width:width+32,height:top,channels:4,background:appearances[theme]==='dark'?'#0d1117':'#fff'}})
    .composite(layers).png().toFile(output);
  console.log(path.relative(root,output));
}
for(const theme of themes)for(const style of ['tree','badges','panels']){
  const source=await fs.readFile(path.join(root,'previews/toolbox',`${style}-${theme}.svg`));
  await sharp(source).png().toFile(path.join(out,`toolbox-${style}-${theme}.png`));
}
