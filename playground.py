"""Prompt playground: see tokens and effort levels in action.

Commands
  python playground.py tokens "Some text" ["More text" ...]
      Count tokens for each text (try English vs Hindi vs JSON vs code).

  python playground.py compare "Your prompt" --efforts low medium high --runs 2
      Run the same prompt at several effort levels, several times each,
      and save a Markdown report to results/ that you can screenshot and post.
      Newer Claude models have retired `temperature`; `effort` controls how
      much work (and how many tokens) the model spends on its answer.
      Levels: low, medium, high, xhigh, max (support varies by model).

  python playground.py context --pages 50
      Estimate how much of the context window a document of N pages uses.

Needs ANTHROPIC_API_KEY in a .env file (see .env.example).
"""
import argparse
import os
import time
from datetime import datetime
from pathlib import Path

from anthropic import Anthropic, BadRequestError
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("MODEL", "claude-haiku-5-5")
CONTEXT_WINDOW = int(os.getenv("CONTEXT_WINDOW", "200000"))  # check your model's docs
client = Anthropic()


def count_tokens(text: str, system: str | None = None) -> int:
    kwargs = {"model": MODEL, "messages": [{"role": "user", "content": text}]}
    if system:
        kwargs["system"] = system
    return client.messages.count_tokens(**kwargs).input_tokens


def cmd_tokens(texts: list[str]) -> None:
    print(f"Model: {MODEL}\n")
    print(f"{'tokens':>7}  {'chars':>6}  {'chars/token':>11}  text")
    for t in texts:
        n = count_tokens(t)
        print(f"{n:>7}  {len(t):>6}  {len(t) / max(n, 1):>11.2f}  {t[:60]!r}")
    print("\nNote: counts include a few tokens of message formatting overhead.")


EFFORT_LEVELS = ["low", "medium", "high", "xhigh", "max"]


def call(prompt: str, effort: str, system: str | None, max_tokens: int):
    kwargs = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
        "output_config": {"effort": effort},
    }
    if system:
        kwargs["system"] = system
    start = time.perf_counter()
    r = client.messages.create(**kwargs)
    text = "".join(b.text for b in r.content if b.type == "text").strip()
    return text, r.usage, r.stop_reason, time.perf_counter() - start


def cmd_compare(prompt: str, efforts: list[str], runs: int, system: str | None, max_tokens: int) -> None:
    lines = [
        f"# Effort test: {MODEL}",
        "",
        f"**Prompt:** {prompt}",
        f"**System:** {system or '(none)'}",
        f"**Runs per effort level:** {runs} · **max_tokens:** {max_tokens}",
        "",
    ]
    summary = []
    for effort in efforts:
        print(f"\n=== effort {effort} ===")
        outputs, out_tokens, latencies, cut_off = [], [], [], 0
        for i in range(runs):
            try:
                text, usage, stop, secs = call(prompt, effort, system, max_tokens)
            except BadRequestError as e:
                print(f"Request failed at effort '{effort}': {e.message}")
                print("This model may not support that effort level; try fewer levels or another MODEL in .env.")
                return
            outputs.append(text)
            out_tokens.append(usage.output_tokens)
            latencies.append(secs)
            cut_off += stop == "max_tokens"
            print(f"[run {i + 1}] ({usage.output_tokens} tokens, {secs:.1f}s, stop: {stop})\n{text}\n")
        unique = len(set(outputs))
        summary.append((effort, unique, sum(out_tokens) / runs, sum(latencies) / runs, cut_off))
        lines.append(f"## Effort {effort}  ({unique}/{runs} different answers)")
        lines += [f"{i + 1}. {o}" for i, o in enumerate(outputs)]
        lines.append("")

    lines += [
        "## Summary",
        "",
        "| Effort | Different answers | Avg output tokens | Avg latency (s) | Hit max_tokens |",
        "| --- | --- | --- | --- | --- |",
    ]
    lines += [f"| {e} | {u}/{runs} | {tok:.0f} | {lat:.2f} | {c}/{runs} |" for e, u, tok, lat, c in summary]

    Path("results").mkdir(exist_ok=True)
    out = Path("results") / f"compare_{datetime.now():%Y%m%d_%H%M%S}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[-(len(summary) + 3):]))
    print(f"\nSaved report: {out}")


def cmd_context(pages: int, words_per_page: int) -> None:
    sample = "The borrower shall repay the loan in equal monthly instalments. " * 40
    ratio = len(sample.split()) / count_tokens(sample)  # words per token, measured
    tokens = pages * words_per_page / ratio
    print(f"Measured ~{ratio:.2f} words per token on sample English text.")
    print(f"{pages} pages x {words_per_page} words ≈ {tokens:,.0f} tokens")
    print(f"That is {tokens / CONTEXT_WINDOW:.0%} of a {CONTEXT_WINDOW:,}-token context window.")
    print("Remember: the window holds input AND output, so leave room for the answer.")


def main() -> None:
    p = argparse.ArgumentParser(description="LLM prompt playground")
    sub = p.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("tokens", help="count tokens for one or more texts")
    t.add_argument("texts", nargs="+")

    c = sub.add_parser("compare", help="compare outputs across effort levels")
    c.add_argument("prompt")
    c.add_argument("--efforts", nargs="+", choices=EFFORT_LEVELS, default=["low", "medium", "high"])
    c.add_argument("--runs", type=int, default=2)
    c.add_argument("--system", default=None)
    c.add_argument("--max-tokens", type=int, default=1024)

    x = sub.add_parser("context", help="estimate context-window usage for a document")
    x.add_argument("--pages", type=int, default=50)
    x.add_argument("--words-per-page", type=int, default=500)

    a = p.parse_args()
    if a.cmd == "tokens":
        cmd_tokens(a.texts)
    elif a.cmd == "compare":
        cmd_compare(a.prompt, a.efforts, a.runs, a.system, a.max_tokens)
    else:
        cmd_context(a.pages, a.words_per_page)


if __name__ == "__main__":
    main()
