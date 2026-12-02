"""Publish complete three-piece wire-shortener print projects."""
import argparse
from pathlib import Path
import sys
import trimesh,yaml
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'components/print_profiles'))
from project_summary import SummaryPlate
from print_projects import publish_print_projects,slice_print_projects
from print_project_readmes import update_print_links


def records():
    for path in sorted((ROOT/'parts').glob('*/working.yaml')):
        data=yaml.safe_load(path.read_bytes())
        if (data.get('oobb_details') or {}).get('oobb_type')=='shortener_inline':yield path.parent,data


def pieces_for(folder):
    source=folder/'3dpr.stl';mesh=trimesh.load_mesh(source)
    pieces=sorted(mesh.split(),key=lambda item:item.centroid[0])
    if len(pieces)!=3 or not all(piece.is_volume for piece in pieces):raise ValueError(f'Expected insert, base and cover: {source}')
    return [('Winding insert',pieces[0]),('Base',pieces[1]),('Cover',pieces[2])]


def main(**kwargs):
    part_filter=kwargs.get('filter','');plates=[]
    for folder,data in records():
        if part_filter not in folder.name:continue
        d=data['oobb_details'];name=f"Wire shortener · {d['width']} × {d['height']} · {d['depth']} mm"
        plates.append(SummaryPlate(part_id=folder.name,name=name,pieces=pieces_for(folder),filaments=[1,2,2],
            source_stls=[(folder/'3dpr.stl').relative_to(ROOT).as_posix()],
            notes='Print the insert in black and the base and cover in teal.'))
    if not plates:raise ValueError('No matching wire shorteners')
    indexes=publish_print_projects(plates=plates,repo_root=ROOT,title='OOBB wire shorteners',
        template=ROOT/'source_file/print_profiles/default.3mf',full_catalogue=not part_filter)
    if kwargs.get('slice_profiles',False):slice_print_projects(indexes)
    update_print_links(ROOT,indexes)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--filter',default='');p.add_argument('--slice',action='store_true',dest='slice_profiles');main(**vars(p.parse_args()))
