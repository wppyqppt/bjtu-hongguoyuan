"""Verify the release project in Blender, without saving changes."""
from pathlib import Path
import bpy, csv, hashlib
root=Path(bpy.data.filepath).resolve().parent
d=bpy.data
assert not d.libraries
assert not d.movieclips
assert not any(o.get('assets_reference') or o.get('本地参考模型') or o.name.startswith('外壳 · ') for o in d.objects)
assert sum('osm_way' in o for o in d.objects)==71
with (root/'制作/sources/贴图核验.csv').open(encoding='utf-8-sig') as fp:
    approved={r['image']:r['md5'] for r in csv.DictReader(fp)}
assert len(approved)==len(d.images)==42
for image in d.images:
    assert image.packed_file and hashlib.md5(image.packed_file.data).hexdigest()==approved[image.name],image.name
assert len(d.fonts)==2
assert d.fonts['秋园题字'].packed_file.data==(root/'制作/sources/arch/MaShanZheng-Regular.ttf').read_bytes()
for name in bpy.utils.blend_paths(absolute=True,packed=False):
    if name:
        path=Path(name).resolve()
        assert path.is_file() and path.is_relative_to(root),name
with (root/'素材/摄影与剪辑.csv').open(encoding='utf-8-sig') as fp:
    rows=list(csv.reader(fp))[1:]
for sc,kind in [(d.scenes[1],'IMAGE'),(d.scenes[2],'SCENE')]:
    assert sc.frame_end==2160 and sc.render.fps==24
    strips=sc.sequence_editor.strips_all
    assert sum(x.type=='SOUND' for x in strips)==3
    assert all(x.type in (kind,'SOUND','TEXT') for x in strips)
    pictures=sorted((x for x in strips if x.type==kind),key=lambda x:x.frame_final_start)
    assert len(pictures)==len(rows)==29
    for x,(name,start,a,b,plate) in zip(pictures,rows):
        assert x.frame_final_start==int(a)
        if kind=='SCENE':
            assert x.frame_offset_start==int(start)-1 and x.frame_final_end==int(b)+1
        else:
            assert x.elements[0].filename==plate+'.png'
with (root/'制作/sources/VSCO.csv').open() as fp:
    samples=list(csv.DictReader(fp))
assert len(samples)==118
for sample in samples:
    data=(root/'制作'/sample['file']).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==sample['git_blob_sha1']
print('PASS: 71 OSM buildings, 42 packed images, 118 samples, 29 stills, 29 scene strips, 3 sound stems.')
