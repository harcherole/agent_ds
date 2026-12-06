from pathlib import Path
from datetime import datetime


class SaveArtifact:

    @staticmethod
    def create_run():

        run_name = datetime.now().strftime(
            "run_%Y%m%d_%H%M%S"
        )

        run_dir = Path("runs") / run_name

        run_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        return run_dir

    @staticmethod
    def save_text(
        run_dir,
        filename,
        content
    ):

        path = Path(run_dir) / filename

        path.write_text(
            str(content),
            encoding="utf-8"
        )

        return path

    @staticmethod
    def save_code(
        run_dir,
        code,
        filename="generated_code.py"
    ):

        path = Path(run_dir) / filename

        # suppression markdown
        code = code.replace("```python", "")
        code = code.replace("```", "")
        code = code.strip()

        path.write_text(
            code,
            encoding="utf-8"
        )

        return path

    @staticmethod
    def save_log(
        run_dir,
        content,
        filename="log.txt"
    ):

        path = Path(run_dir) / filename

        path.write_text(
            str(content),
            encoding="utf-8"
        )

        return path
