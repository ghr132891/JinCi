"""Read the separate organs in the archived Zesui pond meshes."""

def pieces(mesh):
    # The authoring script emits one contiguous strip or ring set per organ.
    last=-1
    first=0
    for face in mesh.polygons:
        if min(face.vertices)>last:
            if last>=0: yield start,last+1-start,first,slot
            start=last+1
            first=face.index
            slot=face.material_index
        assert face.material_index==slot
        last=max(last,max(face.vertices))
    yield start,last+1-start,first,slot
    assert last+1==len(mesh.vertices)
