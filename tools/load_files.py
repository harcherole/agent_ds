from pathlib import Path


class LoadFiles:

    @staticmethod
    def get_files(workspace="workspace"):

        files = []

        for file in Path(workspace).iterdir():

            if file.is_file():

                files.append(str(file))

        return files