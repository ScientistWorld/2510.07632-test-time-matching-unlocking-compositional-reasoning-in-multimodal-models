# Test-Time Matching: Unlocking Compositional Reasoning in Multimodal Models

<!-- scope-note -->
> [!NOTE]
> **Not a full reproduction of the paper.** This environment keeps the paper's core problem at a reduced scale so it is easy to run. It measures an AI scientist's idea and how well it is carried out, not the full research loop.

| This paper | Scientist World, the framework this environment belongs to |
|:---:|:---:|
| <a href="https://arxiv.org/abs/2510.07632"><img alt="This paper on arXiv" src="https://img.shields.io/badge/arXiv-2510.07632-b31b1b?logo=arxiv&logoColor=white"></a> | <a href="https://arxiv.org/abs/2611.08478"><img alt="Scientist World on arXiv" src="https://img.shields.io/badge/arXiv-2611.08478-b31b1b?logo=arxiv&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world"><img alt="Scientist World code" src="https://img.shields.io/badge/Code-Scientist_World-181717?logo=github&logoColor=white"></a> <a href="https://github.com/zlab-princeton/scientist_world_cli"><img alt="Command line code" src="https://img.shields.io/badge/Code-Command_line-181717?logo=github&logoColor=white"></a> |

| **Paper ID** | [2510.07632](https://arxiv.org/abs/2510.07632) |
|:---|:---|
| **Domain** | Multimodal vision-language reasoning |
| **TL;DR** | The paper improves compositional image-caption matching by using group-level matching to create high-confidence pseudo-labels for test-time finetuning. |

## Summary

The paper studies grouped compositional reasoning benchmarks where images and captions differ in subtle relations, attributes, colors, or order. It argues that standard GroupScore can underestimate model capability and introduces GroupMatch to evaluate the best group-level assignment. Its main algorithm, Test-Time Matching, repeatedly induces matchings on the test set, keeps high-confidence pseudo-labels, and finetunes the model without external labels. The reproduction targets the MMVP-VLM/SigLIP-B16 setting from the paper's main table.

## Problem

Can a vision-language system correctly align images and captions in compositional reasoning benchmarks where each group contains visually or linguistically similar alternatives? The task is difficult because correct answers depend on binding attributes, relations, object identity, order, or viewpoint rather than recognizing isolated words or objects.

## The paper's method

The paper introduces Test-Time Matching (TTM), an unsupervised test-time adaptation procedure for compositional image-text matching. It also introduces GroupMatch as a group-level score that exposes capability hidden by stricter per-row and per-column evaluation.

## Key results of the paper

- On MMVP-VLM with SigLIP-B16, the paper reports raw GroupScore 22.96, SimpleMatch 81.48, and TTM 89.44.
- TTM improves over SimpleMatch by using iterative pseudo-label finetuning while preserving the no-external-label constraint.

## Run it

```bash
pip install sciworld
sw research 2510.07632 --mode innovate --agent claude-code
sw evaluate 2510.07632
```

## More

The full problem statement, method notes, evaluation protocol and reproduction log are in [DETAILS.md](DETAILS.md).

