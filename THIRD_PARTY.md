# External dependencies

This repository contains newly written toolkit code. It does not bundle an
Unreal Engine installation, a simulator plugin, a Python simulator client,
or third-party scene assets.

Install the simulator and its matching Python client from their own sources:

- HERCULES: https://github.com/lunarlab-gatech/HERCULES
- Unreal Engine: https://www.unrealengine.com/download
- NumPy: https://numpy.org/
- Pillow: https://python-pillow.org/

The locally inspected HERCULES repository/client contains MIT notices from
Microsoft, Codex Laboratories and the University of Antwerp. Those dependency
licenses remain applicable to their code. This repository's MIT license
covers its own code and the authored analytic box fixture; it grants no rights
to redistribute the engine, simulator dependencies, or assets acquired elsewhere.

The UE demo creation script references an engine-provided cube in the user's
installed editor. No engine asset is included here. Its accompanying OBJ is
independently constructed mathematical box geometry. The generic selected-mesh
exporter can export user-selected assets: use it only with the corresponding
asset rights, and keep export outputs separate from this source repository.
