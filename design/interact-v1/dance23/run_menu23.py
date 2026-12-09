import validate23
from pathlib import Path
v=validate23.v
r=v.run('menu23',23,script=v.P/'render_menu23.gd',render=True,out=v.P/'dance23_menu.png')
print(r)
