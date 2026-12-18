<h1 align="center">CrossViewReasoner</h1>

<p align="center">
  <b>Spatial Reasoning for Active Perception</b>
</p>

<p align="center">
  <a href="https://github.com/ZhongyaoTuo">Zhongyao Tuo</a> ·
  <a href="https://scholar.google.com/citations?user=aYRPzLoAAAAJ">Ruiqi Yao</a> ·
  <a href="https://faculty.sist.shanghaitech.edu.cn/faculty/hexm/index.html">Xuming He</a> ·
  <a href="https://yujiaoshi.github.io/index.html">Yujiao Shi</a><sup>‡</sup>
</p>

<p align="center">
  School of Information Science and Technology, ShanghaiTech University<br>
  <sup>‡</sup> Corresponding author
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2612.28172"><img src="https://img.shields.io/badge/arXiv-2612.28172-B31B1B" alt="arXiv"></a>
  <a href="https://arxiv.org/pdf/2612.28172"><img src="https://img.shields.io/badge/PDF-arXiv-FF6B6B" alt="PDF"></a>
  <a href="https://arxiv.org/html/2612.28172v1"><img src="https://img.shields.io/badge/HTML-arXiv-4B8BBE" alt="HTML"></a>
  <a href="docs/GETTING_STARTED.md#try-the-local-example"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB" alt="Python 3.10+"></a>
  <a href="docs/GETTING_STARTED.md"><img src="https://img.shields.io/badge/UE5-capture%20tools-28785C" alt="UE5 capture tools"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-007EC6" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#citation">BibTeX</a> ·
  <a href="#downloads">Downloads</a> ·
  <a href="docs/LOW_VRAM.md">Low-VRAM inference</a>
</p>

---

**CrossViewReasoner** uses ground and aerial images to choose the next viewpoint
for visual localization and 3D reconstruction.

<p align="center">
  <img src="assets/overview.png" width="100%" alt="CrossViewReasoner overview">
</p>

## Downloads

**Synthetic sample (ZIP)** · [Data format](docs/FORMAT.md)

[Download](https://github.com/ZhongyaoTuo/CrossViewReasoner/releases/download/v0.1.2/three-view-sample.zip) the ZIP and open `three-view-sample/index.html` in a browser. Explore ground, UAV and overhead views of a simple box scene, with camera poses, depth maps, instance labels and an OBJ mesh. No installation is needed.

**UE5 toolkit (ZIP)** · [Capture guide](docs/GETTING_STARTED.md) · [Meshes and labels](docs/UNREAL_DEMO.md)

[Download](https://github.com/ZhongyaoTuo/CrossViewReasoner/releases/download/v0.1.2/CrossViewReasoner-v0.1.2.zip) the toolkit, open the `CrossViewReasoner` folder and follow the capture guide to collect your own data.

> **Coming soon** — CrossView3D dataset, model checkpoints, and code for training,
> inference and evaluation. Follow
> [GitHub Releases](https://github.com/ZhongyaoTuo/CrossViewReasoner/releases) for updates.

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

## License

The [MIT license](LICENSE) covers the toolkit and synthetic sample.
[Third-party terms](THIRD_PARTY.md) apply to external resources.
