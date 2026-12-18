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
  <a href="#downloads"><b>Downloads</b></a> &nbsp;·&nbsp;
  <a href="docs/LOW_VRAM.md"><b>Low-VRAM inference</b></a>
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2612.28172"><img src="https://img.shields.io/badge/arXiv-2612.28172-B31B1B" alt="arXiv 2612.28172"></a>
  <a href="docs/GETTING_STARTED.md"><img src="https://img.shields.io/badge/UE5-capture%20tools-28785C" alt="UE5 capture tools"></a>
  <a href="docs/GETTING_STARTED.md#try-the-local-example"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB" alt="Python 3.10 or newer"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-007EC6" alt="Toolkit license MIT"></a>
</p>

**CrossViewReasoner** uses ground and aerial images to choose the next viewpoint
for visual localization and 3D reconstruction.

<p align="center">
  <a href="https://arxiv.org/html/2612.28172v1#S0.F1"><img src="assets/overview.png" width="100%" alt="CrossViewReasoner uses ground and aerial views to choose the next observation for localization or reconstruction. CrossView3D provides examples of local structures, matching objects and spatial relationships."></a>
</p>

## Downloads

**[Download the synthetic sample (ZIP)](https://github.com/ZhongyaoTuo/CrossViewReasoner/releases/download/v0.1.2/three-view-sample.zip)** · [Data format](docs/FORMAT.md)

Extract the ZIP and open `three-view-sample/index.html` in a browser.
Explore ground, UAV and overhead views of a simple box scene, with camera poses,
depth maps, instance labels and an OBJ mesh. No installation is needed.

**[Download the UE5 toolkit (ZIP)](https://github.com/ZhongyaoTuo/CrossViewReasoner/releases/download/v0.1.2/CrossViewReasoner-v0.1.2.zip)** · [Capture guide](docs/GETTING_STARTED.md) · [Meshes and labels](docs/UNREAL_DEMO.md)

To collect your own data, extract the toolkit, open the `CrossViewReasoner`
folder and follow the capture guide.

**Coming soon** · CrossView3D dataset, model checkpoints, and code for training,
inference and evaluation.
Follow [GitHub Releases](https://github.com/ZhongyaoTuo/CrossViewReasoner/releases) for updates.

## Citation

[Download BibTeX](https://raw.githubusercontent.com/ZhongyaoTuo/CrossViewReasoner/main/CITATION.bib) · [DOI](https://doi.org/10.48550/arXiv.2612.28172)

<details>
<summary>Show BibTeX</summary>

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

</details>

The [MIT license](LICENSE) covers the toolkit and synthetic sample.
[Third-party terms](THIRD_PARTY.md) apply to external resources.
