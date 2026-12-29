import numpy as np
try:
    import OpenEXR
    def le(f):
        with OpenEXR.File(f) as a:
            c=a.channels();k=[x for x in c if x in('RGB','RGBA')];return np.asarray(c[k[0]].pixels)[...,:3].astype('f4')
except ImportError:
    import bpy
    def le(f):
        im=bpy.data.images.load(f if f[0]=='/' else __import__('os').path.abspath(f));w,h=im.size;a=np.empty(w*h*4,'f4');im.colorspace_settings.name='Non-Color';im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(h,w,4)[::-1,:,:3].copy()
