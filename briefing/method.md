# Paper's Method

## Key Contribution

The paper introduces Test-Time Matching (TTM), an unsupervised test-time adaptation procedure for compositional image-text matching. It also introduces GroupMatch as a group-level score that exposes capability hidden by stricter per-row and per-column evaluation.

## Approach

For each group, the model computes all image-caption similarities. SimpleMatch selects the maximum-total matching within the group. TTM repeats this matching process over the test set: at each iteration it selects high-margin model-induced matchings as pseudo-labels, finetunes the same contrastive vision-language model on those pseudo-labels, and decays the confidence threshold to increase coverage.

For the reproduced MMVP-VLM/SigLIP-B16 setting, the paper uses group matching, a cosine threshold schedule from 2.0 to 0.1, 10 iterations, 20 epochs per iteration, AdamW with weight decay 0.05, cosine learning-rate decay with per-iteration restarts, and light resize/crop augmentation.

## Main Claims

Primary: matching-based evaluation and pseudo-labeling reveal and improve compositional reasoning ability in pretrained vision-language models without external supervision.

Secondary: iterative TTM improves standard GroupScore beyond SimpleMatch on 2x2 benchmarks, also works on 1xk benchmarks where GroupMatch does not change the metric, and extends to global matching without predefined groups.
