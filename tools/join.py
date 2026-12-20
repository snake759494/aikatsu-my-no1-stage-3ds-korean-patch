import sys;from PIL import Image
import os
I=[Image.open(f'_view/{n}.png').convert('RGB') for n in sys.argv[1:] if os.path.exists(f'_view/{n}.png')]
S=Image.new('RGB',(sum(i.width for i in I)+6*len(I),max(i.height for i in I)));x=0
for i in I:S.paste(i,(x,0));x+=i.width+6
S.save('_view/J.png')
