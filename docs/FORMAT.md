# Capture format

`manifest.json` identifies the source, completion state and relative path to
each view's `metadata.json`. A failed run is retained for diagnosis and does
not count as a completed dataset.

```text
manifest.json
ground_000/
  rgb.png
  depth_z_m.npy          optional, float32
  depth_valid.npy        optional, boolean
  segmentation_rgb.png  optional, simulator palette RGB
  metadata.json
uav_000/...
overhead_000/...
```

The analytic fixture additionally includes `scene.obj`, `instances.json` and
per-view `instance_ids.png`. Those integer labels belong only to the analytic
fixture; the simulator's segmentation RGB has a different encoding.

## Camera and depth

- World: the simulator's local NED frame, metres; X/Y horizontal, Z down. Do
  not infer a geographic north or a georeferenced CRS from these axis names.
- Camera: computer vision right, down, forward.
- `camera_to_world_cv`: 4×4 homogeneous matrix mapping camera metres to world
  metres. Its translation and orientation come from the RGB response, not
  only from the requested plan.
- `K`: pinhole intrinsic matrix derived from response dimensions and the
  camera's horizontal FOV readback. It assumes square pixels and a centred
  principal point. This is not an independent optical calibration.
- `pixel_center_offset: 0.5`: pixel `(column, row)` is evaluated at
  `(column + 0.5, row + 0.5)` with `cx = width/2`, `cy = height/2`.
- `depth_z_m.npy`: optical-axis Z depth in metres, not Euclidean ray distance.
  Invalid samples are zero, with `depth_valid.npy` as the authoritative mask.
- `channels`: response poses and nanosecond timestamps for every channel.
  The configured timestamp tolerance checks time differences; it does not
  prove simultaneous exposure in a dynamic scene.
- `sha256`: hashes of payload files. File verification does not establish
  visual quality, segmentation accuracy or engine calibration.

For a valid depth sample `z`, backprojection is:

```python
pixel = np.array([column + 0.5, row + 0.5, 1.0])
point_camera = z * (np.linalg.inv(K) @ pixel)
point_world = camera_to_world_cv @ np.r_[point_camera, 1.0]
```

## Segmentation IDs

An optional explicit assignment looks like:

```json
{
  "capture_segmentation": true,
  "segmentation_objects": [
    {"object_name": "ActualRuntimeObjectName", "instance_id": 201, "semantic": "box"}
  ]
}
```

Use actual runtime object names, not an assumed match to Editor actor labels.
Use `Segmentation.MeshNamingMethod: "OwnerName"` and simple actors with one mesh
per actor for explicit assignment. `simListSceneObjects` enumerates actors;
it does not provide a general per-component/ISM segmentation inventory. Static
mesh-name mode and independent labels for multiple components of one actor are
outside this release. API queries use lowercase names; original names remain
in the supplied configuration.

IDs must be unique integers from 1 to 255. The tool refuses an ID already used
by an enumerated unlisted actor. Unsupported mesh names fail instead of silently
creating a label. Exported semantic strings are user-supplied; no automatic
semantic classification is performed.

Without this list, `segmentation_rgb.png` preserves the simulator's existing
assignments. A palette value alone does not establish an actor identity, and
unlisted/default IDs are not guaranteed to represent background. Anti-aliasing,
unsupported materials and simulator-specific palette behavior require visual
verification. A general palette-to-ID decoder is not included in this release.

## UE mesh coordinates

`create_box_demo.py` exports authored box vertices directly in UE world
centimetres. Its `simulator_origin_ue_cm` is deliberately unset. For the usual
aligned UE/NED convention, a measured origin `o` gives:

```text
world_ned_m = (vertex_ue_cm - o_ue_cm) * [1, 1, -1] / 100
```

This conversion requires aligned horizontal axes and a verified origin. A
different origin or rotated simulator frame needs its measured rigid
transform. Reflecting Z also changes mesh winding. Do not use an unverified
PlayerStart position as the measurement.

The generic selected-mesh exporter is different: its OBJ vertices retain the
UE exporter's native local axes/units. The manifest separately records each
component's world translation, rotation and scale. Verify the OBJ convention
with a known asymmetric object before applying these transforms. This
experimental exporter does not claim automatic alignment or complete scene
coverage. Its generated instance IDs are local to that export, not the
simulator's segmentation IDs.
