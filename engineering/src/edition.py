"""Select the primary edition, avoiding historical snapshots when older projects
are intentionally kept next to the current file. Historical snapshots are excluded
from the distribution and from all plate and mass calculations."""
from pathlib import Path
SHORT='UnseenHand_SO101x102_PETG_X1C_04_v02.3mf'
PRIMARY='UnseenHand_SO101x102_PETG_X1C_04_v02H.3mf'
def current(folder):
 archives=[p for p in Path(folder).glob('*.3mf') if p.name!=SHORT]
 if len(archives)!=1:raise ValueError('Expected one released project in '+str(folder)+', got '+repr([p.name for p in archives]))
 return archives[0]
