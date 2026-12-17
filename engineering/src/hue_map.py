"""Material boundaries by engineering part ID. ID numbers follow the mounting group."""
import json
from pathlib import Path
choice=json.loads(Path(__file__).with_name('selection.json').read_text('utf-8'))
def ink(k,kind):
 assert k[0] in 'FL' and k[1:3].isdigit()
 n=int(k[1:3])
 lid=n in (3,4,5,13,22,23,24,25,32,33,34,35,41,42,43,52)
 # F62L and F62R always belong to the same colour. Caps track the casting
 # unless the design explicitly highlights the protected cable chase.
 base=n<=10 or n==13
 end=n>=50
 leaf=n in (20,22,23,24,25,30,32,33,34,35,51,62)
 band=n in (11,31,40,41,42,43,60,62)
 far={'A':n>=30,'B':not base,'C':end,
   'D':not (base or end),
   'E':base or end,
   'F':not base and n<30 or end,
   'G':leaf,
   'H':band if k[0]=='L' else (band and n!=60),
   'I':n<30,
   'J':lid or n in (51,62),
   'K':not leaf,
   'L':(not base and n<30) or (n>=31 and n not in (32,33,34,35,51,62)),
   'M':(n in (11,31,40,41,42,43,50,52,60) if k[0]=='F' else n in (11,31,40,42,43,50))
  }[kind]
 return ('LP','LG')[far] if k[0]=='L' else ('FO','FR')[far]
def factory(k):return ink(k,choice[k[0]])
