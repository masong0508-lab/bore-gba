"""Service pads must identify themselves without oversized, overlapping text signs."""
import iso_art as iso
from m21_art import scene_image,SERVICES

def test():
    labels=[];old=iso.sign
    def collect(d,x,y,text,dy=-22):
        labels.append(text);return old(d,x,y,text,dy)
    iso.sign=collect
    try:
        for view in range(4):
            labels.clear();im=scene_image(1,view,3)
            assert not set(labels)&{s[2] for s in SERVICES}, 'venue labels overlap adjacent scene text'
            from m21_art import SERVICE_ICONS
            prev=iso.VIEW;iso.VIEW=view
            try:
                for x,y,name,_ in SERVICES:
                    a,b=iso.project(x,y)
                    for j,row in enumerate(SERVICE_ICONS[name]):
                        for i,ch in enumerate(row):
                            if ch=='#':assert im.getpixel((a+i-3,b+j-2))==7,(view,name,i,j)
            finally:iso.VIEW=prev
    finally:iso.sign=old
    return dict(scene_views=4,service_icons=3,checked_icon_views=12)
if __name__=='__main__':print(test())
