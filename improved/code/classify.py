"""Call the classifier and read its answer as a work label.

Written from the paper (Chatterji et al., "How People Use ChatGPT", NBER Working Paper 34255,
September 2025). The authors did not publish their code.

- call_model: a stub. The paper names the model "gpt-5-mini" (PAPER line 391) but not the
  snapshot or the sampling settings, and the model is a paid service not used here. The stub
  raises, so no run can pass for a real one.
- parse_label: the prompt says "the only acceptable responses are 1 and 0" (Appendix A.1, PDF
  p. 43, PAPER lines 1381 to 1383). "1" means likely part of work, "0" likely not part of work.
  Any other answer is returned as missing (None). Surrounding white space is ignored (our
  choice: the paper does not say how answers were cleaned or how invalid answers were handled).

Usage as a script: python3 classify.py ANSWER  (prints the label, or "missing").
"""

import sys

WORK = 1      # "(1) likely part of work"
NON_WORK = 0  # "(0) likely not part of work"


class ModelNotAvailable(RuntimeError):
    pass


def call_model(request):
    """Stub for the classifier call."""
    raise ModelNotAvailable(
        "not available: gpt-5-mini, snapshot and settings not stated (PAPER line 391)")


def parse_label(text):
    """Return 1 or 0 for an acceptable answer, None for anything else."""
    if text is None:
        return None
    s = str(text).strip()
    if s == "1":
        return WORK
    if s == "0":
        return NON_WORK
    return None


def classify(request):
    """Request to label. Raises ModelNotAvailable until call_model is filled in."""
    return parse_label(call_model(request))


if __name__ == "__main__":
    lab = parse_label(sys.argv[1] if len(sys.argv) > 1 else None)
    print("missing" if lab is None else lab)
