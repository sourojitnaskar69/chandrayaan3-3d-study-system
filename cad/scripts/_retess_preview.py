import json, os, FreeCAD
doc = FreeCAD.openDocument(r'I:\Vikram_Pragyan_3D_Study_System\cad\freecad\Chandrayaan3_Stage2_Core.FCStd')
meta_p = r'I:\Vikram_Pragyan_3D_Study_System\cad\freecad\stage2_manifest.json'
meta = json.load(open(meta_p, encoding='utf-8'))
tot = 0
for item in meta['parts']:
    o = doc.getObject(item['id'])
    if o is None: continue
    d = 28.0 if item['triangles'] > 20000 else (18.0 if item['triangles'] > 8000 else 10.0)
    verts, tris = o.Shape.tessellate(d)
    # Also try angular coarser for huge curved pipes via deflection=35 if still huge
    if len(tris) > 12000:
        verts, tris = o.Shape.tessellate(45.0)
    out = os.path.join(r'I:\Vikram_Pragyan_3D_Study_System\cad\stage2_meshes', item['id'] + '.preview.json')
    json.dump({'v':[[round(v.x,1),round(v.y,1),round(v.z,1)] for v in verts], 'f':[[int(a),int(b),int(c)] for a,b,c in tris]}, open(out,'w'), separators=(',',':'))
    item['preview_json'] = out
    tot += len(tris)
json.dump(meta, open(meta_p,'w',encoding='utf-8'), indent=2)
print('PREVIEW_TRIS_TOTAL:', tot)
