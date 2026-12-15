import copy
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as S

import numpy as np
from PIL import Image

from ue5capture.capture import capture
from ue5capture.config import validate_config
from ue5capture.demo import fixture, BOXES
from ue5capture.geometry import (camera_to_world_cv,quaternion_from_rpy,
                                 quaternion_product,rotation_from_quaternion,
                                 vectors_from_pose)
from ue5capture.inspect import validate,gallery


def vector(x=0,y=0,z=0):return S(x_val=x,y_val=y,z_val=z)
def quaternion(x=0,y=0,z=0,w=1):return S(x_val=x,y_val=y,z_val=z,w_val=w)
def pose(p=None,q=None):return S(position=p or vector(),orientation=q or quaternion())
def request(name,image_type,pixels_as_float=False,compress=True):
    return S(camera_name=name,image_type=image_type,pixels_as_float=pixels_as_float,compress=compress)
API=S(Vector3r=vector,Quaternionr=quaternion,Pose=pose,ImageRequest=request,
      ImageType=S(Scene=0,DepthPlanar=1,Segmentation=5))


class FakeClient:
    def __init__(self,drift=False):
        self.vehicle=pose(vector(1,2,-3),quaternion(*quaternion_from_rpy(0,0,15)))
        self.relative=pose(vector(.2,0,-.1),quaternion(*quaternion_from_rpy(0,0,5)))
        self.fov=90;self.paused=False;self.drift=drift;self.ids={"object_a":12,"other":13}
    def ping(self):return True
    def simGetVehiclePose(self,**kw):return copy.deepcopy(self.vehicle)
    def simGetCameraInfo(self,*args,**kw):
        vp,vq=vectors_from_pose(self.vehicle);cp,cq=vectors_from_pose(self.relative)
        p=vp+rotation_from_quaternion(vq)@cp;q=quaternion_product(vq,cq)
        return S(fov=self.fov,pose=pose(vector(*p),quaternion(*q)))
    def simIsPause(self):return self.paused
    def getSettingsString(self):return json.dumps({"SimMode":"ComputerVision","Segmentation":{"MeshNamingMethod":"OwnerName"}})
    def simGetDistortionParams(self,*args,**kw):return [0]*5
    def simPause(self,v):self.paused=v
    def simSetVehiclePose(self,v,*args,**kw):self.vehicle=copy.deepcopy(v)
    def simSetCameraPose(self,c,v,**kw):self.relative=copy.deepcopy(v)
    def simSetCameraFov(self,c,v,**kw):self.fov=v
    def simListSceneObjects(self):return [name.title() for name in self.ids]
    def simGetSegmentationObjectID(self,name):return self.ids[name]
    def simSetSegmentationObjectID(self,name,label,regex):self.ids[name]=label;return True
    def simGetImages(self,requests,**kw):
        stream=io.BytesIO();Image.new("RGB",(8,6),(120,150,180)).save(stream,format="PNG")
        info=self.simGetCameraInfo();rows=[]
        for req in requests:
            p=copy.deepcopy(info.pose.position)
            if self.drift:p.x_val+=1
            rows.append(S(width=8,height=6,time_stamp=1000000000,image_type=req.image_type,
                          message="",camera_position=p,camera_orientation=info.pose.orientation,
                          image_data_uint8=stream.getvalue(),image_data_float=[2.0]*48))
        return rows


def config():
    return {"schema_version":1,"coordinate_system":"simulator_ned_m","capture_depth":True,
            "warmup_requests":0,"settle_seconds":0,
            "views":[{"id":"ground_001","kind":"ground","position_ned_m":[-5,0,-2],"rpy_deg":[0,0,0],"hfov_deg":80}]}


