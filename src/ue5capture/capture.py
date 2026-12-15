"""Explicit, sequential capture through a HERCULES/AirSim compatible client."""
import hashlib
import importlib
import io
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image

from .config import validate_config
from .geometry import (camera_to_world_cv, intrinsics, pose_error,
                       quaternion_from_rpy, quaternion_product,
                       rotation_from_quaternion, vectors_from_pose)


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            digest.update(block)
    return digest.hexdigest()


def response_pose(response):
    p, q = response.camera_position, response.camera_orientation
    return [p.x_val,p.y_val,p.z_val], [q.x_val,q.y_val,q.z_val,q.w_val]


def api_pose(api, position, quaternion):
    return api.Pose(api.Vector3r(*map(float,position)), api.Quaternionr(*map(float,quaternion)))


def png_from_response(response):
    if response.width <= 0 or response.height <= 0:
        raise RuntimeError("Simulator returned an empty image")
    image = Image.open(io.BytesIO(bytes(response.image_data_uint8))).convert("RGB")
    image.load()
    if image.size != (response.width, response.height):
        raise RuntimeError("PNG size disagrees with response metadata")
    return image


def check_simulator_settings(client, initial_fov, segmentation):
    settings=json.loads(client.getSettingsString())
    if settings.get("SimMode")!="ComputerVision":
        raise ValueError("This release requires an explicit ComputerVision simulator session")
    def walk(value):
        if isinstance(value,dict):
            if "ProjectionMode" in value and str(value["ProjectionMode"]).lower()!="perspective":
                raise ValueError("Orthographic/custom projections are not supported")
            if isinstance(value.get("Gimbal"),dict) and float(value["Gimbal"].get("Stabilization",0))!=0:
                raise ValueError("Camera gimbal stabilization must be disabled")
            if value.get("ImageType") in {-1,0,1,5}:
                if "FOV_Degrees" in value and abs(float(value["FOV_Degrees"])-initial_fov)>0.01:
                    raise ValueError("Initial capture-channel FOV settings must match the camera readback")
                if value.get("Width",256)<value.get("Height",144):
                    raise ValueError("Portrait capture is not supported in this release")
            for child in value.values():walk(child)
        elif isinstance(value,list):
            for child in value:walk(child)
    walk(settings)
    if segmentation and settings.get("Segmentation",{}).get("MeshNamingMethod")!="OwnerName":
        raise ValueError("Explicit segmentation assignment requires Segmentation.MeshNamingMethod=OwnerName")


