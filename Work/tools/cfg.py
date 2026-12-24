"""Addresses for Memories Ringing On (MAIN.EXE loads at 80038000, scene overlays at 800d4000)."""
import os,glob
H=os.path.dirname(os.path.abspath(__file__));W=os.path.dirname(H);R=os.path.dirname(W);X=W+'/x1'
EXE='MAIN.EXE';EB=0x80038000;OB=0x800d4000;GP=None
LINE,CHOICE,CHOICE_LAST,WAIT,VOICE=0x80042bd0,0x80044bdc,0x80045048,0x80042c2c,0x800440d8
NAME='主人公'
MD5={1:'f4d16398f9a1f1f4f7d1df2bf853c7a5',2:'3fd018f8611cb34e4a3ab703bb33a1f6'}
def overlays(): return sorted((f for f in glob.glob(X+'/BIN*/*.BIN') if not f.endswith('SYNTH.BIN')),key=os.path.basename)