class ToolkitTests(unittest.TestCase):
    def test_camera_axes_and_nadir(self):
        forward=camera_to_world_cv([0,0,0],[0,0,0,1])[:3,:3]@np.array([0,0,1])
        np.testing.assert_allclose(forward,[1,0,0])
        down=camera_to_world_cv([0,0,0],quaternion_from_rpy(0,-90,0))[:3,:3]@np.array([0,0,1])
        np.testing.assert_allclose(down,[0,0,1],atol=1e-10)

    def test_reject_path_traversal_and_duplicate_ids(self):
        c=config();c["views"][0]["id"]="../escape"
        with self.assertRaises(ValueError):validate_config(c)
        c=config();c["views"]*=2
        with self.assertRaises(ValueError):validate_config(c)

    def test_capture_metadata_and_state_restoration(self):
        client=FakeClient();before=(vectors_from_pose(client.vehicle),vectors_from_pose(client.relative))
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/"run";result=capture(config(),output,api=API,client=client,sleep=lambda _:None)
            self.assertEqual(result["status"],"complete");self.assertTrue(validate(output)["passed"])
            meta=json.loads((output/"ground_001/metadata.json").read_text())
            np.testing.assert_allclose(np.array(meta["camera_to_world_cv"])[:3,3],[-5,0,-2])
            self.assertTrue(gallery(output).is_file())
        for a,b in zip(before,(vectors_from_pose(client.vehicle),vectors_from_pose(client.relative))):
            np.testing.assert_allclose(a[0],b[0],atol=1e-12);np.testing.assert_allclose(a[1],b[1],atol=1e-12)
        self.assertFalse(client.paused);self.assertEqual(client.fov,90)

    def test_pose_drift_fails_and_restores(self):
        client=FakeClient(drift=True);old=vectors_from_pose(client.vehicle)
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/"run"
            with self.assertRaisesRegex(RuntimeError,"pose"):
                capture(config(),output,api=API,client=client,sleep=lambda _:None)
            self.assertEqual(json.loads((output/"manifest.json").read_text())["status"],"failed")
            self.assertFalse(validate(output)["passed"])
        np.testing.assert_allclose(vectors_from_pose(client.vehicle)[0],old[0])

    def test_segmentation_assignment_and_restore(self):
        c=config();c.update(capture_segmentation=True,segmentation_objects=[{"object_name":"object_a","instance_id":201}])
        client=FakeClient()
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/"run";capture(c,output,api=API,client=client,sleep=lambda _:None)
            self.assertTrue(validate(output)["passed"])
            self.assertTrue((output/"ground_001/segmentation_rgb.png").is_file())
        self.assertEqual(client.ids,{"object_a":12,"other":13})

    def test_segmentation_collision_rejected(self):
        c=config();c.update(capture_segmentation=True,segmentation_objects=[{"object_name":"object_a","instance_id":13}])
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"already used"):
                capture(c,Path(d)/"run",api=API,client=FakeClient(),sleep=lambda _:None)

    def test_segmentation_restore_false_marks_run_failed(self):
        class BrokenRestore(FakeClient):
            def simSetSegmentationObjectID(self,name,label,regex):
                if label==12:return False
                return super().simSetSegmentationObjectID(name,label,regex)
        c=config();c.update(capture_segmentation=True,segmentation_objects=[{"object_name":"object_a","instance_id":201}])
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"run"
            with self.assertRaisesRegex(RuntimeError,"restored"):
                capture(c,root,api=API,client=BrokenRestore(),sleep=lambda _:None)
            manifest=json.loads((root/"manifest.json").read_text())
            self.assertEqual(manifest["status"],"failed")
            self.assertTrue(manifest["restoration_errors"])

    def test_existing_output_never_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileExistsError):capture(config(),d,api=API,client=FakeClient())

    def test_unsupported_camera_settings_rejected(self):
        for bad in [
            {"SimMode":"Multirotor"},
            {"SimMode":"ComputerVision","CameraDefaults":{"Gimbal":{"Stabilization":1}}},
            {"SimMode":"ComputerVision","CameraDefaults":{"CaptureSettings":[{"ImageType":0,"Width":480,"Height":640}]}},
            {"SimMode":"ComputerVision","CameraDefaults":{"CaptureSettings":[{"ImageType":0,"ProjectionMode":"orthographic"}]}},
            {"SimMode":"ComputerVision","CameraDefaults":{"CaptureSettings":[{"ImageType":0,"FOV_Degrees":75}]}}
        ]:
            client=FakeClient();client.getSettingsString=lambda bad=bad:json.dumps(bad)
            with tempfile.TemporaryDirectory() as d:
                with self.assertRaises(ValueError):capture(config(),Path(d)/"run",api=API,client=client)

    def test_fixture_backprojects_to_labeled_box_surface(self):
        with tempfile.TemporaryDirectory() as d:
            root=fixture(Path(d)/"fixture");self.assertTrue(validate(root)["passed"])
            for folder in (p for p in root.iterdir() if p.is_dir()):
                meta=json.loads((folder/"metadata.json").read_text());T=np.array(meta["camera_to_world_cv"]);K=np.array(meta["K"])
                depth=np.load(folder/"depth_z_m.npy");labels=np.array(Image.open(folder/"instance_ids.png"))
                for box in BOXES:
                    ys,xs=np.where(labels==box["instance_id"])
                    if not len(xs):continue
                    rays=np.stack([(xs+.5-K[0,2])/K[0,0],(ys+.5-K[1,2])/K[1,1],np.ones_like(xs)],axis=-1)
                    points=(rays*depth[ys,xs,None])@T[:3,:3].T+T[:3,3]
                    rel=np.abs(points-np.array(box["center_ned_m"]));extent=np.array(box["size_m"])/2
                    self.assertTrue(np.all(rel<=extent+2e-5))
                    self.assertLess(float(np.min(np.abs(rel-extent),axis=1).max()),2e-5)

    def test_hash_corruption_and_escaping_manifest_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=fixture(Path(d)/"fixture");image=root/"ground_000/rgb.png"
            image.write_bytes(image.read_bytes()+b"changed")
            self.assertFalse(validate(root)["passed"])
            manifest=json.loads((root/"manifest.json").read_text());manifest["views"][0]["metadata"]="../outside.json"
            (root/"manifest.json").write_text(json.dumps(manifest))
            self.assertFalse(validate(root)["passed"])


if __name__=="__main__":unittest.main()
