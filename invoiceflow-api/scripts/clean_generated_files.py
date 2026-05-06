from pathlib import Path

from app.config import get_settings


if __name__ == "__main__":
    settings = get_settings()
    deleted = 0
    for folder in [settings.upload_dir, settings.generated_pdf_dir]:
        for file_path in Path(folder).glob("*"):
            if file_path.is_file() and file_path.name != ".gitkeep":
                file_path.unlink()
                deleted += 1
    print(f"Deleted {deleted} generated/uploaded files.")
