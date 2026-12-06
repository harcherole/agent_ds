import pandas as pd
from pathlib import Path


class DatasetExplorer:

    @staticmethod
    def load_file(filepath):
        filepath = Path(filepath)
        suffix = filepath.suffix.lower()
    
        if suffix == ".csv":
            try:
                # Tentative en UTF-8 standard
                return pd.read_csv(filepath, sep=None, engine="python", encoding="utf-8")
            except (UnicodeDecodeError, pd.errors.ParserError):
                # Fallback sur latin1 pour les fichiers encodés sous Windows/Excel FR
                return pd.read_csv(filepath, sep=None, engine="python", encoding="latin1")
    
        if suffix in [".xlsx", ".xls"]:
            return pd.read_excel(filepath)
    
        if suffix == ".parquet":
            return pd.read_parquet(filepath)
    
        raise ValueError(f"Format non supporté : {suffix}")

    @staticmethod
    def load_workspace(workspace):
        metadata = {}

        for file in Path(workspace).glob("*"):
            # Ignorer les dossiers ou fichiers cachés
            if file.is_dir() or file.name.startswith("."):
                continue

            try:
                df = DatasetExplorer.load_file(file)

                metadata[file.name] = {
                    "shape": df.shape,
                    "columns": list(df.columns),
                    "dtypes": {
                        k: str(v) for k, v in df.dtypes.items()
                    },
                }

            except Exception as e:
                metadata[file.name] = {"error": str(e)}

        return metadata