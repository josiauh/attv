# addToTheVideo
Some Assembly Required

ATTV is a project that takes all of your images from a discord server and combines it all into one video!
It is HIGHLY suggested on channels like add-to-the-image

## guys what does it do
ATTV outputs a 30fps video for whatever! Make an animation with it for all i care!!

# Usage
To use this project you need a DiscordChatExporter JSON export (or an equivalent JSON) that contains a top-level "messages" array. Each message should look like this:

```json
{
    "messages": [
        {
            "author": {
                "name": "string",
                "avatarUrl": "path/to/avatar/on/disk.png"
            },
            "attachments": [
                {
                    "url": "path/to/attachment/on/disk.png"
                }
            ]
        }
    ]
}
```

Quick workflow:

- Run `user_extractor.py` to extract avatars referenced by messages.
- Run `file_extractor.py` to extract image attachments (these become the frames).
- Run `attachments/compile.py` to composite frames into `output.mp4` (this script depends on moviepy / Pillow / numpy).

See the "Examples" section below for exact commands.

## Requirements

- Python 3.8+ recommended
- The scripts use the following packages (install with pip):

    - moviepy
    - Pillow
    - numpy
    - ijson (optional but strongly recommended for very large JSON exports; enables streaming parsing)

You can install the basics with:

```bash
pip install moviepy Pillow numpy
# optional streaming parser for very large files:
pip install ijson
```

## Examples (Windows cmd)

Known-working extraction command for DCE CLI:
```cmd
DiscordChatExporter.Cli.exe export --media --reuse-media --media-dir audio --channel YOUR_CHANEL_ID -f Json --output attv
```

From the project root (where `atti.json` or your exported JSON lives):

- Extract frames and write author list:

```cmd
python file_extractor.py --json atti.json --out-dir frames --author-file attachments\no.txt
```

- Extract avatars into the `avatars` folder:

```cmd
python user_extractor.py --json atti.json --out-dir avatars
```

- Produce the final video (uses `attachments/compile.py` and moviepy). Run this after frames/avatars are prepared:

```cmd
python attachments\compile.py
```

Notes:
- All scripts accept absolute or relative paths via CLI flags. See `--help` for options.
- If you have a very large `atti.json`, install `ijson` to avoid loading the whole file into memory.