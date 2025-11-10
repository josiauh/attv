import argparse
import json
import shutil
from pathlib import Path
import logging

try:
    import ijson  # type: ignore
    HAS_IJSON = True
except Exception:
    HAS_IJSON = False


def iter_messages(json_path):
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
    return ''.join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip() or 'unknown_user'


def main():
    parser = argparse.ArgumentParser(description='Extract avatar images from JSON export')
    parser.add_argument('--json', '-j', type=Path, default=Path(__file__).resolve().parent / 'attv.json',
                        help='Path to the JSON export')
    parser.add_argument('--out-dir', '-o', type=Path, default=Path(__file__).resolve().parent / 'avatars',
                        help='Directory to write avatars')
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

    json_path = args.json
    out_dir = args.out_dir
    if not json_path.exists():
        logging.error('JSON file not found: %s', json_path)
        return

    out_dir.mkdir(parents=True, exist_ok=True)

    names = []

    for message in iter_messages(json_path):
        attachments = message.get('attachments', []) or []
        if attachments:
            first_attachment_url = attachments[0].get('url')
            if first_attachment_url and first_attachment_url.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                author = message.get('author', {})
                username = author.get('name', 'unknown_user')
                avatar_url = author.get('avatarUrl')
                if avatar_url and avatar_url.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                    names.append((username, avatar_url))

    extracted = 0
    for username, avatar_url in names:
        try:
            src = Path(avatar_url)
            if not src.exists():
                logging.warning('Avatar source missing for %s: %s', username, src)
                continue
            extension = src.suffix.lstrip('.') or 'png'
            safe_name = sanitize_filename(username)
            new_filename = out_dir / f"{safe_name}.{extension}"
            shutil.copy(src, new_filename)
            extracted += 1
        except Exception as e:
            logging.warning('Failed to process avatar for %s: %s', username, e)

    logging.info('Extracted %d avatars', extracted)


if __name__ == '__main__':
    main()