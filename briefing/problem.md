# Problem Definition

## Research Question

Can a vision-language system correctly align images and captions in compositional reasoning benchmarks where each group contains visually or linguistically similar alternatives? The task is difficult because correct answers depend on binding attributes, relations, object identity, order, or viewpoint rather than recognizing isolated words or objects.

## Why It Matters

These benchmarks expose failures that ordinary image-text retrieval or classification scores can hide. A good solution would make multimodal models more reliable when captions differ by subtle but semantically important compositional changes.

## Success Criteria

A successful system assigns the correct caption to each image within every evaluation group, improves over raw pretrained-model behavior, and does so without using any labels or extra supervised annotations. The system may look at every evaluation group's images and captions (unlabeled) before producing its scores, but it never learns which caption belongs to which image.
