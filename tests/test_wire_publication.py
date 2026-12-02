"""Check the printable three-piece wire-shortener inventory."""
import unittest
from working_3mf import records,pieces_for
from working_assembly import prepare

class WirePublicationTests(unittest.TestCase):
    def test_each_design_has_three_closed_printed_pieces(self):
        rows=list(records());self.assertEqual(len(rows),2)
        for folder,_ in rows:
            pieces=pieces_for(folder)
            self.assertEqual([name for name,_ in pieces],['Winding insert','Base','Cover'])
            self.assertTrue(all(mesh.is_volume for _,mesh in pieces))
    def test_guides_include_fasteners_and_keep_the_insert_accessible(self):
        jobs,books=prepare()
        for folder,_,data in books:
            self.assertEqual(data['physical_item_count'],15)
            self.assertEqual([step['loose_parts'] for step in data['steps']],[{'base':1,'nut':6},{'insert':1,'insert_screw':2},{'cover':1},{'cover_screw':4}])
            self.assertEqual(data['parts']['insert_screw']['id'],'hardware_screw_countersunk_hex_head_black_m3_diameter_25_mm_length')
            expected=25 if '3 × 5' in data['configuration_title'] else 35
            self.assertIn(f'{expected}_mm_length',data['parts']['cover_screw']['id'])
            step2=next(job for job in jobs if folder.name in job['target'] and job['target'].endswith('step_02.png'))
            screws2=[item for item in step2['objects'] if item[0].endswith('insert_screw.stl')]
            self.assertEqual({(item[2][0],item[2][1]) for item in screws2},{(0,-15),(0,15)})
            self.assertTrue(all(item[2][2]+25 > expected+5+14 for item in screws2))
            step4=next(job for job in jobs if folder.name in job['target'] and job['target'].endswith('step_04.png'))
            screws=[item for item in step4['objects'] if item[0].endswith('cover_screw.stl')]
            offset=30 if expected==25 else 52.5
            self.assertEqual({(item[2][0],item[2][1]) for item in screws},{(x,y) for x in (-7.5,7.5) for y in (-offset,offset)})
