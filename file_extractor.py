authorFile = open('no.txt', 'w', encoding='utf-8')
import argparse
import json
import shutil
from pathlib import Path
import logging

# Try to import ijson for streaming large JSON files. If it's not available we fall back to json.load
try:
    import ijson  # type: ignore
    HAS_IJSON = True
except Exception:
    HAS_IJSON = False


def iter_messages(json_path):
    """Yield message objects from a JSON export.

    Uses ijson if available to avoid loading entire file into memory.
    """
    json_path = Path(json_path)
    if HAS_IJSON:
        with json_path.open('r', encoding='utf-8') as f:
            for msg in ijson.items(f, 'messages.item'):
                yield msg
    else:
        with json_path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        for msg in data.get('messages', []):
            yield msg


def sanitize_filename(name: str) -> str:
    # simple sanitizer: remove path separators and trim
    return ''.join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip() or 'unknown'


def main():
    parser = argparse.ArgumentParser(description='Extract image attachments from a DiscordChatExporter JSON export')
    parser.add_argument('--json', '-j', type=Path, default=Path(__file__).resolve().parent / 'attv.json',
                        help='Path to the JSON export (default: ./attv.json next to this script)')
    parser.add_argument('--out-dir', '-o', type=Path, default=Path.cwd(), help='Directory to write extracted frames')
    parser.add_argument('--author-file', '-a', type=Path, default=Path('attachments') / 'no.txt',
                        help='Path to write author list (default: attachments/no.txt)')
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

    json_path = args.json
    out_dir = args.out_dir
    author_file_path = args.author_file

    if not json_path.exists():
        logging.error('JSON file not found: %s', json_path)
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    author_file_path.parent.mkdir(parents=True, exist_ok=True)

    frame = 0
    expected = 0

    with author_file_path.open('w', encoding='utf-8') as authorFile:
        for message in iter_messages(json_path):
            attachments = message.get('attachments', []) or []
            if attachments:
                first_attachment_url = attachments[0].get('url')
                if first_attachment_url and first_attachment_url.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                    expected += 1
                    try:
                        src = Path(first_attachment_url)
                        if not src.exists():
                            logging.warning('Source file missing, skipping: %s', src)
                            continue
                        extension = src.suffix.lstrip('.') or 'png'
                        new_filename = out_dir / f"frame{frame:04d}.{extension}"
                        shutil.copy(src, new_filename)
                        author_name = message.get('author', {}).get('name', 'unknown')
                        authorFile.write(f"{sanitize_filename(author_name)}\n")
                        frame += 1
                    except Exception as e:
                        logging.warning('Failed to process frame %d: %s', frame, e)

    logging.info('Extracted %d images', frame)
    logging.info('Expected %d images', expected)
    logging.info('Missing %d images', max(0, expected - frame))
    if expected:
        logging.info('Percentage: %.2f%%', (frame / expected) * 100)


if __name__ == '__main__':
    main()