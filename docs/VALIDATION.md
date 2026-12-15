# Verification scope

Release preparation: 2026-12-15.

Versions 0.1.1 and 0.1.2 update the project documentation, citation, repository
links and package metadata. The capture, export and test implementations are
unchanged from version 0.1.0; the offline results recorded in
`validation-result.json` apply to that code.

The package includes offline tests for:

- Camera-axis conversion, including a nadir view.
- Rejection of unsafe view paths and duplicate IDs.
- Capture metadata using a fake simulator client and restoration of the
  configured camera/vehicle state.
- Rejection of camera response drift.
- Explicit segmentation assignment, ID-collision rejection and restoration
  failure reporting.
- Refusal to overwrite an existing output directory.
- Rejection of non-ComputerVision, stabilized gimbal, portrait, orthographic
  and explicitly mismatched initial channel-FOV settings.
- Backprojection of analytic depth onto the surfaces of its labeled boxes.
- Payload hash corruption and manifest-path escape detection.

Run from the repository root:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

On Windows, install the package with `python -m pip install -e .` first, then
run `python -m unittest discover -s tests -v` without the `PYTHONPATH` prefix.

**Result:** 11 offline tests pass. The analytic three-view example passes the
file/schema checker and creates a local HTML gallery. These checks do not
constitute a live simulator test.

Still to verify on the target UE installation:

- Matching simulator/plugin and Python client versions, camera name and RPC
  connectivity.
- Actual RGB/depth pixel alignment, FOV, pixel-centre convention, and metric
  depth against known geometry.
- Segmentation palette and object-name behavior in the installed build.
- Editor demo creation and selected-mesh OBJ export, including the exporter's
  local coordinate convention and the simulator origin transform.
- Rendering quality, loading/settling, exposure and material behavior.

No full-scene performance claim or arbitrary-version compatibility claim is
made. A downstream user should perform a small capture and inspect these
properties before collecting a larger dataset.
