"""Build the wire-shortener assembly books from the production STL."""
from concurrent.futures import ThreadPoolExecutor
import csv,hashlib,json,shutil,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'components'))
from wire_assembly import assembly_booklet,assembly_viewer
from working_3mf import records,pieces_for
TOOLS=ROOT/'components/wire_assembly';CACHE=ROOT/'build/wire_assembly'
URL='https://github.com/oomlout/oobb_part_holder_electronic_wire_shortener_version_5'
NOTICE='AI-generated CAD images and instructions. Errors possible.'


def prepare(part_filter=''):
    jobs=[];books=[];CACHE.mkdir(parents=True,exist_ok=True)
    for folder,data in records():
        if part_filter not in folder.name:continue
        d=data['oobb_details'];stage=CACHE/folder.name;stage.mkdir(exist_ok=True);output=folder/'assembly';raw=output/'render/raw';raw.mkdir(parents=True,exist_ok=True)
        items=pieces_for(folder);shift=(d['width']+2)*15
        meshes={'insert':items[0][1].copy(),'base':items[1][1].copy(),'cover':items[2][1].copy()}
        meshes['insert'].apply_translation([shift,0,0]);meshes['cover'].apply_translation([-shift,0,0])
        sources={}
        for key,mesh in meshes.items():
            sources[key]=stage/(key+'.stl');mesh.export(sources[key])
        def obj(key):return [str(sources[key].resolve()),'black' if key=='insert' else 'teal',[0,0,0],[0,0,0]]
        def job(target,objects):jobs.append(dict(target=str(target.resolve()),objects=objects,eye=[1.15,-1.55,1.35],size=820))
        views=[[obj('base')],[obj('base'),obj('insert')],[obj('base'),obj('insert'),obj('cover')]]
        for n,state in enumerate(views,1):job(raw/f'step_{n:02d}.png',state)
        job(raw/'book_cover.png',views[-1]);job(raw/'overview.png',views[1])
        for key in meshes:job(raw/f'part_{key}.png',[obj(key)])
        parts={key:dict(key=key,id=folder.name,name=label,quantity=1) for key,label in [('base','Base'),('insert','Winding insert'),('cover','Cover')]}
        actions=['Place the printed base with its open side up.','Seat the winding insert inside the base.','Route the wire through the end openings and fit the cover.']
        groups=[{'base':1},{'insert':1},{'cover':1}]
        steps=[dict(key=f'step_{n:02d}',title=action,action=action,loose_parts=group) for n,(action,group) in enumerate(zip(actions,groups),1)]
        subtitle=f"{d['width']} × {d['height']} / {d['depth']} mm"
        book=dict(cover_title='Wire shortener',cover_subtitle=subtitle,logo_svg='source_file/oomlout_logo_unshaded_original.svg',logo_symbol_subpaths=3,
                  project_url=URL,project_name=folder.name,details_title='Dimensions and preparation',details=[f"OOBB {subtitle} design.",'Print one base, one winding insert and one cover.','Test the fit and wire routing before use.','Physical fit has not been verified.',NOTICE],
                  summary_title='Printed parts',hardware_title='Hardware',summary_step=True,summary_view='book_cover',signature_pages=4,viewer_layout='a4-landscape-four-step',viewer_start='page-01')
        payload=dict(style=json.loads((TOOLS/'style.json').read_bytes()),parts=parts,printed_keys=list(parts),configuration_title=subtitle,steps=steps,
                     physical_item_count=3,source_sha256={(folder/'3dpr.stl').relative_to(ROOT).as_posix():hashlib.sha256((folder/'3dpr.stl').read_bytes()).hexdigest()},book=book)
        books.append((folder,output,payload))
    if not books:raise ValueError('No matching wire shorteners')
    return jobs,books


def main(**kwargs):
    jobs,books=prepare(kwargs.get('filter',''));exe=shutil.which('blender')
    if not exe:raise FileNotFoundError('Blender is required for assembly illustrations')
    cachefile=CACHE/'render_hashes.json';previous=json.loads(cachefile.read_bytes()) if cachefile.exists() else {}
    worker=hashlib.sha256((TOOLS/'render.py').read_bytes()).hexdigest()
    def sig(job):return hashlib.sha256((worker+json.dumps(job,sort_keys=True)+''.join(hashlib.sha256(Path(i[0]).read_bytes()).hexdigest() for i in job['objects'])).encode()).hexdigest()
    hashes={job['target']:sig(job) for job in jobs};pending=[job for job in jobs if previous.get(job['target'])!=hashes[job['target']] or not Path(job['target']).is_file()]
    def run(batch):
        selected=pending[batch::2]
        if not selected:return
        file=CACHE/f'jobs_{batch}.json';file.write_text(json.dumps(selected),encoding='utf-8')
        with (CACHE/f'blender_{batch}.log').open('w') as log:subprocess.run([exe,'--background','--python-exit-code','1','--python',str(TOOLS/'render.py'),'--',str(file)],stdout=log,stderr=subprocess.STDOUT,check=True)
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(run,range(2)))
    previous.update(hashes);cachefile.write_text(json.dumps(previous,indent=2),encoding='utf-8')
    for folder,output,data in books:
        with (output/'parts.csv').open('w',newline='',encoding='utf-8') as stream:
            writer=csv.writer(stream);writer.writerow(['part','quantity','identity'])
            for item in data['parts'].values():writer.writerow([item['name'],item['quantity'],item['id']])
        assembly_booklet.publish(output=output,data=data);assembly_booklet.review_outputs(output=output,data=data);assembly_viewer.publish(output=output,data=data)
        thumbnails=output/'thumbnails';thumbnails.mkdir(exist_ok=True)
        for n in range(1,4):
            with Image.open(output/'cards'/f'step_{n:02d}.png') as image:
                image=image.convert('RGB');image.thumbnail((480,480),Image.Resampling.LANCZOS);image.save(thumbnails/f'step_{n:02d}.png')
        with Image.open(output/'render/raw/book_cover.png') as source:
            image=source.convert('RGBA');image.thumbnail((360,360),Image.Resampling.LANCZOS);sheet=Image.new('RGB',image.size,'white');sheet.paste(image,mask=image.getchannel('A'));sheet.save(output/'thumbnail.png')
        sheet=Image.new('RGB',(1600,900),'#f6f5f0')
        for i,key in enumerate(('book_cover','overview')):
            with Image.open(output/'render/raw'/f'{key}.png') as source:
                image=source.convert('RGBA');image.thumbnail((760,760),Image.Resampling.LANCZOS);sheet.paste(image,(20+i*800+(760-image.width)//2,85+(760-image.height)//2),image)
        ImageDraw.Draw(sheet).text((35,25),f"Wire shortener · {data['configuration_title']}",fill='#173333',font=ImageFont.load_default(size=26))
        sheet.save(folder/'3dpr_presentation.png',compress_level=3)
    print(f'Published {len(books)} wire-shortener guides',flush=True)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--filter',default='');main(**vars(p.parse_args()))
