<h1 align="center">CrossViewReasoner</h1>

<h3 align="center">Spatial Reasoning for Active Perception</h3>

<p align="center">
  <a href="https://github.com/ZhongyaoTuo">Zhongyao Tuo</a>,&nbsp;
  <a href="https://scholar.google.com/citations?user=aYRPzLoAAAAJ">Ruiqi Yao</a>,&nbsp;
  <a href="https://faculty.sist.shanghaitech.edu.cn/faculty/hexm/index.html">Xuming He</a>,&nbsp;
  <a href="https://yujiaoshi.github.io/index.html">Yujiao Shi</a><sup>‡</sup>
</p>

<p align="center">
  School of Information Science and Technology, ShanghaiTech University<br>
  <sup>‡</sup> Corresponding author
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2612.28172"><b>arXiv</b></a> &nbsp;·&nbsp;
  <a href="https://arxiv.org/pdf/2612.28172"><b>PDF</b></a> &nbsp;·&nbsp;
  <a href="https://arxiv.org/html/2612.28172v1"><b>HTML</b></a> &nbsp;·&nbsp;
  <a href="#citation"><b>BibTeX</b></a> &nbsp;·&nbsp;
  <a href="#quick-start"><b>Quick start</b></a> &nbsp;·&nbsp;
  <a href="#release-status"><b>Release status</b></a>
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2612.28172"><img src="https://img.shields.io/badge/arXiv-2612.28172-B31B1B" alt="arXiv 2612.28172"></a>
  <a href="https://github.com/ZhongyaoTuo/CrossViewReasoner/releases/latest"><img src="https://img.shields.io/badge/UE5-capture%20tools-28785C" alt="UE5 capture tools"></a>
  <a href="docs/GETTING_STARTED.md"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB" alt="Python 3.10 or newer"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-007EC6" alt="Toolkit license MIT"></a>
</p>

**Given a ground image and an aerial view, where should an agent look next?**
CrossViewReasoner learns to reason across viewpoints from **CrossView3D**.
It chooses an additional view for **visual localization** or a sequence of views
for **3D reconstruction**.

<p align="center">
  <a href="https://arxiv.org/html/2612.28172v1#S0.F1"><img src="assets/overview.png" width="100%" alt="CrossViewReasoner uses ground and aerial views to choose the next observation for localization or reconstruction. CrossView3D provides examples of local structures, matching objects and spatial relationships."></a>
</p>

This is the official repository for [**CrossViewReasoner: Spatial Reasoning for Active Perception**](https://arxiv.org/abs/2612.28172).
The current release includes the [UE5 data collection tools](#data-acquisition-tools)
and a [three-view demo](#quick-start) that runs without Unreal Engine.

## Selected results

| Experiment | Metric | Base Qwen | CrossViewReasoner |
| :--- | :--- | ---: | ---: |
| [Active localization](https://arxiv.org/html/2612.28172v1#S4.T2) · UAV candidate selection with AerialMegaDepth | Translation-direction error ↓ | 4.83° | **3.28°** |
| [Campus reconstruction](https://arxiv.org/html/2612.28172v1#S4.T4) · fixed image budget | Scene coverage ↑ | 85.72% | **92.38%** |

## Release status

| Component | Status |
| :--- | :--- |
| [Paper](https://arxiv.org/abs/2612.28172) and [BibTeX](CITATION.bib) | Available |
| [Ground, UAV and simulated overhead capture](docs/GETTING_STARTED.md) | Available |
| [Camera metadata, depth and segmentation](docs/FORMAT.md) | Available |
| [Selected mesh export and instance labels](docs/UNREAL_DEMO.md) | Available |
| CrossView3D dataset and preparation tools | Coming soon |
| Model training and inference | Coming soon |
| Evaluation code and pretrained checkpoints | Coming soon |

## Data acquisition tools

The toolkit collects RGB images and camera poses from a UE5 scene through a
HERCULES/AirSim-compatible simulator. You can also request depth and segmentation
for each view, export selected static meshes as OBJ files, and inspect the
outputs in a local gallery.

### Quick start

Try the three-view example with **Python 3.10+**. It uses a small synthetic
scene of boxes and runs locally without a simulator.

```bash
git clone https://github.com/ZhongyaoTuo/CrossViewReasoner.git
cd CrossViewReasoner
python -m pip install -e .
ue5-capture fixture --output demo_output
ue5-capture validate demo_output
ue5-capture gallery demo_output
```

Open `demo_output/index.html` to inspect the ground, UAV and overhead views.
The example also produces depth arrays, instance labels and an OBJ mesh.

For your own scene, follow the [simulator setup](docs/GETTING_STARTED.md#capture-from-a-simulator)
and [mesh export guide](docs/UNREAL_DEMO.md#selected-mesh-export).
All [11 offline tests](docs/VALIDATION.md) pass. Live UE5 capture and Editor
export still need verification.

## Citation

If you use CrossViewReasoner or the capture tools, please cite the [paper](https://arxiv.org/abs/2612.28172).

[Download BibTeX](https://raw.githubusercontent.com/ZhongyaoTuo/CrossViewReasoner/main/CITATION.bib) · [DOI](https://doi.org/10.48550/arXiv.2612.28172)

```bibtex
@misc{tuo2026crossviewreasoner,
  title         = {{CrossViewReasoner}: Spatial Reasoning for Active Perception},
  author        = {Zhongyao Tuo and Ruiqi Yao and Xuming He and Yujiao Shi},
  year          = {2026},
  eprint        = {2612.28172},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  doi           = {10.48550/arXiv.2612.28172},
  url           = {https://arxiv.org/abs/2612.28172}
}
```

## License

The [MIT license](LICENSE) covers the toolkit code and the synthetic example.
See [third-party resources](THIRD_PARTY.md) for the terms that apply to the
engine, simulator and scene assets.
