import os


def get_files_info(working_directory, directory="."):
    full_path = os.path.abspath(os.path.join(working_directory, directory))
    abs_working_dir = os.path.abspath(working_directory)

    if not full_path.startswith(abs_working_dir):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(full_path):
        return f'Error: "{directory}" is not a directory'
    try:
        listfiles = []
        for file in os.listdir(full_path):
            fullfile = os.path.join(full_path, file)
            listfiles.append(
                f" - {fullfile}: file_size={os.path.getsize(fullfile)}, is_dir={os.path.isdir(fullfile)}"
            )

        return "\n".join(listfiles)
    except Exception as e:
        return f"Error listing files: {e}"
