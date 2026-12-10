"""Freeze a separate size-qualified input set without consulting predictions."""
import argparse
import io
import json
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from evaluate import sha, save, now


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index', type=Path, required=True)
    parser.add_argument('--protocol', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    protocol = json.loads(args.protocol.read_text())
    rows = json.loads(args.index.read_text())
    args.output.mkdir(parents=True, exist_ok=False)
    cases = []
    canvas = Image.new('RGB', (1000, 1000), 'white')
    for lighting in protocol['lighting']:
        for label in protocol['states']:
            eligible = [r for r in rows if r['label'] == label and r['stratum'].split('/')[1] == lighting
                        and r['box'][2] - r['box'][0] >= protocol['min_box_width_pixels']
                        and r['box'][3] - r['box'][1] >= protocol['min_box_height_pixels']]
            if not eligible:
                raise ValueError('No eligible input for ' + lighting + '/' + label)
            rejected = []
            for row in sorted(eligible, key=lambda r: (r['rank'], r['id'])):
                with Path(row['archive']).open('rb') as stream:
                    stream.seek(row['offset'])
                    raw = stream.read(row['size'])
                if len(raw) != row['size']:
                    raise ValueError('Truncated input')
                image = Image.open(io.BytesIO(raw)).convert('RGB')
                if list(image.size) != row['image_dimensions']:
                    raise ValueError('Image dimensions changed')
                gate = protocol.get('visible_lamp_gate')
                fraction = None
                if gate:
                    pixels = np.asarray(image.crop(row['box']), dtype=np.float32)
                    value = pixels.max(2)
                    saturation = (value - pixels.min(2)) / np.maximum(value, 1)
                    fraction = float(((value >= gate['min_max_channel']) &
                                     ((saturation >= gate['min_saturation']) |
                                      (value >= gate['white_max_channel']))).mean())
                    if fraction < gate['min_eligible_fraction']:
                        rejected.append(dict(source_id=row['id'], rank=row['rank'],
                                             reason='No sufficient visible lamp evidence in annotated box',
                                             qualifying_pixel_fraction=fraction))
                        continue
                break
            else:
                raise ValueError('No observable input for ' + lighting + '/' + label)
            x, y, right, bottom = row['box']
            width, height = right - x, bottom - y
            if not (0 <= x < right <= image.width and 0 <= y < bottom <= image.height):
                raise ValueError('Invalid box')
            ident = f'{len(cases)+1:02d}-{lighting}-{label}'
            target = args.output / (ident + '.jpg')
            target.write_bytes(raw)
            cases.append(dict(id=ident, file=target.name, sha256=sha(target), expected=label,
                              box=row['box'], source_id=row['id'], rank=row['rank'],
                              eligible_population=len(eligible),
                              rejected_before_inference=rejected,
                              qualifying_pixel_fraction=fraction,
                              search_window=[max(0, x-width), max(0, y-height),
                                             min(image.width, right+width), min(image.height, bottom+height)]))
            tile = Image.new('RGB', (500, 200), 'white')
            draw = ImageDraw.Draw(tile)
            draw.text((10, 8), f'{ident} | original box {width} x {height} px', fill='black')
            crop = image.crop(row['box'])
            scale = min(470 / width, 150 / height)
            crop = crop.resize((round(width*scale), round(height*scale)), Image.Resampling.NEAREST)
            tile.paste(crop, (10, 35))
            i = len(cases) - 1
            canvas.paste(tile, ((i//5)*500, (i%5)*200))
    save(args.output / 'fixtures.json', dict(schema=1, created_utc=now(),
         selection=protocol['selection'], protocol_sha256=sha(args.protocol),
         preparation_script_sha256=sha(__file__),
         label_status='Dataset labels; no witness sign-off asserted',
         source_index_sha256=sha(args.index), private_data=True,
         public_redistribution_included=False, replaces_original_test=False, cases=cases))
    canvas.save(args.output / 'review.png')
    print(json.dumps(dict(cases=len(cases), manifest_sha256=sha(args.output/'fixtures.json'), inference_performed=False)))


if __name__ == '__main__':
    main()
