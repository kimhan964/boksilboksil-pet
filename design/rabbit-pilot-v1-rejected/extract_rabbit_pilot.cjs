// Atlas slicing only: preserves generated RGBA artwork without painting parts.
const fs=require('fs'),path=require('path'),sharp=require('sharp');
async function main(){
  for(const stage of ['adult','baby']){
    const file=`design/rabbit-pilot-v1/${stage}-authoring-atlas.png`;
    const {data,info}=await sharp(file).ensureAlpha().raw().toBuffer({resolveWithObject:true});
    const seen=new Uint8Array(info.width*info.height),components=[];
    for(let y=0;y<info.height;y++)for(let x=0;x<info.width;x++){
      let start=y*info.width+x;if(seen[start]||data[start*4+3]<40)continue;
      const queue=[start];seen[start]=1;let count=0,l=x,r=x,t=y,b=y;
      for(let k=0;k<queue.length;k++){
        const p=queue[k],px=p%info.width,py=Math.floor(p/info.width);count++;
        l=Math.min(l,px);r=Math.max(r,px);t=Math.min(t,py);b=Math.max(b,py);
        for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){
          const xx=px+dx,yy=py+dy;if(xx<0||xx>=info.width||yy<0||yy>=info.height)continue;
          const q=yy*info.width+xx;if(!seen[q]&&data[q*4+3]>=40){seen[q]=1;queue.push(q);}
        }
      }
      if(count>2000)components.push({l,r,t,b,count,cx:(l+r)/2,cy:(t+b)/2});
    }
    if(components.length!==5)throw Error(`${stage}: expected five intact components, got ${components.length}`);
    components.sort((a,b)=>a.cy-b.cy);
    const top=components.splice(0,2).sort((a,b)=>a.cx-b.cx);
    const mid=components.splice(0,2).sort((a,b)=>a.cx-b.cx);
    const mapping={head:top[0],body:top[1],leg_near:mid[0],leg_far:mid[1],tail:components[0]};
    const report={};
    for(const [name,c] of Object.entries(mapping)){
      const left=Math.max(0,c.l-3),top=Math.max(0,c.t-3);
      const width=Math.min(info.width,c.r+4)-left,height=Math.min(info.height,c.b+4)-top;
      await sharp(file).extract({left,top,width,height}).png().toFile(`assets/rabbit-pilot-v1/parts/${stage}-${name}.png`);
      report[name]={left,top,width,height};
    }
    fs.writeFileSync(`design/rabbit-pilot-v1/${stage}-extraction.json`,JSON.stringify(report,null,2));
    console.log(stage,report);
  }
}
main().catch(e=>{console.error(e);process.exitCode=1});
