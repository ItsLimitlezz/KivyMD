# versions of the webp loader (v/one: each frame as an animation of its own) with one part undone
import os, shutil
S=open('v/one/img_imageio.pyx').read()
M={
 'o1-no-header': ("                header = data[30:start]\n","                header = b'ANIM\\x06' + bytes(9)\n"),
 'o2-never-blend': ("blend = not flags & 2","blend = False"),
 'o3-always-blend': ("blend = not flags & 2","blend = True"),
 'o4-no-clear': ("            if flags & 1:\n","            if False:\n"),
 'o5-no-bounds': ("if x + width > canvas_width or y + height > canvas_height:","if False:"),
 'o6-no-place': ("corner = canvas + y * stride + x * 4","corner = canvas"),
 'o7-old-place': ("data[start:start + 8], bytes(6), data[start + 14:end]","data[start:end]"),
 'o8-no-padding': ("end = start + 8 + size + size % 2","end = start + 8 + size"),
 'o9-incomplete': ("        if end > len(data):\n            return\n","        if start + 8 > len(data):\n            return\n"),
 'o10-old-size': ("b'WEBP', data[12:24], frame_size, header,","b'WEBP', data[12:30], header,"),
}
for n,(a,b) in M.items():
    assert S.count(a)==1,(n,S.count(a)); d='v/'+n; os.makedirs(d,exist_ok=True)
    for f in ('img_imageio_implem.h','img_imageio_implem.mm','setup.py'): shutil.copy('v/one/'+f,d)
    open(d+'/img_imageio.pyx','w').write(S.replace(a,b))
print(len(M),'versions')
