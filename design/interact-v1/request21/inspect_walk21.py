from pathlib import Path
import struct
from run20 import INSTALL
with (INSTALL/'DesktopFriends.pck').open('rb') as f:
 h=f.read(128);base,directory=struct.unpack_from('<QQ',h,24);f.seek(directory);entries=[]
 for _ in range(struct.unpack('<I',f.read(4))[0]):
  n=struct.unpack('<I',f.read(4))[0];name=f.read(n).rstrip(b'\0').decode();off,size,digest,flags=struct.unpack('<QQ16sI',f.read(36));entries.append((name,off,size))
 for name,off,size in entries:
  if name=='scripts/smooth_species_motion.gd':f.seek(base+off);print(f.read(size).decode())
