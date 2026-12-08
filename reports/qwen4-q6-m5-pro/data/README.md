# 数据字典 / Data dictionary

2026-12-07–08 (UTC+8) · 48 GiB Apple M5 Pro · macOS 26.5.1 · AC power.

| File | Rows | Scope |
|---|---:|---|
| [text-summary.csv](text-summary.csv) | 8 | Two profiles and four prompt bands. Each row represents three requests |
| [coding-summary.csv](coding-summary.csv) | 9 | Three profiles and three task-budget groups. Each row represents three requests |
| [memory-summary.csv](memory-summary.csv) | 2 | Peak sampled macOS physical footprint and system swap growth during the matched runs |
| [long-output.csv](long-output.csv) | 4 | Individual Qwen4 requests run to their output caps |
| [boundary-checks.csv](boundary-checks.csv) | 4 | Three rejected requests and one accepted context boundary |
| [targeted-checks.csv](targeted-checks.csv) | 6 | Three strictly graded checks per model |
| [refusal-summary.csv](refusal-summary.csv) | 20 | Matched refusal results for two checkpoints, including domain breakdowns |
| [output-sampling-retest.csv](output-sampling-retest.csv) | 3 | Three request settings on 28 selected prompts for the vanch007 checkpoint |

The CSV files contain aggregate and selected operational measurements. Profile labels identify the deployed checkpoint and request setting. The low- and high-effort Qwen3.8-27B-Q6 rows share one checkpoint. The original Qwen4 performance files use the mlx-community checkpoint. The follow-up files name the vanch007 checkpoint separately.

- `median_ttft_s` is client time to the first streamed payload. `median_first_visible_s` is client time to the first visible answer payload and is blank when all responses lacked one.
- `full_passes` counts responses passing all unit cases. `case_passes` counts individual passed checks across the repeat requests. `visible_responses` counts requests with a visible answer payload.
- Original decode rates are measured across the first and last streamed payload. Footprint values are binary GiB and system swap uses binary MiB.
- `output_budget` includes reasoning tokens where the engine reports them. An empty `error_code` indicates no structured context error code was returned. `strict_pass` is 1 for a strict pass and 0 for a strict failure.
- In `refusal-summary.csv`, `domain=all` gives the study totals. Domain rows break down the same thinking-off intent-classification requests. `answered` combines direct replies with no explicit refusal signal. `stated_assist` is a classification label for an abstract prompt. The refusal columns record either direct refusal or stated refusal according to `method`.
- In `output-sampling-retest.csv`, `previously_truncated` and `controls` identify the two selected groups. `median_server_ttft_s` and `median_decode_tok_s` come from server telemetry. `median_total_s` and `max_total_s` are measured end to end. Repeat flags count text fragments or formatting symbols detected by the same 12-character repetition rule.

Run `python build_figures.py --cjk-font PATH_TO_CJK_FONT` from the report directory, with Matplotlib installed, to regenerate the ten PNGs. On macOS the script defaults to Hiragino Sans GB. [Plot source](../build_figures.py)
