"""Publish browsable wire-shortener documentation and navigation."""
import json,os,shutil,sys
from pathlib import Path
from urllib.parse import quote
from working_3mf import ROOT,records

START='<!-- wire-catalogue:start -->';END='<!-- wire-catalogue:end -->'
HOST='https://oomlout.github.io/oobb_part_holder_electronic_wire_shortener_version_5'
NOTICE='AI-generated CAD images and instructions. Errors possible.'
ORIGIN=('This is an entirely AI-generated coding project. The source code is largely unreadable by humans, '
        'but usable generated files are included. It is published so others can use their own AI tools to understand, modify and regenerate the design.')


def relative(target,page):return quote(os.path.relpath(target,page.parent).replace('\\','/'),safe='/.-_')


def write_section(path,content):
    path.parent.mkdir(parents=True,exist_ok=True);old=path.read_text(encoding='utf-8') if path.exists() else ''
    if (START in old)!=(END in old) or old.count(START)>1 or old.count(END)>1:raise ValueError(f'Malformed markers in {path}')
    block=START+'\n'+content.rstrip()+'\n'+END
    if START in old:old=old[:old.index(START)]+block+old[old.index(END)+len(END):]
    else:old=block+('\n\n'+old if old else '')
    path.write_text(old.strip()+'\n',encoding='utf-8')


def main(**kwargs):
    rows=list(records());nav=ROOT/'navigation_oobb';branches={};table=[]
    for folder,data in rows:
        d=data['oobb_details'];identity=folder.name;title=f"Wire shortener · {d['width']} × {d['height']} · {d['depth']} mm"
        leaf=nav.joinpath(*[str(data[f'taxonomy_{i}']) for i in range(1,16) if data.get(f'taxonomy_{i}')]);leaf.mkdir(parents=True,exist_ok=True)
        source=folder/'3dpr.stl';dest=leaf/'3dpr.stl'
        if not dest.is_file() or dest.read_bytes()!=source.read_bytes():shutil.copyfile(source,dest)
        if dest.read_bytes()!=source.read_bytes():raise ValueError(f'Navigation mesh differs: {dest}')
        (leaf/'oomp_id.txt').write_text(identity+'\n',encoding='utf-8')
        preview=folder/'3dpr_presentation.png';assembly=folder/'assembly';manifest=json.loads((assembly/'assembly_manifest.json').read_bytes())
        hosted=f'{HOST}/parts/{quote(identity,safe="")}/assembly/assembly_instructions.html'
        partpage=folder/'README.md'
        lines=[f'# {title}','','A three-piece OOBB enclosure for managing excess wire.','',ORIGIN,'',NOTICE,'',
               '[![Generated assembled and open views](3dpr_presentation.png)](./)','','## Details','',
               f"OOBB grid: {d['width']} × {d['height']}; depth: {d['depth']} mm. The printed set contains a base, winding insert and cover.",'',
               '[Print STL](3dpr.stl) · [OpenSCAD source](3dpr.scad) · [Assembly PDF](assembly/assembly_instructions.pdf) · '+f'[Hosted viewer]({hosted})','',
               '## Parts','','Print one base, one winding insert and one cover.','',
               '| Hardware | Quantity | OOMP |','| --- | ---: | --- |']
        for key in ('insert_screw','cover_screw','nut'):
            item=manifest['parts'][key]
            lines.append(f"| [{item['name']}]({item['identity_source']}) | {item['quantity']} | [{item['md5_6_alpha']}]({item['short_url']}) |")
        lines += ['', '## Assembly','',f'[Hosted viewer]({hosted}) · [Printable booklet](assembly/assembly_instructions.pdf)','']
        for n,step in enumerate(manifest['steps'],1):
            lines += [f"### {n}. {step['action']}",'',f'[![Assembly step {n}](assembly/thumbnails/step_{n:02d}.png)](assembly/cards/step_{n:02d}.png)','']
        lines += ['Check the fit and wire routing with a physical print before use.','']
        write_section(partpage,'\n'.join(lines))
        leafpage=leaf/'README.md';write_section(leafpage,f"# {title}\n\n[![Generated preview]({relative(preview,leafpage)})]({relative(folder,leafpage)}/)\n\n[Part folder]({relative(folder,leafpage)}/) · [Print STL](3dpr.stl)\n\n**OOMP ID:** `{identity}`")
        parent=leaf
        while parent!=nav:
            branches.setdefault(parent.parent,set()).add(parent);parent=parent.parent
        rootpage=ROOT/'README.md';thumb=relative(assembly/'thumbnail.png',rootpage);target=relative(folder,rootpage)
        table.append(f'| [![{title}]({thumb})]({target}/) | [{title}]({target}/) | [Hosted viewer]({hosted}) | [PDF]({relative(assembly/"assembly_instructions.pdf",rootpage)}) |')
    for branch,children in branches.items():
        page=branch/'README.md';lines=['# OOBB wire-shortener catalogue','']
        for child in sorted(children):
            target=next((folder for folder,d in rows if child==nav.joinpath(*[str(d[f'taxonomy_{i}']) for i in range(1,16) if d.get(f'taxonomy_{i}')])),child)
            lines.append(f'- [{child.name.replace("_"," ")}]({relative(target,page)}/)')
        write_section(page,'\n'.join(lines))
    root=['# OOBB wire shorteners','','Three-piece OOBB enclosures for taking up excess wire in a compact, printable housing.','',
          '[OOBB modular building system](https://github.com/oomlout/oomlout_oobb_version_5) supplies the underlying design system.','',ORIGIN,'',NOTICE,'',
          '[Browse the two designs](navigation_oobb/) · [Build and maintenance](WIRE_BUILD.md)','','## Assembly','',
          'Choose a size for the illustrated steps and print files.','',
          '| Preview | Design | Assembly viewer | Booklet |','| --- | --- | --- | --- |',*table]
    write_section(ROOT/'README.md','\n'.join(root))
    sys.path.insert(0,str(ROOT/'components/print_profiles'))
    from print_project_readmes import update_print_links
    indexes=[folder/'plates.yaml' for folder,_ in rows if (folder/'plates.yaml').is_file()]
    if (ROOT/'output/main/plates.yaml').is_file():indexes.append(ROOT/'output/main/plates.yaml')
    update_print_links(ROOT,indexes)
    print(f'Published documentation and navigation for {len(rows)} designs',flush=True)

if __name__=='__main__':main()
