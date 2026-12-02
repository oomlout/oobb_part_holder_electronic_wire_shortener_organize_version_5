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
    def test_guides_cover_the_three_printed_components(self):
        _,books=prepare()
        for _,_,data in books:
            self.assertEqual(data['physical_item_count'],3)
            self.assertEqual([list(step['loose_parts']) for step in data['steps']],[['base'],['insert'],['cover']])
