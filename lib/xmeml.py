"""Write a sequence of clips as Final Cut Pro 7 XML, which Premiere Pro and FilmCraft import.

In: the sequence's name and its clips, in order, each a dict:
  {"path": Path, "frames": 142, "timebase": 24, "ntsc": False, "width": 1440, "height": 1080,
   "channels": 2, "sample_rate": 48000}   (channels is 0 for a clip with no sound)
Out: the XML text. Each clip's video goes on V1 and its sound on A1 (left) and A2 (right), linked
to the video. The clips point at the files where they are; nothing is copied.
"""
import xml.etree.ElementTree as ET


# --- Steps --------------------------------------------------------------------

def add(parent: ET.Element, tag: str, text=None, **attrs) -> ET.Element:
    """A new child element, with text if given."""
    element = ET.SubElement(parent, tag, attrs)
    if text is not None:
        element.text = str(text)
    return element


def add_rate(parent: ET.Element, clip: dict) -> None:
    """The frame rate: 24, 25, 30 ..., with ntsc TRUE for the 1000/1001 rates such as 29.97."""
    rate = add(parent, "rate")
    add(rate, "timebase", clip["timebase"])
    add(rate, "ntsc", "TRUE" if clip["ntsc"] else "FALSE")


def add_file(parent: ET.Element, n: int, clip: dict, described: set) -> None:
    """The media file: described in full the first time, then referred to by its id."""
    file_id = f"file-{n}"
    if file_id in described:
        add(parent, "file", id=file_id)
        return
    described.add(file_id)
    file = add(parent, "file", id=file_id)
    add(file, "name", clip["path"].name)
    add(file, "pathurl", clip["path"].resolve().as_uri())
    add_rate(file, clip)
    add(file, "duration", clip["frames"])
    media = add(file, "media")
    video = add(add(media, "video"), "samplecharacteristics")
    add(video, "width", clip["width"])
    add(video, "height", clip["height"])
    if clip["channels"]:
        audio = add(media, "audio")
        sound = add(audio, "samplecharacteristics")
        add(sound, "depth", 16)
        add(sound, "samplerate", clip["sample_rate"])
        add(audio, "channelcount", clip["channels"])


def add_links(item: ET.Element, n: int, channels: int, index: int) -> None:
    """Link a clip's video and sound together, so they move as one in the editor."""
    parts = [(f"clipitem-{n}", "video", 1)] + [(f"clipitem-{n}-a{c}", "audio", c)
                                               for c in range(1, channels + 1)]
    for ref, kind, track in parts:
        link = add(item, "link")
        add(link, "linkclipref", ref)
        add(link, "mediatype", kind)
        add(link, "trackindex", track)
        add(link, "clipindex", index)
        if kind == "audio":
            add(link, "groupindex", 1)


def add_clipitem(track: ET.Element, item_id: str, n: int, clip: dict, start: int,
                 described: set) -> ET.Element:
    """One clip on a track, starting at frame `start` of the sequence and using the whole file."""
    item = add(track, "clipitem", id=item_id)
    add(item, "name", clip["path"].name)
    add(item, "duration", clip["frames"])
    add_rate(item, clip)
    add(item, "start", start)
    add(item, "end", start + clip["frames"])
    add(item, "in", 0)
    add(item, "out", clip["frames"])
    add_file(item, n, clip, described)
    return item


# --- Run ----------------------------------------------------------------------

def to_xml(name: str, clips: list[dict]) -> str:
    """The clips, one after another, as a Final Cut Pro 7 XML sequence."""
    first, length = clips[0], sum(clip["frames"] for clip in clips)
    root = ET.Element("xmeml", version="4")
    sequence = add(root, "sequence", id="sequence-1")
    add(sequence, "name", name)
    add(sequence, "duration", length)
    add_rate(sequence, first)
    media = add(sequence, "media")

    # 1. The video track, and the sequence's picture size (from the first clip)
    video = add(media, "video")
    size = add(add(video, "format"), "samplecharacteristics")
    add(size, "width", first["width"])
    add(size, "height", first["height"])
    v1 = add(video, "track")

    # 2. One audio track per sound channel: A1 left, A2 right
    audio = add(media, "audio")
    tracks = [add(audio, "track") for _ in range(max(clip["channels"] for clip in clips))]

    # 3. The clips, end to end
    start, described = 0, set()
    for n, clip in enumerate(clips, 1):
        item = add_clipitem(v1, f"clipitem-{n}", n, clip, start, described)
        add_links(item, n, clip["channels"], n)
        for c in range(1, clip["channels"] + 1):
            sound = add_clipitem(tracks[c - 1], f"clipitem-{n}-a{c}", n, clip, start, described)
            source = add(sound, "sourcetrack")
            add(source, "mediatype", "audio")
            add(source, "trackindex", c)
            add_links(sound, n, clip["channels"], n)
        start += clip["frames"]

    ET.indent(root, space=" ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + ET.tostring(root, "unicode")
