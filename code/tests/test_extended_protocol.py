import json
import unittest
from pathlib import Path
import numpy as np
import torch
from models import LinkPredictor, operators
from study_data import retained_training
from experiment import fit


class ExtendedProtocolTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((Path(__file__).parents[1]/'configs/baseline.json').read_text())

    def test_union_channels_add_to_symmetrized_operator(self):
        a = torch.tensor([[0.,1,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,0]])
        incoming, outgoing = operators(a, 'DirUnion')
        torch.testing.assert_close(incoming+outgoing, operators(a, 'Sym')[0])
        for mode in ['Sym','Dir','DirUnion']:
            dense=operators(a,mode);sparse=operators(a,mode,True)
            x=torch.randn(4,6)
            for d,s in zip(dense,sparse):torch.testing.assert_close(d@x,s@x)

    def test_tied_union_encoder_equals_symmetrized_encoder(self):
        sym=LinkPredictor(self.config,'Sym');directed=LinkPredictor(self.config,'DirUnion')
        for s,d in zip(sym.layers,directed.layers):
            d.self_map.load_state_dict(s.self_map.state_dict())
            for branch in d.neighbor_maps:branch.load_state_dict(s.neighbor_maps[0].state_dict())
        directed.decoder.load_state_dict(sym.decoder.state_dict())
        a=(torch.rand(9,9)>.7).float();a.fill_diagonal_(0)
        x=torch.randn(9,6);pairs=torch.tensor([[0,1],[1,0],[4,7]])
        torch.testing.assert_close(sym(x,operators(a,'Sym'),pairs),directed(x,operators(a,'DirUnion'),pairs))

    def test_learning_curve_keeps_test_and_validation_fixed(self):
        small=retained_training(self.config,0,1,.25)
        large=retained_training(self.config,0,1,.5)
        for split in ['validation','test']:
            for a,b in zip(small.samples[split],large.samples[split]):np.testing.assert_array_equal(a,b)
        self.assertTrue(np.all((small.pair_split!=0)|(large.pair_split==0)))
        self.assertLess(small.samples['train'][1].sum(),large.samples['train'][1].sum())

    def test_short_fit_reports_held_out_orientation(self):
        torch.set_num_threads(1)
        c=dict(self.config,max_epochs=2,patience=2,evaluate_direction=True,sparse_operators=True)
        d=retained_training(c,0,1,.25)
        result,history=fit(c,d,0,'DirUnion')
        self.assertGreater(result['direction_n'],0)
        self.assertTrue(0<=result['direction_accuracy']<=1)
        self.assertEqual(len(history),2)


if __name__=='__main__':unittest.main()
