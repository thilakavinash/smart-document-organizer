class FolderBuilder:

    def build(
        self,
        gemini,
    ):

        if gemini.folder:

            folder = gemini.folder.strip("/\\")
            return folder if folder else "Uncategorized"

        return "Uncategorized"