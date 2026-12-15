# UE Editor example

These scripts require the Unreal Editor Python plugin. They have been checked
as Python source but have not yet been executed in a live UE session for this
release. Work in a separate scratch project or level and use a new output
directory for each run.

## Create the box scene

Open an empty level and run in the Editor Python console, replacing the two
example paths with your local paths:

```python
namespace = {}
exec(compile(open("/path/to/toolkit/unreal/create_box_demo.py").read(), "create_box_demo.py", "exec"), namespace)
namespace["create"]("/path/to/new_box_export")
```

The script creates two boxes, a ground box, lighting and a PlayerStart. It
refuses a level containing StaticMeshActors or previous demo actors. It does
not delete actors, replace a level or save a map. Save the scratch level under
your own name and configure it for your installed simulator before starting
ComputerVision mode.

Outputs:

- `authored_boxes_ue_cm.obj`: independently generated mathematical box
  geometry with the same authored dimensions as the demo actors.
- `instances.json`: object names, actor labels, dimensions, semantic strings
  supplied by this example and suggested segmentation IDs.

The script checks actor bounds against the authored dimensions. The proposed
PlayerStart does not establish the simulator origin. Verify and record the
actual origin before combining the mesh with captured poses.

For optional segmentation, copy the `segmentation_objects` entries into the
capture configuration only after checking those names against the running
simulator. A build may choose different runtime names. The suggested IDs
201–203 are examples and are checked for collisions when capture starts.

## Selected-mesh export

Select the actors you want in the Editor, then run:

```python
namespace = {}
exec(compile(open("/path/to/toolkit/unreal/export_selected_meshes.py").read(), "export_selected_meshes.py", "exec"), namespace)
namespace["export"]("/path/to/new_selected_mesh_export")
```

The script exports unique static-mesh assets as OBJ plus a manifest of world
placements. Instanced Static Mesh components produce one placement per
instance. This exports selected asset geometry rather than only visible
pixels or a selected render LOD. It does not infer building membership,
semantic truth, materials, landscape geometry, skeletal meshes, Nanite
render-level equivalence or a complete scene reconstruction.

The OBJ exporter's local coordinates must be checked before using the world
transforms. See [FORMAT.md](FORMAT.md). Keep these generated files outside
the source repository until the relevant asset redistribution rights have
been established.
