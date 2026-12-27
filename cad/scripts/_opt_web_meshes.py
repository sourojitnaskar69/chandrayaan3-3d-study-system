import json, os, FreeCAD
doc = FreeCAD.openDocument(r'I:\Vikram_Pragyan_3D_Study_System\cad\freecad\Chandrayaan3_Final.FCStd')
meta_p = r'I:\Vikram_Pragyan_3D_Study_System\cad\freecad\final_manifest.json'
meta = json.load(open(meta_p, encoding='utf-8'))
out_dir = r'I:\Vikram_Pragyan_3D_Study_System\cad\web_meshes'
os.makedirs(out_dir, exist_ok=True)
tot = 0
for item in meta['parts']:
    o = doc.getObject(item['id'])
    if o is None: continue
    t = item['triangles']
    d = 85.0 if t > 25000 else (55.0 if t > 12000 else (35.0 if t > 5000 else 18.0))
    verts, tris = o.Shape.tessellate(d)
    # Angular tolerance via coarser deflection if still huge
    if len(tris) > 6500:
        verts, tris = o.Shape.tessellate(d * 2.2)
    fp = os.path.join(out_dir, item['id'] + '.json')
    json.dump({'v':[[round(v.x,1),round(v.y,1),round(v.z,1)] for v in verts],
               'f':[[int(a),int(b),int(c)] for a,b,c in tris]}, open(fp,'w'), separators=(',',':'))
    item['web_mesh_json'] = fp
    item['web_triangles'] = len(tris)
    tot += len(tris)
meta['web_total_triangles'] = tot
json.dump(meta, open(meta_p,'w',encoding='utf-8'), indent=2)
print('WEB_OPTIMIZED_TRIS:', tot)
