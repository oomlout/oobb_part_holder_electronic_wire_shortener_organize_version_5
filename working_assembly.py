"""Build the wire-shortener assembly books from the production STL."""
from concurrent.futures import ThreadPoolExecutor
import csv,hashlib,json,shutil,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'components'))
from wire_assembly import assembly_booklet,assembly_viewer
from working_3mf import records,pieces_for
TOOLS=ROOT/'components/wire_assembly';CACHE=ROOT/'build/wire_assembly'
URL='https://github.com/oomlout/oobb_part_holder_electronic_wire_shortener_version_5'
NOTICE='AI-generated CAD images and instructions. Errors possible.'


def hardware_meshes(length):
    """Representative metal hardware, in mm, with screw tips at Z=0."""
    countersunk=trimesh.creation.revolve(np.array([[0,0],[1.5,0],[1.5,23.35],[2.9,25],[0,25]]),sections=32)
    socket=trimesh.creation.revolve(np.array([[0,0],[1.5,0],[1.5,length],[2.75,length],[2.75,length+3],[1.25,length+3],[1.25,length+1.5],[0,length+1.5]]),sections=32)
    nut=trimesh.creation.annulus(r_min=1.6,r_max=3.15,height=2.4,sections=6)
    nut.apply_translation([0,0,1.2])
    return {'insert_screw':countersunk,'cover_screw':socket,'nut':nut}


def prepare(part_filter=''):
    jobs=[];books=[];CACHE.mkdir(parents=True,exist_ok=True)
    hardware=json.loads((ROOT/'source_file/wire_hardware_checks.json').read_bytes())
    for folder,data in records():
        if part_filter not in folder.name:continue
        d=data['oobb_details'];stage=CACHE/folder.name;stage.mkdir(exist_ok=True);output=folder/'assembly';raw=output/'render/raw';raw.mkdir(parents=True,exist_ok=True)
        items=pieces_for(folder);shift=(d['width']+2)*15
        meshes={'insert':items[0][1].copy(),'base':items[1][1].copy(),'cover':items[2][1].copy()}
        meshes['insert'].apply_translation([shift,0,0]);meshes['cover'].apply_translation([-shift,0,0])
        cap_length=d['depth']-5
        if cap_length not in (25,35):raise ValueError(f'No verified cover fastener for {folder.name}: {cap_length} mm')
        meshes.update(hardware_meshes(cap_length))
        sources={}
        for key,mesh in meshes.items():
            sources[key]=stage/(key+'.stl');mesh.export(sources[key])
        def obj(key,position=(0,0,0)):
            role=('black' if key=='insert' else 'fastener' if key in ('insert_screw','cover_screw') else 'steel' if key=='nut' else 'teal')
            return [str(sources[key].resolve()),role,list(position),[0,0,0]]
        def job(target,objects,eye=(1.15,-1.55,1.35)):jobs.append(dict(target=str(target.resolve()),objects=objects,eye=list(eye),size=820))
        middle=[(0,y,0) for y in (-15,15)]
        ends=[(x,y,0) for x in (-7.5,7.5) for y in (-(d['height']-1)*7.5,(d['height']-1)*7.5)]
        def instances(key,positions,z=0):return [obj(key,(x,y,z)) for x,y,_ in positions]
        nuts=instances('nut',middle+ends)
        center_screws=instances('insert_screw',middle)
        cap_screws=instances('cover_screw',ends)
        base=[obj('base')]+nuts
        open_assembly=base+[obj('insert')]+center_screws
        complete=open_assembly+[obj('cover')]+cap_screws
        views=[
            [obj('base')]+instances('nut',middle+ends,-12),
            base+[obj('insert',(0,0,14))]+instances('insert_screw',middle,d['depth']+5),
            open_assembly+[obj('cover',(0,0,18))],
            open_assembly+[obj('cover')]+instances('cover_screw',ends,20),
        ]
        for n,state in enumerate(views,1):
            job(raw/f'step_{n:02d}.png',state,eye=(1.15,-1.55,-1.35) if n==1 else (1.15,-1.55,1.35))
        job(raw/'book_cover.png',complete);job(raw/'overview.png',open_assembly)
        for key in meshes:job(raw/f'part_{key}.png',[obj(key)])
        parts={key:dict(key=key,id=folder.name,name=label,quantity=1) for key,label in [('base','Base'),('insert','Winding insert'),('cover','Cover')]}
        for key,source,label,quantity in [('nut','nut','M3 nut',6),('insert_screw','insert_screw','M3 × 25 countersunk screw',2),('cover_screw',f'cover_{cap_length}',f'M3 × {cap_length} socket-cap screw',4)]:
            parts[key]=dict(hardware[source],key=key,name=label,quantity=quantity)
        actions=['Seat six M3 nuts in the base’s underside pockets, then place it open side up.',
                 'Seat the winding insert and secure it with two M3 × 25 countersunk screws before closing the cover.',
                 'Route the wire through the end openings and fit the cover over the insert.',
                 f'Fasten the cover with four M3 × {cap_length} socket-cap screws. Tighten evenly.']
        groups=[{'base':1,'nut':6},{'insert':1,'insert_screw':2},{'cover':1},{'cover_screw':4}]
        steps=[dict(key=f'step_{n:02d}',title=action,action=action,loose_parts=group) for n,(action,group) in enumerate(zip(actions,groups),1)]
        subtitle=f"{d['width']} × {d['height']} / {d['depth']} mm"
        book=dict(cover_title='Wire shortener',cover_subtitle=subtitle,logo_svg='source_file/oomlout_logo_unshaded_original.svg',logo_symbol_subpaths=3,
                  project_url=URL,project_name=folder.name,details_title='Dimensions and preparation',details=[f"OOBB {subtitle} design.",'Print one base, one winding insert and one cover.',f'Use two M3 × 25 countersunk screws, four M3 × {cap_length} socket-cap screws and six M3 nuts.','Fasten the insert before fitting the cover.','Test the fit and wire routing before use.','Physical fit has not been verified.',NOTICE],
                  summary_title='Printed parts',hardware_title='Hardware',summary_step=True,summary_view='book_cover',signature_pages=4,viewer_layout='a4-landscape-four-step',viewer_start='page-01')
        dependencies=[folder/'3dpr.stl',ROOT/'working_scad.py',ROOT/'working_assembly.py',ROOT/'source_file/wire_hardware_checks.json',ROOT/'source_file/oomlout_logo_unshaded_original.svg']
        dependencies += [TOOLS/name for name in ('render.py','style.json','assembly_booklet.py','assembly_book_sheets.py','assembly_book_pages.py','assembly_viewer.py','assembly_viewer.html')]
        payload=dict(style=json.loads((TOOLS/'style.json').read_bytes()),parts=parts,printed_keys=['base','insert','cover'],configuration_title=subtitle,steps=steps,
                     physical_item_count=15,source_sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies},book=book)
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
            writer=csv.writer(stream);writer.writerow(['part','quantity','identity','md5','md5_6_alpha','short_url','identity_source'])
            for item in data['parts'].values():writer.writerow([item['name'],item['quantity'],item['id'],item.get('md5',''),item.get('md5_6_alpha',''),item.get('short_url',''),item.get('identity_source','')])
        assembly_booklet.publish(output=output,data=data);assembly_booklet.review_outputs(output=output,data=data);assembly_viewer.publish(output=output,data=data)
        thumbnails=output/'thumbnails';thumbnails.mkdir(exist_ok=True)
        for n in range(1,len(data['steps'])+1):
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
