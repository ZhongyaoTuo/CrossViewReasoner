<h1 align="center">CrossViewReasoner</h1>
<h3 align="center">Spatial Reasoning for Active Perception</h3>

<p align="center">
  <strong>Zhongyao Tuo · Ruiqi Yao · Xuming He · Yujiao Shi</strong><br>
  School of Information Science and Technology<br>
  ShanghaiTech University
</p>

<p align="center">
  <a href="#release-status"><img src="https://img.shields.io/badge/Release-Data%20acquisition%20tools-39786b" alt="Data acquisition tools available"></a>
  <img src="https://img.shields.io/badge/Preprint-Coming%20soon-7b728f" alt="Preprint coming soon">
  <a href="LICENSE"><img src="https://img.shields.io/badge/Code-MIT-5577a8" alt="Code license: MIT"></a>
</p>

<p align="center">
  <a href="#overview">Overview</a> ·
  <a href="#release-status">Release status</a> ·
  <a href="docs/GETTING_STARTED.md">Documentation</a> ·
  <a href="https://github.com/ZhongyaoTuo/CrossViewReasoner/releases/latest">Download</a> ·
  <a href="#citation">Citation</a>
</p>

<p align="center">
  <img src="assets/overview.png" width="100%" alt="CrossViewReasoner overview: reasoning across ground and aerial observations to guide active localization and reconstruction.">
</p>

<p align="center">
  <em>Observe → Reason → Plan: choosing where to look next.</em>
</p>

## Overview

Official project repository for **CrossViewReasoner: Spatial Reasoning for
Active Perception**.

CrossViewReasoner studies how spatial reasoning across ground and aerial
observations can guide an agent to choose where to observe next. It transfers
cross-view reasoning to **active visual localization** and **3D reconstruction**.

> **Current release:** data acquisition tools are available. We are releasing
> the project in stages; the remaining research components are coming soon.

## Release status

| Component | Status |
| :--- | :---: |
| UE5 ground, UAV and satellite-style image acquisition | **Available** |
| Camera metadata, depth and segmentation utilities | **Available** |
| Selected-mesh export and data inspection tools | **Available** |
| Dataset resources and preparation pipeline | Coming soon |
| Model training and inference | Coming soon |
| Evaluation code and pretrained checkpoints | Coming soon |
| Public preprint link | Coming soon |

## Data acquisition tools

The current toolkit collects ground, UAV and simulated overhead views from
Unreal Engine through a HERCULES/AirSim-compatible simulator. It includes RGB,
camera metadata, optional depth and segmentation output, selected-mesh export,
and utilities for checking and viewing the captured data.

| Start here | What you will find |
| :--- | :--- |
| [Capture guide](docs/GETTING_STARTED.md) | Setup, example configurations and image acquisition |
| [Meshes and labels](docs/UNREAL_DEMO.md) | Example scene creation and selected-mesh export |
| [Data format](docs/FORMAT.md) | Camera metadata, geometry and output conventions |
| [Validation](docs/VALIDATION.md) | Tested functionality and remaining verification |

The offline example and 11 automated checks pass. Live UE capture and Editor
export are awaiting validation.

### Quick start

Run the local example with **Python 3.10+**:

```bash
git clone https://github.com/ZhongyaoTuo/CrossViewReasoner.git
cd CrossViewReasoner
python -m pip install -e .
ue5-capture fixture --output demo_output
ue5-capture validate demo_output
ue5-capture gallery demo_output
```

Open `demo_output/index.html` to view the result. This lightweight example uses
the included analytic box renderer and does not require Unreal Engine.
For simulator capture, follow the [capture guide](docs/GETTING_STARTED.md#capture-from-a-simulator).

## Citation

If you use CrossViewReasoner in your research, please cite:

```bibtex
@unpublished{tuo2026crossviewreasoner,
  title  = {CrossViewReasoner: Spatial Reasoning for Active Perception},
  author = {Tuo, Zhongyao and Yao, Ruiqi and He, Xuming and Shi, Yujiao},
  year   = {2026},
  note   = {Manuscript}
}
```

The citation will be updated with the public preprint link when available.

## License

The released toolkit code and analytic example use the [MIT license](LICENSE).
Engine, simulator and scene assets retain their own terms; see
[third-party resources](THIRD_PARTY.md).
