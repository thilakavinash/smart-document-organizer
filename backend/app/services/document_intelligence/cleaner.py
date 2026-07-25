class OCRCleaner:

    def clean(self, text: str):

        text = text.replace("  ", " ")

        text = text.replace("\t", " ")

        while "\n\n" in text:

            text = text.replace("\n\n", "\n")

        return text.strip()