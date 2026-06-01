# Research Direction

## Research Problem

This benchmark is about improving compositional image-caption matching in grouped multimodal reasoning tasks under fixed pretrained-model and fixed-data conditions.

## Core Contribution

The paper's contribution is test-time use of image-caption assignment structure to improve a pretrained contrastive vision-language model without external supervision. Future work should remain in this approach family: extracting better test-time supervision or adaptation signals from the provided grouped image-caption candidates.

## Approach Scope

Scientists may change pseudo-label selection, thresholding, confidence estimation, losses, optimizer schedules, augmentation, or parameter-efficient adaptation, as long as the method remains a test-time adaptation or matching-based procedure over the fixed benchmark groups.

## Out of Bounds

Replacing the task with ordinary supervised finetuning, using hidden labels, adding external image-caption data, switching to a larger model, or using an MLLM as a separate judge is out of scope. Those changes would sidestep the paper's claim rather than improve it.
