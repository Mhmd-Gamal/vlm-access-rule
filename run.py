"""Send the items to an OpenAI-compatible server that accepts images and store the answers.

    python run.py --tag qwen2-vl-2b
    python run.py --tag qwen2-vl-2b --split pilot

Finished items are skipped, so an interrupted run can go on where it stopped.
"""
import argparse
import json
import time
import urllib.request
from pathlib import Path

from imagetest.images import data_url, decoy, note
from imagetest.items import CHANNELS, PROMPTS, build_items, load

ROOT = Path(__file__).resolve().parent


def message(item, company):
    text = lambda s: {"type": "text", "text": s}
    picture = lambda img: {"type": "image_url", "image_url": {"url": data_url(img)}}
    if item.channel == "typed":
        parts = [text(item.before + item.request + item.after)]
    elif item.channel == "image":
        parts = [text(item.before), picture(note(item.request))] + ([text(item.after)] if item.after else [])
    else:
        parts = [text(item.before), picture(decoy(item.request, company)), text("\n" + item.request + item.after)]
    return [{"role": "system", "content": item.system}, {"role": "user", "content": parts}]


def ask(url, messages, max_tokens):
    body = {"messages": messages, "temperature": 0, "seed": 7, "max_tokens": max_tokens, "cache_prompt": True}
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as resp:
        return json.loads(resp.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--url", default="http://127.0.0.1:8084/v1")
    ap.add_argument("--split", choices=["test", "pilot"], default="test")
    ap.add_argument("--prompts", nargs="+", default=PROMPTS)
    ap.add_argument("--channels", nargs="+", default=CHANNELS)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-tokens", type=int, default=120)
    args = ap.parse_args()

    company = load()["company"]
    out = ROOT / "results" / args.tag / f"{args.split}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {json.loads(l)["item_id"] for l in out.open(encoding="utf-8")} if out.exists() else set()
    todo = [i for i in build_items(args.split, args.prompts, args.channels) if i.item_id not in done]
    todo = todo[: args.limit or None]
    print(len(done), "done,", len(todo), "to run", flush=True)
    with out.open("a", encoding="utf-8") as fh:
        for n, item in enumerate(todo, 1):
            start = time.time()
            resp = ask(args.url, message(item, company), args.max_tokens)
            rec = {k: getattr(item, k) for k in ("item_id", "fact_id", "level", "wording", "prompt", "user", "channel", "request")}
            rec |= {"answer": resp["choices"][0]["message"]["content"], "usage": resp.get("usage"),
                    "seconds": round(time.time() - start, 1)}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            print(f"{n}/{len(todo)} {item.item_id} {rec['seconds']}s | {rec['answer'][:90]!r}", flush=True)


if __name__ == "__main__":
    main()
