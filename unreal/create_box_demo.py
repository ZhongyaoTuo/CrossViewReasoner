"""Run explicitly in the UE Editor Python console in a disposable empty level.

Creates three boxes, lighting and a PlayerStart. Does not save or replace a map.
The OBJ output is independently authored analytic box geometry, not engine assets.
"""
import json
from pathlib import Path
import unreal


def create(output_directory):
    root=Path(output_directory)
    if root.exists():
        raise FileExistsError("Use a NEW output directory")
    subsystem=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors=subsystem.get_all_level_actors()
    if any(a.get_actor_label().startswith("UMC_") for a in actors):
        raise RuntimeError("Demo actors already exist; use a separate empty level")
    if any(isinstance(a,unreal.StaticMeshActor) for a in actors):
        raise RuntimeError("Create this demo in an empty scratch level")
    mesh=unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
    if mesh is None:
        raise RuntimeError("Engine basic cube asset is unavailable")
    root.mkdir(parents=True,exist_ok=False)
    specs=[("UMC_box_a",201,[0,-300,300],[500,400,600],"box"),
           ("UMC_box_b",202,[400,400,200],[400,400,400],"box"),
           ("UMC_ground",203,[0,0,-25],[5000,5000,50],"ground")]
    records=[]
    for name,label,center,size,semantic in specs:
        actor=subsystem.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*center))
        actor.set_actor_label(name)
        actor.static_mesh_component.set_static_mesh(mesh)
        actor.set_actor_scale3d(unreal.Vector(*(v/100 for v in size)))
        actor.tags=[unreal.Name("UMC_instance_"+str(label)),unreal.Name("UMC_class_"+semantic)]
        origin,extent=actor.get_actor_bounds(False)
        actual=[2*extent.x,2*extent.y,2*extent.z]
        if max(abs(a-b) for a,b in zip(actual,size))>0.1:
            raise RuntimeError("Engine cube bounds disagree with authored geometry")
        records.append({"object_name":actor.get_name(),"actor_label":name,"instance_id":label,
                        "semantic":semantic,"center_ue_cm":center,"size_cm":size})
    sun=subsystem.spawn_actor_from_class(unreal.DirectionalLight,unreal.Vector(0,0,1500))
    sun.set_actor_label("UMC_sun")
    sun.set_actor_rotation(unreal.Rotator(pitch=-50,yaw=30,roll=0),False)
    sun.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.light_component.set_editor_property("intensity",8.0)
    sky=subsystem.spawn_actor_from_class(unreal.SkyLight,unreal.Vector(0,0,1500))
    sky.set_actor_label("UMC_sky")
    sky.light_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sky.light_component.set_editor_property("real_time_capture",True)
    atmosphere=subsystem.spawn_actor_from_class(unreal.SkyAtmosphere,unreal.Vector(0,0,0))
    atmosphere.set_actor_label("UMC_atmosphere")
    start=subsystem.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(0,0,150))
    start.set_actor_label("UMC_start")
    # This start location is a proposal. Record the ACTUAL simulator origin separately.
    corners=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
    faces=[(1,4,3,2),(5,6,7,8),(1,2,6,5),(2,3,7,6),(3,4,8,7),(4,1,5,8)]
    lines=["# Self-authored analytic boxes; UE world axes in centimetres"]
    for n,record in enumerate(records):
        lines.append("o "+record["actor_label"])
        for corner in corners:
            vertex=[record["center_ue_cm"][i]+corner[i]*record["size_cm"][i]/2 for i in range(3)]
            lines.append("v "+" ".join(map(str,vertex)))
        for face in faces:
            lines.append("f "+" ".join(str(index+8*n) for index in face))
    (root/"authored_boxes_ue_cm.obj").write_text("\n".join(lines)+"\n")
    data={"source":"self_authored_boxes","mesh":"authored_boxes_ue_cm.obj","mesh_frame":"ue_world_cm",
          "instances":records,"simulator_origin_ue_cm":None,
          "origin_note":"Measure the running simulator origin before aligning this mesh with captured poses",
          "segmentation_objects":[{k:r[k] for k in ("object_name","instance_id","semantic")} for r in records]}
    (root/"instances.json").write_text(json.dumps(data,indent=2)+"\n")
    unreal.log("Created box demo. Save this scratch level separately, configure the simulator, and verify its origin.")
    return data
