from pathlib import Path
import argparse
if __name__ == "__main__":
    parser=argparse.ArgumentParser(description='Enlarge the six woodland tree decorations without changing their ground tiles.')
    parser.add_argument('src', type=Path)
    parser.add_argument('dst', type=Path)
    args=parser.parse_args()
def patch(src):
    anchor='function gardenMapFrame(b,f,preview,menu=false){'
    old='if (Object.hasOwn(woodlandTreeArt, b.type)) return townNativeFrame(b.type, validFacing(f), woodlandTreeArt).canvas;'
    assert src.count(anchor)==src.count(old)==1
    src=src.replace(anchor,'''// Draw the original four-way art at a larger pixel scale. Keep the ground contact
    // fixed, with a small inner margin at the edge of the one-tile visual envelope.
    const woodlandTreeSizes = {
      mossySapling:[1.52,1.40], twinBirches:[1.35,1.10],
      roundBerryTree:[1.37,1.26], woodlandBellTree:[1.30,1.22],
      windsweptPine:[1.28,1.36], fireflyHollowTree:[1.33,1.23]
    };
    const woodlandTreeFrames=new Map();
    function woodlandTreeFrame(type,face){
      const key=type+':'+face;
      if(woodlandTreeFrames.has(key))return woodlandTreeFrames.get(key);
      const {canvas,rgba,size}=townNativeFrame(type,face,woodlandTreeArt);
      let l=size,r=0,t=size,b=0;
      for(let y=0;y<size;y++)for(let x=0;x<size;x++){
        if(!rgba[(y*size+x)*4+3])continue;
        l=Math.min(l,x);r=Math.max(r,x+1);t=Math.min(t,y);b=Math.max(b,y+1);
      }
      const [sx,sy]=woodlandTreeSizes[type], w=r-l, h=b-t;
      const width=Math.min(size-4,Math.round(w*sx));
      const height=Math.min(b-1,Math.round(h*sy));
      const left=clamp(Math.round(size/2+(l-size/2)*width/w),2,size-width-2);
      const art=pixelSprite(size,size,g=>{
        g.imageSmoothingEnabled=false;
        // Keep the last five rows (ground contact) pixel-identical. Taper into
        // the wider canopy across the lower trunk so the roots never slide.
        const contact=5, extraHeight=height-contact, body=h-contact;
        for(let dy=0;dy<extraHeight;dy++){
          const blend=clamp((extraHeight-1-dy)/10,0,1);
          const yy=t+Math.min(body-1,Math.floor((dy+.5)*body/extraHeight));
          g.drawImage(canvas,l,yy,w,1,Math.round(l+(left-l)*blend),b-height+dy,Math.round(w+(width-w)*blend),1);
        }
        g.drawImage(canvas,l,b-contact,w,contact,l,b-contact,w,contact);
      });
      woodlandTreeFrames.set(key,art);
      return art;
    }
    
    '''+anchor).replace(old,'if (Object.hasOwn(woodlandTreeArt, b.type)) return woodlandTreeFrame(b.type, validFacing(f));')
    return src

if __name__ == "__main__":
    args.dst.write_text(patch(args.src.read_text()))
