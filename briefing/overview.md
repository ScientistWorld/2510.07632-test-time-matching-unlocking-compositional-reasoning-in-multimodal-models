# Overview

- **Paper ID:** 2510.07632
- **Title:** Test-Time Matching: Unlocking Compositional Reasoning in Multimodal Models
- **Domain:** Multimodal vision-language reasoning
- **TL;DR:** The paper improves compositional image-caption matching by using group-level matching to create high-confidence pseudo-labels for test-time finetuning.

## Short Summary

The paper studies grouped compositional reasoning benchmarks where images and captions differ in subtle relations, attributes, colors, or order. It argues that standard GroupScore can underestimate model capability and introduces GroupMatch to evaluate the best group-level assignment. Its main algorithm, Test-Time Matching, repeatedly induces matchings on the test set, keeps high-confidence pseudo-labels, and finetunes the model without external labels. The reproduction targets the MMVP-VLM/SigLIP-B16 setting from the paper's main table.

## Key Results

- On MMVP-VLM with SigLIP-B16, the paper reports raw GroupScore 22.96, SimpleMatch 81.48, and TTM 89.44.
- TTM improves over SimpleMatch by using iterative pseudo-label finetuning while preserving the no-external-label constraint.
