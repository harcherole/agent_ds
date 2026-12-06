import subprocess
import sys


class PythonExecutor:

    @staticmethod
    def run(script_path):

        print("Python utilisé :")
        print(sys.executable)

        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True
        )

        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr
        }