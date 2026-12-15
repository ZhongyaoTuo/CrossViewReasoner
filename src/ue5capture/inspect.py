import html
import json
from pathlib import Path
from urllib.parse import quote

import numpy as np
from PIL import Image

from .capture import sha256


def inside(root, relative):
    path = (root/relative).resolve()
    if root.resolve() not in path.parents:
        raise ValueError("Manifest path escapes dataset root")
    return path


def validate(root):
    root = Path(root).resolve()
    manifest = json.loads((root/"manifest.json").read_text())
    errors = []
    if manifest.get("schema_version")!=1 or manifest.get("status")!="complete":
        errors.append("Manifest schema/status is not a completed v1 run")
    rows = manifest.get("views",[])
    if not rows:
        errors.append("No captured views")
    ids = [r["id"] for r in rows]
    if len(ids)!=len(set(ids)):
        errors.append("Duplicate view IDs")
    for row in rows:
        try:
            meta_path = inside(root,row["metadata"])
            meta = json.loads(meta_path.read_text())
            if meta["id"]!=row["id"]:
                raise ValueError("View ID mismatch")
            T,K = np.asarray(meta["camera_to_world_cv"]),np.asarray(meta["K"])
            if T.shape!=(4,4) or K.shape!=(3,3) or not np.isfinite(T).all() or not np.isfinite(K).all():
                raise ValueError("Invalid camera matrices")
            if not np.allclose(T[3],[0,0,0,1]) or not np.allclose(T[:3,:3].T@T[:3,:3],np.eye(3),atol=1e-5) or not np.isclose(np.linalg.det(T[:3,:3]),1,atol=1e-5):
                raise ValueError("Camera transform is not a rigid right-handed transform")
            if K[0,0]<=0 or K[1,1]<=0:
                raise ValueError("Invalid focal lengths")
            files = {}
            for name,relative in meta["files"].items():
                path = inside(root,str(meta_path.parent.relative_to(root)/relative))
                if sha256(path)!=meta["sha256"][name]:
                    raise ValueError("Hash mismatch for "+name)
                files[name]=path
            with Image.open(files["rgb"]) as im:
                im.load()
                if im.size!=(meta["width"],meta["height"]):
                    raise ValueError("RGB dimensions mismatch")
            if "depth" in files:
                depth=np.load(files["depth"],allow_pickle=False)
                mask=np.load(files["depth_valid"],allow_pickle=False)
                if depth.shape!=(meta["height"],meta["width"]) or mask.shape!=depth.shape or mask.dtype!=np.bool_:
                    raise ValueError("Depth/mask shape or type mismatch")
                if depth.dtype!=np.float32 or not np.isfinite(depth).all() or not mask.any() or np.any(depth[mask]<=0) or np.any(depth[~mask]!=0):
                    raise ValueError("Invalid metric depth or mask")
            for key in ("segmentation","instance_ids"):
                if key in files:
                    with Image.open(files[key]) as im:
                        im.load()
                        if im.size!=(meta["width"],meta["height"]):
                            raise ValueError("Label dimensions mismatch")
        except (OSError,ValueError,KeyError,TypeError) as exc:
            errors.append(row.get("id","unknown")+": "+str(exc))
    return {"passed":not errors,"view_count":len(rows),"source":manifest.get("source"),"errors":errors,
            "scope":"file hashes, shapes, depth masks, rigid camera matrices; not scene quality or engine calibration"}


def gallery(root, output=None):
    root=Path(root).resolve()
    output=Path(output).resolve() if output else root/"index.html"
    if output.parent!=root:
        raise ValueError("Gallery must be written directly inside the dataset root")
    if output.exists():
        raise FileExistsError("Gallery already exists")
    manifest=json.loads((root/"manifest.json").read_text())
    cards=[]
    for row in manifest["views"]:
        path=inside(root,row["metadata"])
        meta=json.loads(path.read_text())
        images=[]
        for key in ("rgb","segmentation","instance_ids"):
            if key in meta["files"]:
                image_path=inside(root,str(path.parent.relative_to(root)/meta["files"][key]))
                url=quote(image_path.relative_to(root).as_posix())
                images.append(f'<figure><img loading="lazy" src="{url}"><figcaption>{html.escape(key)}</figcaption></figure>')
        cards.append('<article><h2>'+html.escape(row["id"])+'</h2><p>'+html.escape(meta["kind"])+
                     ' · '+str(meta["width"])+ ' × '+str(meta["height"])+ '</p><div>'+''.join(images)+
                     '</div><a href="'+quote(row["metadata"])+'">Camera and file metadata</a></article>')
    output.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
                     '<title>Multi-view capture</title><style>body{font:16px system-ui;margin:2rem auto;max-width:1100px;padding:0 1rem;background:#f4f6f8;color:#15283b}article{background:white;padding:1rem;margin:1rem 0;border-radius:10px}article div{display:flex;flex-wrap:wrap;gap:1rem}figure{margin:0;max-width:500px}img{width:100%;height:auto}figcaption{padding:.4rem 0;color:#526477}a{color:#075eb6}</style>'+
                     '<h1>Multi-view capture</h1><p>Source: '+html.escape(manifest.get("source","unknown"))+
                     '. Image quality and geometric alignment require separate inspection.</p>'+''.join(cards)+'</html>',encoding="utf-8")
    return output
