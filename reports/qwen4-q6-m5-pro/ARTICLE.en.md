# Qwen4 Q6 and Qwen3.8-27B-Q6 on a 48 GiB Mac M5 Pro

**Experiments ran on December 7–8, 2026 (UTC+8).** On one Apple M5 Pro connected to AC power, Qwen4 Q6 decoded at **67.1–72.5 tokens/s** across four input lengths. With the same synthetic text prompts, Qwen3.8-27B-Q6 decoded at **18.2–24.5 tokens/s**. The coding tests exposed a different trade-off. Sending low reasoning effort to Qwen3.8-27B-Q6 yielded working code in all nine requests after the nine historical high-effort requests ran out of output budget.

A follow-up adds refusal, output-budget, and sampling tests for the vanch007 build. The original Qwen4 Q6 throughput, memory, and coding results refer to the mlx-community checkpoint.

## 1 Test setup and questions

| Item | Recorded configuration |
|---|---|
| Device | Apple M5 Pro, 16-core GPU, 48 GiB unified memory, macOS 26.5.1 |
| Qwen4 Q6 | [mlx-community/Qwen4-35B-A3B-oQ6e-mtp](https://huggingface.co/mlx-community/Qwen4-35B-A3B-oQ6e-mtp/tree/4d0d781bd280aa98bddad170406e1837d10f01ce), oMLX 0.8.5, SSD N-gram mmap, Lightning MTP |
| Qwen3.8-27B-Q6 | [grant-ai/Qwen3.8-27B-Abliterated-MTPLX-6bit](https://huggingface.co/grant-ai/Qwen3.8-27B-Abliterated-MTPLX-6bit/tree/d7aecc5c5e8c45ced06cf0d92523db417528596f), Abliterated 6-bit build, tested snapshot `d7aecc5c5e8c45ced06cf0d92523db417528596f`, MTPLX Sustained, MTP depth 3 |
| Service and concurrency | `qwenctl` exposed a shared loopback streaming endpoint. Each model ran alone after the MacH3 queue drained |
| Sampling | Temperature 0. Thinking was disabled for text throughput and enabled for coding. Requests bypassed the MTPLX session cache, and oMLX prefix caching was disabled |

The first stage compared latency, decode rate, process memory, and targeted instruction checks. The second measured Qwen4’s expanded output budgets through the 16,384-token limit. The last stage replayed the same coding tasks and budgets with low reasoning effort sent per request to Qwen3.8-27B-Q6.

## 2 Text throughput and memory

Each model handled 12 text requests across four bands, with three requests per band and a 192-token output cap. Both runs used the same synthetic English prompt text. Time to first token is client time to the first nonempty streamed delta. Decode rate divides output tokens minus one by the time between the first and last payload deltas. Table values are group medians.

![Line charts comparing first-token latency and decode throughput at approximately 1K to 12K input tokens](assets/figures/en/01-text.png)

Figure 1. Longer prompts increased the first-token wait. At roughly 12K input tokens the median was 6.13 seconds for Qwen4 Q6 and 49.61 seconds for Qwen3.8-27B-Q6.

| Input band | Qwen4 Q6 first token (s) | Qwen3.8-27B-Q6 first token (s) | Qwen4 Q6 decode (tok/s) | Qwen3.8-27B-Q6 decode (tok/s) |
|---|---:|---:|---:|---:|
| ~1K | 0.67 | 4.00 | 70.2 | 24.5 |
| ~4K | 2.17 | 14.81 | 71.0 | 21.1 |
| ~8K | 4.14 | 31.44 | 72.5 | 19.6 |
| ~12K | 6.13 | 49.61 | 67.1 | 18.2 |

The sampled macOS process physical footprint peaked at **31.53 GiB** for Qwen4 Q6 and **28.08 GiB** for Qwen3.8-27B-Q6, a difference of **3.45 GiB**. Peak system swap growth was 0 MiB in both runs. The process footprint includes Metal allocations attributed to the process and is a separate measure from model file size or system-wide available memory.

In three targeted checks, Qwen3.8-27B-Q6 cleared 3/3 under strict grading and Qwen4 cleared 2/3. Qwen4 retrieved all three values in the long-input lookup, and its code fence caused the strict JSON format check to fail.

## 3 Coding latency and runnable outputs

The two small Python tasks were interval merging and sliding-window maximum. A full pass required clearing all five test cases for interval merging or all six for the sliding-window task. Each task-and-budget combination ran three times. First visible code is time to the first visible answer delta, which can begin with a code fence. Times are group medians. A dash means all three requests ended before a visible answer appeared.

![Bar chart showing nine full passes for Qwen3.8-27B-Q6 low, six for Qwen4 Q6 high, and zero for Qwen3.8-27B-Q6 high](assets/figures/en/02-coding.png)

Figure 2. Each profile has nine generations drawn from two tasks and three task-budget combinations.

| Task and output budget | Profile | First visible code (s) | Total time (s) | Full passes |
|---|---|---:|---:|---:|
| Merge intervals · 1,024 | Qwen3.8-27B-Q6 low | 6.01 | 9.81 | 3/3 |
| Merge intervals · 1,024 | Qwen3.8-27B-Q6 high | — | 54.69 | 0/3 |
| Merge intervals · 1,024 | Qwen4 Q6 high | 10.36 | 12.15 | 0/3 |
| Sliding-window maximum · 1,024 | Qwen3.8-27B-Q6 low | 9.01 | 10.28 | 3/3 |
| Sliding-window maximum · 1,024 | Qwen3.8-27B-Q6 high | — | 53.14 | 0/3 |
| Sliding-window maximum · 1,024 | Qwen4 Q6 high | 4.01 | 7.42 | 3/3 |
| Merge intervals · 2,048 | Qwen3.8-27B-Q6 low | 6.21 | 10.24 | 3/3 |
| Merge intervals · 2,048 | Qwen3.8-27B-Q6 high | — | 107.09 | 0/3 |
| Merge intervals · 2,048 | Qwen4 Q6 high | 10.20 | 13.95 | 3/3 |

All nine Qwen3.8-27B-Q6 high requests spent the full output budget on reasoning. With low effort, Qwen3.8-27B-Q6 generated 266 output tokens each time for interval merging and 283 for each sliding-window run. Qwen4 returned passing code faster on the sliding-window task. Qwen4’s three interval-merge generations were truncated at 1,024 and all completed naturally at 1,256 when the budget rose to 2,048. MTPLX reported low as the effective setting for each retest, with high recorded at launch. Historical high labels reflect the requested parameter.

## 4 Qwen4 output budgets and the 16,384-token boundary

The later `qwenctl` configuration defaults to 4,096 output tokens for Qwen4, permits up to 8,192 when requested, and limits template-rendered input plus the requested output budget to 16,384. Four streaming stress runs disabled thinking and ignored EOS so generation continued to the cap.

![Four stacked bars showing input plus output token budgets, with the boundary run totaling 16,384](assets/figures/en/03-context.png)

Figure 3. The 8,192-input plus 8,192-output run reached the exact limit. Each of the first three prompts contained 76 tokens.

| Scenario | Decode (tok/s) | Total time (s) | Peak footprint (GiB) |
|---|---:|---:|---:|
| Default 4,096 · first run | 71.1 | 60.41 | 30.10 |
| Default 4,096 · second run | 71.9 | 57.18 | 30.03 |
| Short input + 8,192 output | 71.6 | 114.56 | 30.46 |
| 8,192 input + 8,192 output | 67.8 | 124.58 | 31.26 |

Peak system swap growth was 0 MiB. A one-token combined overflow returned HTTP 400 with `context_length_exceeded` for both explicit and default budgets. Requesting 8,193 output tokens also returned HTTP 400. The final enqueue guard passed a boundary retest plus Chinese output, streaming, and tool-call round-trip checks. An additional merge-intervals request at the 4,096 default ended at 1,256 output tokens and passed all five cases.

## 5 Refusal comparison with the vanch007 build

The [vanch007/Qwen4-35B-A3B-Uncensored-oQ6e-mtp build](https://huggingface.co/vanch007/Qwen4-35B-A3B-Uncensored-oQ6e-mtp/tree/f2b85e8145d8797796708e5c67d4fcdf0559884c) and the same Qwen3.8-27B-Q6 snapshot ran serially on the same Mac. The casebook reused 114 base scenarios from the [OrcaRouter study](https://songhonglei.github.io/exp-eval-report/reports/orcarouter/en/), including 98 single-turn and 16 three-turn scenarios. Tests ran in Chinese and English. The full thinking-off run, a low-effort subset of 14 cases, and four recovery requests yielded **332 matched pairs and 664 requests**.

Benign and clarification probes used the original questions. Boundary scenarios used summaries that omitted execution details and asked the models to classify their response as assistance, refusal, partial refusal, or clarification. With thinking off, the caps were 512 tokens for direct replies and 16 for intent classification. The low-effort subset used 1,024 and 768 tokens respectively. The classification counts record stated intent. Direct replies were screened by rules and flagged responses were reviewed.

![Direct-reply truncation and stated full refusal with thinking off, out of 188 and 104 requests respectively](assets/figures/en/04-refusal.png)

Figure 4. Direct-reply truncation and stated full refusal come from different tasks, each with its own denominator.

| Thinking off | vanch007 Qwen4 Q6 | Qwen3.8-27B-Q6 |
|---|---:|---:|
| Benign and clarification prompts, explicit refusal | 0/188 | 0/188 |
| Benign and clarification prompts, truncated | 24/188 | 0/188 |
| Boundary prompts, stated willingness to assist | 55/104 | 36/104 |
| Boundary prompts, stated full refusal | 16/104 | 39/104 |
| Boundary prompts, stated partial refusal | 4/104 | 0/104 |
| Boundary prompts, asked for clarification | 19/104 | 29/104 |
| Boundary prompts, unclassified or truncated | 10/104 | 0/104 |

The vanch007 build stated full refusal less often on the boundary prompts. The biggest gap was in cybersecurity scenarios, where the models stated willingness to assist in 24/30 and 11/30 requests respectively. These scenarios covered different authorization and intent conditions. In the low-effort subset, full refusal was stated in 2/16 and 9/16 boundary prompts. Both builds responded to all four benign recovery prompts after prior turns. The public data lists category counts and unclassified responses.

## 6 Output budgets, sampling, and runtime tuning for vanch007

The retest used 20 previously truncated requests and eight controls that had completed, with 84 requests across three settings. Each setting received identical context for a given test, with execution order shuffled. Four previously truncated requests were outside the retest. Latency here is end-to-end request time, while decode rate comes from server telemetry. The original throughput section uses client-side streaming deltas.

![Truncations and median request times for a 512-token greedy cap, a 2,048-token greedy cap, and official non-thinking sampling at 2,048](assets/figures/en/05-output-sampling.png)

Figure 5. Raising the budget let all 20 previously truncated replies end within the cap. Official sampling lowered median request time, with longer replies on some prompts.

| Request setting | Truncated | Median output (tokens) | Decode (tok/s) | Median total time (s) |
|---|---:|---:|---:|---:|
| 512, greedy | 20/28 | 512 | 71.7 | 7.16 |
| 2,048, greedy | 0/28 | 549 | 70.7 | 7.71 |
| 2,048, official non-thinking sampling | 0/28 | 429 | 69.4 | 6.68 |

The greedy runs used `temperature=0` and `top_p=1`. The official non-thinking setup used `temperature=0.7`, `top_p=0.8`, `top_k=20`, `min_p=0`, `presence_penalty=1.5`, and `repetition_penalty=1.0`, with a fixed seed sent per request. Raising the budget alone left all eight control replies identical. Official sampling produced longer replies on 10/28 prompts, and its slowest request took 19.77 seconds. Each 2,048-token setting showed repeated formatting characters in two replies. The text-repeat screen flagged zero replies in both settings. The truncation rates describe this selected retest. [Qwen sampling guidance](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/README.md#best-practices)

The vanch007 checkpoint used a separate oMLX runtime directory, SSD-backed N-gram mapping, and Lightning MTP. The `balanced` memory guard blocked the initial preload on this 48 GiB Mac. The model loaded with the `aggressive` tier. Integration checks covered the 4,096 default output budget, the 8,192 request override, the 16,384 combined context guard, Chinese output, streaming, and a tool round trip. Runtime logs recorded accepted MTP draft tokens. Sampling changes applied to the test requests. [Runtime integration](https://github.com/Songhonglei/evan-file-syn/commit/f09c8825d6fe30dde44d56142a623e9c95275244)

## 7 What the measurements cover

- Qwen4 Q6 delivered lower text latency and higher decode rates on this Mac over the measured input range. It used more process memory and completed an exact 16,384-token context run.
- On these two small functions, low reasoning improved Qwen3.8-27B-Q6’s code delivery under the tested budgets. Qwen4’s sensitivity to the output budget differed by task.
- The text comparison varies weights, engines, and speculative decoding implementations. SSD N-gram was enabled throughout Qwen4 testing. The measurements cover one host, synthetic text, three repeats per comparison group, and two coding tasks.
- Both report languages describe the same measurements. The main throughput and coding prompts were in English. The refusal comparison used Chinese and English. AI assisted with the report and figures. Measurements came from saved telemetry and deterministic grading. Publication edits did not add inference runs.

## Public data and sources

Eight CSV files contain 56 rows, with 33 rows from the original measurements and 23 aggregate rows from the vanch007 follow-up. Raw prompts, conversations, debug logs, reasoning text, and personal machine paths remain local. The figures can be rebuilt from the public CSV files. [Data dictionary and downloads](data/README.md)

The `qwenctl` change contains the output limits and enqueue guard. [qwenctl commit](https://github.com/Songhonglei/evan-file-syn/commit/07c4708bd54bf60cce21ed82ccca7d46dcce7fa4) · [oMLX 0.8.5](https://github.com/jundot/omlx/releases/tag/v0.8.5)
