"""Export only selected StaticMeshActors and instance transforms from UE Editor.

Use on assets whose export and redistribution rights you have established.
OBJ vertices retain the UE exporter-native local convention; verify axes first.
"""
import hashlib
import json
from pathlib import Path
import unreal


def export(output_directory):
    root=Path(output_directory)
    if root.exists():
        raise FileExistsError("Use a NEW output directory")
    actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_selected_level_actors()
    if not actors:
        raise ValueError("Select the actors to export in the editor")
    root.mkdir(parents=True,exist_ok=False)
    assets={};instances=[]
    for actor in actors:
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh=component.get_editor_property("static_mesh")
            if mesh is None:
                continue
            key=mesh.get_path_name()
            if key not in assets:
                filename="mesh_%04d.obj"%len(assets)
                task=unreal.AssetExportTask()
                task.object=mesh;task.filename=str(root/filename)
                task.automated=True;task.prompt=False;task.replace_identical=False
                task.exporter=unreal.StaticMeshExporterOBJ()
                if not unreal.Exporter.run_asset_export_task(task) or not (root/filename).is_file():
                    raise RuntimeError("Mesh export failed")
                assets[key]={"file":filename,"sha256":hashlib.sha256((root/filename).read_bytes()).hexdigest()}
            if isinstance(component,unreal.InstancedStaticMeshComponent):
                transforms=[component.get_instance_transform(i,world_space=True) for i in range(component.get_instance_count())]
            else:
                transforms=[component.get_world_transform()]
            for index,t in enumerate(transforms):
                instances.append({"instance_id":len(instances)+1,"actor_name":actor.get_name(),
                                  "actor_label":actor.get_actor_label(),"component_name":component.get_name(),
                                  "component_instance_index":index,"mesh_asset":key,
                                  "world_translation_ue_cm":[t.translation.x,t.translation.y,t.translation.z],
                                  "world_rotation_xyzw":[t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w],
                                  "world_scale":[t.scale3d.x,t.scale3d.y,t.scale3d.z],
                                  "actor_tags":[str(v) for v in actor.tags],
                                  "semantic_class":None})
    if not instances:
        raise ValueError("Selected actors have no exportable static mesh instances")
    result={"schema_version":1,"assets":assets,"instances":instances,
            "instance_id_scope":"this export only; not automatically the simulator segmentation ID",
            "mesh_coordinates":"UE OBJ exporter-native local axes/units; validate before applying world transforms",
            "transform_coordinates":"UE world centimetres, left handed; simulator origin not inferred",
            "semantic_labels":"unassigned; actor names do not establish semantic truth"}
    (root/"mesh_instances.json").write_text(json.dumps(result,indent=2)+"\n")
    unreal.log("Selected mesh export complete: "+str(len(instances))+" instances")
    return result
