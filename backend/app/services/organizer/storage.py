from pathlib import Path
import shutil
from app.config import settings

class StorageService:

    def move_file(
        self,
        source,
        destination_folder,
        filename,
    ):

        relative_folder = destination_folder.strip("/\\")
        folder = Path(settings.PROCESSED_DIR) / relative_folder

        folder.mkdir(
            parents=True,
            exist_ok=True,
        )

        destination = folder / filename

        print("========== STORAGE ==========")
        print("Source      :", source)
        print("Folder      :", folder)
        print("Destination :", destination)
        print("=============================")

        shutil.copy2(
            source,
            destination,
        )
        print("Copied successfully:", destination.exists())

        return str(destination)