"""Turn one model answer into the folder its clip goes in, or None to skip the clip.

In: the question's name and its answer in Jev's shape, from either model:
  choice: {"type": "choice", "choice": "joy", "confidence": 0.8, ...}
  noul:   {"type": "noul", "noul": 0.93}   (how likely the answer is yes, 0 to 1)
Out: a folder name, or None.
  choice: the chosen answer, unless it is "neither".
  noul:   the question's name when the answer is yes; a no is skipped.
"""


# --- Settings -----------------------------------------------------------------

SKIP = "neither"   # a choice answer that gets no folder
YES = 0.75          # a noul answer at or above this counts as yes


# --- Steps --------------------------------------------------------------------

def folder_for(question: str, answer: dict) -> str | None:
    """The folder this answer's clip goes in, or None to leave the clip out."""
    if answer["type"] == "noul":
        return question if answer["noul"] >= YES else None
    return None if answer["choice"] == SKIP else answer["choice"]


def describe(answer: dict) -> str:
    """The answer in a few words, for printing: "joy (0.80)" or "yes (0.93)"."""
    if answer["type"] == "noul":
        return f"{'yes' if answer['noul'] >= YES else 'no'} ({answer['noul']:.2f})"
    return f"{answer['choice']} ({answer['confidence']:.2f})"
