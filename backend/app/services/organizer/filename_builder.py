import re
from pathlib import Path


class FilenameBuilder:

    def build(
        self,
        gemini,
        original_filename,
    ):

        document = gemini.document_type.replace(" ", "_")

        name = (
                gemini.fields.get("person_name")
                or gemini.fields.get("customer_name")
                or gemini.fields.get("name")
                or "Unknown"
                )

        filename = f"{document}_{name}"

        filename = re.sub(r'[<>:"/\\\\|?*]', "", filename)

        extension = Path(original_filename).suffix

        return filename + extension