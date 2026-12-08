// Extract the VARCO cutout atlas without changing the character's artwork.
// Run with NODE_PATH pointing at a Node installation that provides sharp.
const fs = require('fs');
const path = require('path');
const sharp = require('sharp');
const root = path.resolve(__dirname, '..');
async function main() {
  const source = path.join(root, 'design/rabbit-v2/parts-source.png');
  const {data, info} = await sharp(source).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  const specs = [
    ['head',0,0],['body',1,0],['ear_up',2,0],['ear_out',3,0],
    ['arm_near',0,1],['arm_far',1,1],['foot_near',2,1],['foot_far',3,1],
    ['tail',0,2],['bow',1,2],['eyes_open',2,2],['eyes_closed',3,2]
  ];
  const rows=[0,430,790,info.height];
  const dest=path.join(root,'assets/rabbit-v2/parts');
  fs.mkdirSync(dest,{recursive:true});
  const report={source:'design/rabbit-v2/parts-source.png',parts:{}};
  for(const [name,col,row] of specs) {
    const left=Math.round(col*info.width/4), right=Math.round((col+1)*info.width/4);
    const top=rows[row], bottom=rows[row+1], w=right-left, h=bottom-top;
    const out=Buffer.alloc(w*h*4);
    let x0=w,y0=h,x1=0,y1=0;
    for(let y=0;y<h;y++) for(let x=0;x<w;x++) {
      const s=((y+top)*info.width+x+left)*4, d=(y*w+x)*4;
      const r=data[s],g=data[s+1],b=data[s+2];
      const spill=Math.min(g-r,b-r);
      let a=spill<=10?1:Math.max(0,1-(spill-10)/210);
      if(a<.025) a=0;
      out[d]=a?Math.min(255,Math.round(r/a)):0;
      out[d+1]=a?Math.max(0,Math.min(255,Math.round((g-(1-a)*245)/a))):0;
      out[d+2]=a?Math.max(0,Math.min(255,Math.round((b-(1-a)*245)/a))):0;
      out[d+3]=Math.round(a*255);
      if(a>.02) {x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y);}
    }
    if(x1<=x0||y1<=y0) throw Error('Empty part '+name);
    const bounds={left:x0,top:y0,width:x1-x0+1,height:y1-y0+1};
    await sharp(out,{raw:{width:w,height:h,channels:4}}).extract(bounds).png().toFile(path.join(dest,name+'.png'));
    report.parts[name]={source_rect:[left+x0,top+y0,bounds.width,bounds.height]};
  }
  fs.writeFileSync(path.join(root,'design/rabbit-v2/extraction.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report));
}
main().catch(e=>{console.error(e);process.exit(1)});
