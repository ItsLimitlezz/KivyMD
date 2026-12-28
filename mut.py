# versions of the webp loader with one part undone
import os, shutil
S=open('v/webp/img_imageio.pyx').read()
M={
 'w1-no-profile': ("data[start + 14:start + 20] + profile + data","data[start + 14:start + 20] + data"),
 'w2-never-blend': ("blend = not flags & 2","blend = False"),
 'w3-always-blend': ("blend = not flags & 2","blend = True"),
 'w4-no-clear': ("            if flags & 1:\n","            if False:\n"),
 'w5-no-bounds': ("if x + width > canvas_width or y + height > canvas_height:","if False:"),
 'w6-no-place': ("corner = canvas + y * stride + x * 4","corner = canvas"),
 'w7-no-alpha-flag': ("data[20] & 0x30","data[20] & 0x20"),
 'w8-no-padding': ("        start = end + size % 2\n","        start = end\n"),
 'w9-incomplete': ("        if end > len(data):\n            break\n",""),
}
for n,(a,b) in M.items():
    assert S.count(a)==1,(n,S.count(a)); d='v/'+n; os.makedirs(d,exist_ok=True)
    for f in ('img_imageio_implem.h','img_imageio_implem.mm','setup.py'): shutil.copy('v/webp/'+f,d)
    open(d+'/img_imageio.pyx','w').write(S.replace(a,b))
print(len(M),'versions')