def capture(config, output, *, api=None, client=None, sleep=time.sleep):
    """Capture a new run; optional injected client supports offline verification."""
    validate_config(config)
    root = Path(output)
    if root.exists():
        raise FileExistsError("Output must be a NEW directory")
    if api is None:
        api = importlib.import_module(config.get("client_module", "hercules_cosysairsim"))
    if client is None:
        client = api.VehicleClient(ip=config.get("host","127.0.0.1"),
                                   port=int(config.get("port",41451)), timeout_value=60)
    if not client.ping():
        raise RuntimeError("Simulator did not respond")
    vehicle, camera = config.get("vehicle_name",""), config.get("camera_name","front_center")
    # Read state before making changes. A simulator without these APIs is unsupported.
    initial_vehicle = client.simGetVehiclePose(vehicle_name=vehicle)
    initial_camera = client.simGetCameraInfo(camera, vehicle_name=vehicle)
    initial_pause = bool(client.simIsPause())
    check_simulator_settings(client,float(initial_camera.fov),bool(config.get("segmentation_objects")))
    distortion = list(client.simGetDistortionParams(camera, vehicle_name=vehicle))
    if len(distortion) != 5 or not np.isfinite(distortion).all() or np.any(np.abs(distortion)>1e-9):
        raise ValueError("This release requires a pinhole camera with zero distortion")
    vp, vq = vectors_from_pose(initial_vehicle)
    cp, cq = vectors_from_pose(initial_camera.pose)
    inv_vq = np.array([-vq[0],-vq[1],-vq[2],vq[3]])
    relative_pose = api_pose(api, rotation_from_quaternion(vq).T @ (cp-vp), quaternion_product(inv_vq,cq))
    objects=config.get("segmentation_objects",[])
    old_ids={}
    if objects:
        wanted={o["object_name"].lower():o["instance_id"] for o in objects}
        known=[name.lower() for name in client.simListSceneObjects()]
        if len(known)!=len(set(known)):
            raise ValueError("Scene has ambiguous case-insensitive object names")
        if not set(wanted).issubset(known):
            raise ValueError("A configured segmentation object is not present in the running scene")
        for name in known:
            current=int(client.simGetSegmentationObjectID(name))
            if name in wanted:
                if current<0:
                    raise ValueError("Configured object has no supported segmentation mesh: "+name)
                old_ids[name]=current
            elif current in wanted.values():
                raise ValueError("Requested instance ID is already used by an unlisted object; choose unused IDs")
    root.mkdir(parents=True, exist_ok=False)
    rows = []
    manifest = {"schema_version":1, "source":"simulator_capture", "status":"running",
                "backend_module":config.get("client_module","hercules_cosysairsim"),
                "coordinate_system":"simulator_ned_m", "views":rows,
                "segmentation_encoding":"simulator_palette_rgb; not integer instance IDs",
                "intrinsics_source":"pinhole inferred from response size and camera HFOV readback",
                "distortion_parameters":distortion}
    manifest["segmentation_objects"]=objects
    write_json(root/"manifest.json",manifest)
    error = None
    try:
        for obj in objects:
            name,label=obj["object_name"].lower(),obj["instance_id"]
            if not client.simSetSegmentationObjectID(name,label,False) or client.simGetSegmentationObjectID(name)!=label:
                raise RuntimeError("Could not assign the requested segmentation ID: "+name)
        for view in config["views"]:
            expected_p = view["position_ned_m"]
            expected_q = quaternion_from_rpy(*view["rpy_deg"])
            client.simPause(True)
            client.simSetVehiclePose(api_pose(api,expected_p,expected_q), True, vehicle_name=vehicle)
            client.simSetCameraPose(camera,api_pose(api,[0,0,0],[0,0,0,1]),vehicle_name=vehicle)
            client.simSetCameraFov(camera,float(view["hfov_deg"]),vehicle_name=vehicle)
            client.simPause(False)
            sleep(float(config.get("settle_seconds",1.0)))
            client.simPause(True)
            rgb_request = api.ImageRequest(camera,api.ImageType.Scene,False,True)
            for _ in range(int(config.get("warmup_requests",3))):
                client.simGetImages([rgb_request],vehicle_name=vehicle)
            names, requests = ["rgb"], [rgb_request]
            if config.get("capture_depth",True):
                names.append("depth"); requests.append(api.ImageRequest(camera,api.ImageType.DepthPlanar,True,False))
            if config.get("capture_segmentation",False):
                names.append("segmentation"); requests.append(api.ImageRequest(camera,api.ImageType.Segmentation,False,True))
            responses = client.simGetImages(requests,vehicle_name=vehicle)
            if len(responses) != len(requests):
                raise RuntimeError("Missing image responses")
            info = client.simGetCameraInfo(camera,vehicle_name=vehicle)
            if abs(info.fov-view["hfov_deg"])>0.01:
                raise RuntimeError("Camera FOV readback mismatch")
            first = responses[0]
            if first.width<first.height:
                raise ValueError("Portrait capture requires a different intrinsic model and is not supported")
            stamps = [int(r.time_stamp) for r in responses]
            if min(stamps)<=0 or (max(stamps)-min(stamps))/1e6 > config.get("max_channel_time_delta_ms",100):
                raise RuntimeError("Channel timestamps exceed configured tolerance")
            for request,response in zip(requests,responses):
                if response.message:
                    raise RuntimeError("Simulator image response reported an error: "+str(response.message))
                if int(response.image_type)!=int(request.image_type):
                    raise RuntimeError("Response image type mismatch")
                if (response.width,response.height)!=(first.width,first.height):
                    raise RuntimeError("Channels have different image sizes")
                p,q = response_pose(response)
                distance,angle = pose_error(p,q,expected_p,expected_q)
                if distance>0.02 or angle>0.05:
                    raise RuntimeError("Response camera pose disagrees with requested pose")
            folder = root/view["id"]
            folder.mkdir()
            files = {}
            channel_metadata = {}
            for name,response in zip(names,responses):
                p,q = response_pose(response)
                channel_metadata[name] = {"timestamp_ns":int(response.time_stamp),
                                          "position_ned_m":p,"orientation_xyzw":q}
                if name=="depth":
                    depth = np.asarray(response.image_data_float,dtype=np.float32).reshape(first.height,first.width)
                    valid = np.isfinite(depth)&(depth>0)&(depth<1e6)
                    if not valid.any():
                        raise RuntimeError("Depth has no valid positive pixels")
                    depth = np.where(valid,depth,0).astype(np.float32)
                    np.save(folder/"depth_z_m.npy",depth,allow_pickle=False)
                    np.save(folder/"depth_valid.npy",valid,allow_pickle=False)
                    files["depth"]="depth_z_m.npy";files["depth_valid"]="depth_valid.npy"
                else:
                    filename = "rgb.png" if name=="rgb" else "segmentation_rgb.png"
                    png_from_response(response).save(folder/filename)
                    files[name]=filename
            p,q = response_pose(first)
            metadata = {"schema_version":1,"id":view["id"],"kind":view["kind"],
                        "width":first.width,"height":first.height,"hfov_deg":float(info.fov),
                        "K":intrinsics(first.width,first.height,float(info.fov)).tolist(),
                        "pixel_center_offset":0.5,
                        "camera_to_world_cv":camera_to_world_cv(p,q).tolist(),
                        "world_frame":"simulator_ned_m", "camera_axes":"right_down_forward",
                        "depth_convention":"camera_z_metres; zero invalid; use depth_valid",
                        "requested_view":view,"channels":channel_metadata,"files":files,
                        "sha256":{name:sha256(folder/path) for name,path in files.items()}}
            write_json(folder/"metadata.json",metadata)
            rows.append({"id":view["id"],"metadata":view["id"]+"/metadata.json"})
            write_json(root/"manifest.json",manifest)
    except BaseException as exc:
        error = exc
        manifest["status"]="failed"
        manifest["error"] = type(exc).__name__+": "+str(exc)
    finally:
        restoration_errors = []
        def restore_label(name,label):
            if not client.simSetSegmentationObjectID(name,label,False) or int(client.simGetSegmentationObjectID(name))!=label:
                raise RuntimeError("Segmentation ID restoration failed: "+name)
        actions=[lambda name=name,label=label:restore_label(name,label) for name,label in old_ids.items()]
        actions += [lambda:client.simPause(True),
                       lambda:client.simSetVehiclePose(initial_vehicle,True,vehicle_name=vehicle),
                       lambda:client.simSetCameraPose(camera,relative_pose,vehicle_name=vehicle),
                       lambda:client.simSetCameraFov(camera,float(initial_camera.fov),vehicle_name=vehicle),
                       lambda:client.simPause(initial_pause)]
        for action in actions:
            try:
                action()
            except Exception as exc:
                restoration_errors.append(type(exc).__name__+": "+str(exc))
        try:
            restored_vehicle=client.simGetVehiclePose(vehicle_name=vehicle)
            restored_camera=client.simGetCameraInfo(camera,vehicle_name=vehicle)
            for actual,wanted in [(restored_vehicle,initial_vehicle),(restored_camera.pose,initial_camera.pose)]:
                ap,aq=vectors_from_pose(actual);wp,wq=vectors_from_pose(wanted)
                distance,angle=pose_error(ap,aq,wp,wq)
                if distance>0.02 or angle>0.05:
                    raise RuntimeError("Pose restoration readback mismatch")
            if abs(float(restored_camera.fov)-float(initial_camera.fov))>0.01 or bool(client.simIsPause())!=initial_pause:
                raise RuntimeError("FOV or pause restoration readback mismatch")
        except Exception as exc:
            restoration_errors.append(type(exc).__name__+": "+str(exc))
        manifest["restoration_errors"] = restoration_errors
        if error is None and not restoration_errors:
            manifest["status"]="complete"
        elif error is None:
            manifest["status"]="failed"
            error = RuntimeError("Simulator state could not be fully restored")
        write_json(root/"manifest.json",manifest)
    if error is not None:
        raise error
    return manifest
