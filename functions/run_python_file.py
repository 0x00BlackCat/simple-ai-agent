import os
import subprocess


def run_python_file(working_directory, file_path, args=[]):
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    abs_working_dir = os.path.abspath(working_directory)

    if not full_path.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(full_path):
        return f'Error: File "{file_path}" not found.'
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        process = subprocess.run(
            ["python", file_path, *args],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=working_directory,
        )

        return_string = f"STDOUT: {process.stdout} STDERR: {process.stderr}"

        if process.returncode != 0:
            return_string += f" Process exited with code {process.returncode}"
        if not process.stdout and not process.stderr:
            return "No output produced"

        return return_string

    except Exception as e:
        return f"Error: executing Python file: {e}"
