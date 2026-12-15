"""Self-authored analytic box fixture. This is NOT an Unreal Engine rendering."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

from .capture import sha256,write_json
from .geometry import camera_to_world_cv,intrinsics,quaternion_from_rpy

BOXES = [
    {"instance_id":1,"name":"box_a","semantic":"box","center_ned_m":[0,-3,-3],"size_m":[5,4,6]},
    {"instance_id":2,"name":"box_b","semantic":"box","center_ned_m":[4,4,-2],"size_m":[4,4,4]},
    {"instance_id":3,"name":"ground","semantic":"ground","center_ned_m":[0,0,0.25],"size_m":[50,50,0.5]}
]


def export_boxes(path,boxes):
    lines=["# Analytic boxes authored for this toolkit; world NED metres"]
    faces=[(1,4,3,2),(5,6,7,8),(1,2,6,5),(2,3,7,6),(3,4,8,7),(4,1,5,8)]
    corners=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
    for n,box in enumerate(boxes):
        lines.append("o "+box["name"])
        vertices=np.array(box["center_ned_m"])+corners*np.array(box["size_m"])/2
        lines.extend("v "+" ".join(f"{x:.8g}" for x in p) for p in vertices)
        lines.extend("f "+" ".join(str(i+8*n) for i in f) for f in faces)
    Path(path).write_text("\n".join(lines)+"\n")


def fixture(output):
    root=Path(output)
    root.mkdir(parents=True,exist_ok=False)
    export_boxes(root/"scene.obj",BOXES)
    write_json(root/"instances.json",{"source":"self_authored_analytic_geometry","world_frame":"simulator_ned_m","instances":BOXES})
    rows=[]
    poses=[("ground_000","ground",[-12,0,-1.7],[0,0,0]),
           ("uav_000","uav",[-15,-12,-18],[0,-40,38.66]),
           ("overhead_000","overhead",[0,0,-35],[0,-90,0])]
    w,h=160,120; K=intrinsics(w,h,70)
    u,v=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5)
    cv=np.stack([(u-K[0,2])/K[0,0],(v-K[1,2])/K[1,1],np.ones_like(u)],axis=-1)
    colors=np.array([[170,205,230],[200,105,65],[90,155,175],[130,145,120]],dtype=np.uint8)
    for name,kind,p,rpy in poses:
        q=quaternion_from_rpy(*rpy);T=camera_to_world_cv(p,q);rays=cv@T[:3,:3].T
        depth=np.full((h,w),np.inf);labels=np.zeros((h,w),np.uint16)
        for box in BOXES:
            lo=np.array(box["center_ned_m"])-np.array(box["size_m"])/2
            hi=np.array(box["center_ned_m"])+np.array(box["size_m"])/2
            near=np.full_like(rays,-np.inf);far=np.full_like(rays,np.inf)
            parallel=np.abs(rays)<1e-12
            outside=parallel&((np.array(p)<lo)|(np.array(p)>hi))
            with np.errstate(divide="ignore",invalid="ignore"):
                a=(lo-p)/rays;b=(hi-p)/rays
            near[~parallel]=np.minimum(a,b)[~parallel];far[~parallel]=np.maximum(a,b)[~parallel]
            enter=near.max(-1);leave=far.min(-1);t=np.where(enter>0,enter,leave)
            hit=(leave>=np.maximum(enter,0))&(t>0)&~outside.any(-1)&(t<depth)
            depth[hit]=t[hit];labels[hit]=box["instance_id"]
        valid=np.isfinite(depth);depth=np.where(valid,depth,0).astype(np.float32)
        folder=root/name;folder.mkdir()
        Image.fromarray(colors[labels]).save(folder/"rgb.png")
        Image.fromarray(labels).save(folder/"instance_ids.png")
        np.save(folder/"depth_z_m.npy",depth);np.save(folder/"depth_valid.npy",valid)
        files={"rgb":"rgb.png","depth":"depth_z_m.npy","depth_valid":"depth_valid.npy","instance_ids":"instance_ids.png"}
        meta={"schema_version":1,"id":name,"kind":kind,"width":w,"height":h,"hfov_deg":70,
              "K":K.tolist(),"pixel_center_offset":.5,"camera_to_world_cv":T.tolist(),
              "world_frame":"simulator_ned_m","camera_axes":"right_down_forward","depth_convention":"camera_z_metres; zero invalid; use depth_valid",
              "files":files,"sha256":{k:sha256(folder/v) for k,v in files.items()},"source":"analytic_fixture_not_ue"}
        write_json(folder/"metadata.json",meta);rows.append({"id":name,"metadata":name+"/metadata.json"})
    write_json(root/"manifest.json",{"schema_version":1,"status":"complete","source":"analytic_fixture_not_ue","views":rows,"mesh":"scene.obj","instances":"instances.json"})
    return root
