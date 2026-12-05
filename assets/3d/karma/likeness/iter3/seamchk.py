import numpy as np,ortho,seam,sys
from PIL import Image
im,_,_=ortho.render('front',None,textured=True);_,pid,_=ortho.render('front')
print(sys.argv[1],seam.seam_strength(im,pid))
