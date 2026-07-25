from .models import OrganizationResult

from .folder_builder import FolderBuilder

from .filename_builder import FilenameBuilder

from .tag_builder import TagBuilder

from .storage import StorageService





class OrganizerService:



    def __init__(self):



        self.folder_builder = FolderBuilder()



        self.filename_builder = FilenameBuilder()



        self.tag_builder = TagBuilder()



        self.storage = StorageService()


    def process(
       self,
       context,
    ):

     gemini = context.artifacts.gemini

     folder = self.folder_builder.build(
        gemini
     )

     filename = self.filename_builder.build(
        gemini,
        context.document.filename,
     )

     tags = self.tag_builder.build(
         gemini
     )

     destination = self.storage.move_file(
         context.document.file_path,
         folder,
         filename,
     )
     print("\n===== ORGANIZER =====")
     print("Original :", context.document.file_path)
     print("Folder   :", folder)
     print("Filename :", filename)
     print("Moved To :", destination)
     print("=====================\n")

     result = OrganizationResult(
 
         folder=folder,
 
         filename=filename,

         destination=destination,

         tags=tags,

         moved=True,

     )

     context.artifacts.organization = result

     return result