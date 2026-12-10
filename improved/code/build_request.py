"""Build the classifier request for one sampled user message.

Written from the paper (Chatterji et al., "How People Use ChatGPT", NBER Working Paper 34255,
September 2025). The authors did not publish their code. Line numbers ("PAPER line N") refer to
the text of the paper as saved by the census project; page numbers are those of the NBER PDF.

What the paper states:
- the prior 10 messages of the conversation are included as context (PAPER lines 376 to 377;
  Appendix B, PAPER lines 1863 to 1865: "up to the 10 preceding messages");
- each message is truncated to at most 5,000 characters (PAPER line 388);
- messages are first scrubbed of personal data by an internal tool, Privacy Filter (PAPER lines
  372 and 393), which is not specified: here an empty slot that passes the text through;
- the classifier prompt for work or non-work is Appendix A.1 (PDF p. 43), saved in
  ../prompts/work_nonwork.txt;
- the model is "gpt-5-mini" (PAPER line 391); snapshot and sampling settings are not stated.

What the paper does not state, and our choice here:
- how the prompt and the transcript are laid out in the request. Default "messages": the prompt
  as a system message, then the context and the target as chat messages. Alternative
  "transcript": one user message holding the transcript as text after the prompt.
- whether the target message counts within the 5,000 characters of truncation (we truncate the
  target too, since the paper says "each message").

Usage as a script (prints the request as JSON):
    python3 build_request.py CONVERSATION.json INDEX [--prompt PROMPT.txt] [--layout messages]
CONVERSATION.json is a list of {"role": "user" | "assistant", "content": "..."}; INDEX is the
position of the sampled user message in that list.
"""

import argparse
import json
import sys
from pathlib import Path

MODEL_NAME = "gpt-5-mini"  # PAPER line 391; snapshot and settings not stated
MAX_CONTEXT_MESSAGES = 10  # PAPER lines 376 to 377 and 1863 to 1865
MAX_CHARS = 5000  # PAPER line 388
DEFAULT_PROMPT = Path(__file__).resolve().parent.parent / "prompts" / "work_nonwork.txt"


def privacy_filter(text):
    """Empty slot for the authors' personal-data filter, Privacy Filter (PAPER lines 372, 393).

    The paper names an "internal LLM-based tool" and gives no specification, so it cannot be
    built. This slot passes the text through unchanged. Anyone with real messages must put a
    real filter here before any message leaves their machine.
    """
    return text


def truncate(text, max_chars=MAX_CHARS):
    """Keep the first max_chars characters (PAPER line 388)."""
    return text[:max_chars]


def load_prompt(path=None):
    path = Path(path) if path else DEFAULT_PROMPT
    return path.read_text(encoding="utf-8").strip()


def build_request(conversation, index, prompt_text, max_context=MAX_CONTEXT_MESSAGES,
                  max_chars=MAX_CHARS, layout="messages", model=MODEL_NAME):
    """Return the request for the user message at position `index` of `conversation`.

    conversation: list of dicts with keys "role" ("user" or "assistant") and "content".
    The context is up to `max_context` messages just before the target, of either role.
    """
    if not 0 <= index < len(conversation):
        raise IndexError("index outside the conversation")
    target = conversation[index]
    if target["role"] != "user":
        raise ValueError("the sampled message must be a user message")
    start = max(0, index - max_context)
    window = conversation[start:index + 1]
    cleaned = [{"role": m["role"],
                "content": truncate(privacy_filter(m["content"]), max_chars)}
               for m in window]
    if layout == "messages":
        messages = [{"role": "system", "content": prompt_text}] + cleaned
    elif layout == "transcript":
        lines = ["[%s]: %s" % (m["role"], m["content"]) for m in cleaned]
        messages = [{"role": "user", "content": prompt_text + "\n\n" + "\n".join(lines)}]
    else:
        raise ValueError("layout must be 'messages' or 'transcript'")
    return {"model": model, "messages": messages}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("conversation", help="JSON file: list of role and content dicts")
    ap.add_argument("index", type=int, help="position of the sampled user message")
    ap.add_argument("--prompt", default=None, help="prompt file (default: the A.1 prompt)")
    ap.add_argument("--layout", default="messages", choices=["messages", "transcript"])
    ap.add_argument("--max-context", type=int, default=MAX_CONTEXT_MESSAGES)
    ap.add_argument("--max-chars", type=int, default=MAX_CHARS)
    a = ap.parse_args(argv)
    conv = json.loads(Path(a.conversation).read_text(encoding="utf-8"))
    req = build_request(conv, a.index, load_prompt(a.prompt), a.max_context, a.max_chars, a.layout)
    json.dump(req, sys.stdout, indent=2, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
