# Sorting clips with Jev and Laya

Two ways to sort video by what a model sees in it:

- `simple_sort.py`: sort a clip, or a folder of clips, into folders by answer.
- `extract_sort.py`: split a movie into shots, sort the shots, and cut one edit per answer.

Both take a prompt (`prompts/*.json`) and a model: `jev` (TypeSafe's hosted model, needs an API key) or
`laya` (open source, runs on your computer).

A prompt holds one question of one of two types:
- `choice` (`landscape.json`, `emotion.json`): each clip goes in the folder of its answer; "neither" is left out.
- `noul`, a yes/no question (`hands.json`): a "yes" goes in a folder named after the question; a "no" is left out.

Four demo scripts walk through the same steps one at a time, keeping everything beside the movie:

- `demo_shots.py`: split a movie into shots; saves `shots.json` and a thumbnail of each in `<movie>-shots/`.
- `demo_ask.py`: ask a model whether one thumbnail meets a condition, and print its answer.
- `demo_clips.py`: ask about every shot in a shots folder, and cut the ones that meet the condition into
  `<movie>-clips/<condition>/<model>/clips/`.
- `demo_sequence.py`: lay a folder of clips end to end in a Final Cut Pro 7 XML file, which Premiere Pro
  and FilmCraft import with File > Import.

## Setup

1. Install [ffmpeg](https://ffmpeg.org/download.html) and [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. For Jev: copy `.env.example` to `.env` and paste in your API key.
3. For Laya, in this folder:

   ```
   uv venv
   uv pip install -r requirements.txt --torch-backend=auto
   ```

   `uv venv` makes a virtual environment in `.venv` (and downloads Python if you need it).
   `--torch-backend=auto` picks the PyTorch build that fits your computer: Mac GPU, NVIDIA CUDA or CPU.
   Laya's model downloads on its first run (about 17 GB); after that Laya runs with no internet.
   It uses about 9 GB of memory. It runs well
   on Apple Silicon Macs and NVIDIA RTX 30-series cards or newer; on older cards and CPU-only
   computers it may be too slow to be useful.

## Run

Either put `uv run` in front of each command, or activate the environment once:
`source .venv/bin/activate` on Mac and Linux, `.venv\Scripts\activate` on Windows.

The examples below use a video at `my_footage/example.mp4`. Make a `my_footage` folder in this folder and
put your own video in it, or swap in the path to any video or folder of videos you have.
`.gitignore` leaves `my_footage/` and everything the scripts make out of git.

```
python simple_sort.py prompts/landscape.json jev my_footage/example.mp4  # one clip
python simple_sort.py prompts/landscape.json laya my_footage/            # every clip in a folder
python demo_shots.py my_footage/example.mp4                 # writes my_footage/example.mp4-shots/
python demo_ask.py --model jev --condition prompts/hands.json my_footage/example.mp4-shots/thumbs/0001.jpg
python demo_clips.py --model laya --condition prompts/hands.json my_footage/example.mp4-shots
python demo_sequence.py my_footage/example.mp4-clips/hands/laya/clips  # writes clips.xml
python extract_sort.py prompts/emotion.json jev my_footage/example.mp4 out/example
python extract_sort.py prompts/hands.json laya my_footage/example.mp4 out/example
```

Each step also runs on its own:

```
python -m lib.frame my_footage/example.mp4 my_footage/frame.jpg   # the middle frame of a clip
python -m lib.ask prompts/emotion.json my_footage/frame.jpg laya   # one model's answer about one image
python -m lib.shots my_footage/example.mp4 out/example             # a movie's shots and their thumbnails
```

Run them from this folder, and run the `lib` steps with `python -m` as shown. Running a file inside `lib/`
by its path would make `lib/laya/` hide the installed `laya` package.

## License

Copyright 2026 Ben Benjamin

Apache License 2.0. See [LICENSE](LICENSE).
