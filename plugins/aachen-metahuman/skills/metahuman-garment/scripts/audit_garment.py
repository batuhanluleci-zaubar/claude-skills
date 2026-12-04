"""Read-only Blender garment rig audit. Call audit_garment(mesh_name, rig_name)."""
import math


def audit_garment(mesh_name, rig_name, tolerance=0.001):
    import bpy

    mesh = bpy.data.objects.get(mesh_name)
    rig = bpy.data.objects.get(rig_name)
    if mesh is None or mesh.type != 'MESH':
        raise ValueError('Expected an existing mesh: ' + mesh_name)
    if rig is None or rig.type != 'ARMATURE':
        raise ValueError('Expected an existing armature: ' + rig_name)
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError('Tolerance must be finite and positive')
    deform = {b.name for b in rig.data.bones if b.use_deform}
    groups = {g.index: g.name for g in mesh.vertex_groups}
    unweighted = nonnormalized = invalid = max_influences = 0
    for vertex in mesh.data.vertices:
        weights = [g.weight for g in vertex.groups
                   if groups.get(g.group) in deform]
        if any(not math.isfinite(w) or w < 0 for w in weights):
            invalid += 1
            continue
        total = sum(weights)
        unweighted += total <= tolerance
        nonnormalized += abs(total - 1.0) > tolerance
        max_influences = max(max_influences, sum(w > 0 for w in weights))
    modifiers = [m for m in mesh.modifiers if m.type == 'ARMATURE']
    rig_ok = (len(modifiers) == 1 and modifiers[0].object == rig
              and modifiers[0].show_viewport and modifiers[0].show_render
              and modifiers[0].use_vertex_groups)
    empty_slots = sum(slot.material is None for slot in mesh.material_slots)
    checks = {
        'nonempty_mesh': bool(mesh.data.vertices and mesh.data.polygons),
        'single_active_target_armature': bool(rig_ok),
        'all_vertices_weighted': unweighted == 0,
        'normalized_deform_weights': nonnormalized == 0 and invalid == 0,
        'uv_present': bool(mesh.data.uv_layers),
        'materials_present': len(mesh.material_slots) > 0 and empty_slots == 0,
    }
    return {
        'mesh': mesh_name, 'armature': rig_name,
        'checks': checks, 'structural_pass': all(checks.values()),
        'vertices': len(mesh.data.vertices), 'polygons': len(mesh.data.polygons),
        'unweighted_vertices': unweighted,
        'nonnormalized_vertices': nonnormalized, 'invalid_weight_vertices': invalid,
        'max_deform_influences': max_influences,
        'dimensions_blender_units': list(mesh.dimensions),
        'scene_scale_length': bpy.context.scene.unit_settings.scale_length,
        'unverified': ['reference_fidelity', 'target_body_fit', 'bone_hierarchy_in_UE',
                       'animated_deformation', 'Chaos_Cloth', 'delivery_render'],
    }
