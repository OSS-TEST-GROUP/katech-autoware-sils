"""Private AIHub fixture extraction; select before inference, never by predictions."""
import argparse
import io
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from evaluate import sha, save

def main():
    p = argparse.ArgumentParser(); p.add_argument('--index', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True); a = p.parse_args()
    items = json.loads(a.index.read_text()); a.output.mkdir(parents=True, exist_ok=False)
    cases = []; thumbs = []
    for light in ('daylight', 'night'):
        for label in ('red', 'yellow', 'green', 'greenleft', 'redleft'):
            candidates = [r for r in items if r['label'] == label and r['stratum'].split('/')[1] == light]
            row = min(candidates, key=lambda r: r['rank'])
            ident = '%02d-%s-%s' % (len(cases)+1, light, label)
            with Path(row['archive']).open('rb') as f:
                f.seek(row['offset']); raw = f.read(row['size'])
            if len(raw) != row['size']: raise ValueError('Truncated image')
            img = Image.open(io.BytesIO(raw)).convert('RGB')
            if list(img.size) != row['image_dimensions']: raise ValueError('Image dimensions differ')
            target = a.output / (ident+'.jpg'); target.write_bytes(raw)
            x,y,r,b = row['box']; w,h = r-x,b-y
            window = [max(0,x-w),max(0,y-h),min(img.width,r+w),min(img.height,b+h)]
            cases.append({'id':ident,'file':target.name,'sha256':sha(target),'expected':label,
                          'box':row['box'],'search_window':window,'source_id':row['id']})
            thumb = Image.new('RGB',(480,150),'white'); crop=img.crop(row['box']);crop.thumbnail((450,100))
            crop=img.crop(row['box']).resize((min(450,w*4),min(100,h*4)))
            thumb.paste(crop,(12,35));ImageDraw.Draw(thumb).text((12,10),ident,fill='black');thumbs.append(thumb)
    save(a.output/'fixtures.json',{'schema':1,'selection':'Minimum existing rank in each day/night x 5 label stratum; no prediction filter. Previously used validation images, not independent accuracy evaluation.',
          'label_status':'Existing dataset labels; witness visual review pending', 'source_index_sha256':sha(a.index),
          'private_data':True,'public_redistribution_included':False,'cases':cases})
    canvas=Image.new('RGB',(960,750),'#dddddd')
    for i,thumb in enumerate(thumbs):canvas.paste(thumb,((i//5)*480,(i%5)*150))
    canvas.save(a.output/'review.png')

if __name__ == '__main__':main()
