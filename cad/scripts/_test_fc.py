import FreeCAD, Part, Import
doc = FreeCAD.newDocument('test')
b = Part.makeBox(100, 100, 100)
h = Part.makeCylinder(25, 120)
s = b.cut(h)
obj = doc.addObject('Part::Feature', 'TestBlock')
obj.Shape = s
doc.recompute()
print('FC_OK:', FreeCAD.Version(), 'valid:', s.isValid(), 'vol:', round(s.Volume, 1))
verts, tris = s.tessellate(1.0)
print('TESS_OK:', len(verts), 'verts', len(tris), 'tris')
