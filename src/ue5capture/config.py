import json
import math
import re
from pathlib import Path


def load_config(path):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_config(config)
    return config


def validate_config(config):
    if config.get("schema_version") != 1:
        raise ValueError("Expected schema_version=1")
    if config.get("coordinate_system") != "simulator_ned_m":
        raise ValueError("Positions must use simulator_ned_m")
    views = config.get("views", [])
    if not views:
        raise ValueError("At least one view is required")
    seen = set()
    for view in views:
        name = view.get("id", "")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name) or name in seen:
            raise ValueError("View IDs must be unique simple directory names")
        seen.add(name)
        if view.get("kind") not in {"ground", "uav", "overhead"}:
            raise ValueError("kind must be ground, uav, or overhead")
        for key in ("position_ned_m", "rpy_deg"):
            value = view.get(key)
            if not isinstance(value, list) or len(value) != 3 or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in value):
                raise ValueError(f"{name}: invalid {key}")
        if not 1 < float(view.get("hfov_deg", 0)) < 179:
            raise ValueError("hfov_deg must be between 1 and 179")
    if not 0 <= float(config.get("settle_seconds", 1.0)) <= 60:
        raise ValueError("settle_seconds must be between 0 and 60")
    if not 0 <= int(config.get("warmup_requests", 3)) <= 100:
        raise ValueError("warmup_requests must be between 0 and 100")
    if not 0 <= float(config.get("max_channel_time_delta_ms", 100)) <= 10000:
        raise ValueError("Invalid channel timestamp tolerance")
    if config.get("client_module", "hercules_cosysairsim") not in {"hercules_cosysairsim", "cosysairsim", "airsim"}:
        raise ValueError("Unsupported client module")
    objects=config.get("segmentation_objects",[])
    names=set();ids=set()
    for obj in objects:
        name=obj.get("object_name");label=obj.get("instance_id")
        if not isinstance(name,str) or not name or name.lower() in names or not isinstance(label,int) or not 1<=label<=255 or label in ids:
            raise ValueError("Segmentation objects need unique exact names and unique IDs from 1 to 255")
        names.add(name.lower());ids.add(label)
    if objects and not config.get("capture_segmentation",False):
        raise ValueError("segmentation_objects requires capture_segmentation=true")
    return config
