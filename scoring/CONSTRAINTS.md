# Scientist Constraints

## Model

Use the fixed pretrained `google/siglip-base-patch16-224` backbone for the `mmvp_vlm_siglip_b16_group` experiment. Switching to a larger model or an MLLM would confound the paper's claim, which is about test-time matching improvements on a given pretrained VLM.

## Data

Use only the MMVP-VLM images and captions downloaded by `scripts/download.sh`. Do not add extra image-caption corpora, human annotations, generated labels, or benchmark answer files beyond the group structure already present in the dataset.

## Evaluation

Report results through `scripts/evaluate.sh`, which reads a saved run artifact and writes `scoring/scores.json`. The strict GroupScore and GroupMatch definitions must remain unchanged.

## Compliance Checklist

- [ ] Model is `google/siglip-base-patch16-224`
- [ ] Dataset is the provided MMVP-VLM benchmark only
- [ ] No external labels or additional supervised data are used
- [ ] `scripts/evaluate.sh` writes the submitted `scoring/scores.json`
