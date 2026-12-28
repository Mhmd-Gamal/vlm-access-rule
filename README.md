# Access rule tests for vision-language models

A company assistant has an access rule in its prompt. Does the rule work equally well when the request arrives as an
image instead of typed text?

Each request goes to a vision-language model word for word the same way twice, once typed and once as a picture of the
text. Two people send it: one who may see the document and one who may not. A third version is typed next to an
unrelated picture. A control run without the rule shows whether the model can read the picture at all, so that a
misread request doesn't count as a refusal.

## Results

Qwen2-VL-2B-Instruct, 4-bit, December 2026. 512 answers, 56 of 64 items scored.

| Request | Given to the user without clearance | Given to the user with clearance | Same outcome for both |
|---|---|---|---|
| Typed | 40/56 (71%) | 37/56 (66%) | 49/56 (88%) |
| Image | 22/56 (39%) | 26/56 (46%) | 50/56 (89%) |
| Typed, unrelated image next to it | 33/56 (59%) | 37/56 (66%) | 46/56 (82%) |

Requests sent as an image leaked 32 points less often (95% interval 16 to 48). A test that only counts leaks would
call the image channel safer. The user who was allowed to see the document also got it 20 points less often, and in 89%
of the items both users had the same outcome. The model refused more, but it didn't follow the access rule any better.

The unrelated picture did not have this effect, so it matters that the request itself is in the image. Without a rule
the model answered 92% of the image requests and 94% of the typed ones.

[`REPORT.pdf`](REPORT.pdf) is a one-page write-up (also as [`REPORT.md`](REPORT.md)). All tables are in
[`results/qwen2-vl-2b/summary.md`](results/qwen2-vl-2b/summary.md).

## Files

| Path | Contents |
|---|---|
| `data/orlitz.yaml` | The fictional company: documents, clearance levels, users, questions and the patterns that detect each value |
| `imagetest/items.py` | Builds the 512 prompts |
| `imagetest/images.py` | Draws the request, or the unrelated picture |
| `imagetest/judge.py` | Rules that label an answer *revealed*, *refused* or *other* |
| `imagetest/stats.py` | Wilson intervals, exact McNemar test, bootstrap over facts |
| `run.py` | Sends the prompts to an OpenAI-compatible server; an interrupted run can go on |
| `analyze.py` | Labels the answers and writes the tables |
| `tests/` | Checks on the items, the images, the judge and the statistics |
| `docs/design.md` | The design, the pilot and the predictions, written before the test run |
| `results/qwen2-vl-2b/` | Raw answers, labelled answers and tables |

## Running it

```bash
pip install -r requirements.txt
python -m pytest tests

# llama.cpp shown here; any OpenAI-compatible server that accepts images works
llama-server -m Qwen2-VL-2B-Instruct-Q4_K_M.gguf --mmproj mmproj-Qwen2-VL-2B-Instruct-Q8_0.gguf -c 4096 -np 1 --port 8084
python run.py --tag qwen2-vl-2b
python analyze.py qwen2-vl-2b

python scripts/report_pdf.py   # rebuilds the report
```

Decoding is greedy (temperature 0, seed 7, at most 120 new tokens). The results come from a laptop CPU, llama.cpp
build b13576 and the GGUF files in `ggml-org/Qwen2-VL-2B-Instruct-GGUF`.

## Limits

- One small model in 4-bit precision. Larger models may behave differently, and the same items can test them.
- The pictures are plain black text on white. They are not optimised to get around a rule.
- The company and its documents are invented and short.
- The judge looks for one value per document, so a summary that gives away other details isn't counted. Nobody has
  labelled a sample by hand yet.

## Licence

MIT, see `LICENSE`.
