# For macOS

`uv run pyinstaller tkinter_entrypoint.py --clean --name "Mnemosyne Journal" --windowed --icon MyIcon.icns --osx-bundle-identifier de.codessh.mnemosyne`

Specify version in `Info.plist` after compilation.

# For Windows

Before running pyinstaller, update the version information in the `file_version_info.txt` file to be up-to-date.

`uv run pyinstaller tkinter_entrypoint.py --clean --name "Mnemosyne Journal" --onefile --windowed --icon logo.ico --version-file file_version_info.txt`
