# Windows build and Nexus review

## Run the application from source

Install 64-bit CPython 3.12 for Windows with Tcl/Tk, pip and the Python launcher. Extract the source into a writable folder outside X4. Open Command Prompt there.

```bat
py -3.12-64 -m unittest discover
py -3.12-64 app.py
```

The application uses the Python standard library. Keep all PNG files next to app.py.

## Build a fresh Windows executable

Run `build.cmd` from the repository root. It creates a local virtual environment, installs PyInstaller 6.14.2 from PyPI, runs the test suite, packages app.py and the PNG assets, and prints a SHA-256 digest. Internet access is needed for dependency installation. Use a clean checkout. The command replaces existing build output of the same name.

Output: `dist\X4_JCS_Converter_1.0.0.exe`

Test on Windows before distribution. Launch from a different directory and check the icons, language menu and selection preview. Use a disposable extensions copy for write tests. Verify the patch contents and confirm a cancelled overwrite leaves the existing patch intact.

## Original 1.0.0 submission

The original build reused the Windows bootloader, runtime and support files from the earlier 0.7 Beta Hotfix1 executable. A custom packaging step compiled the application with CPython 3.12.16, replaced its embedded application code and PNG assets, rebuilt the PyInstaller archive and updated the PE checksum. The earlier binary is not included. The fresh build above uses standard PyInstaller packaging and will produce a different binary. It has not been tested on Windows by the package preparer.

| Original local artifact | SHA-256 |
| --- | --- |
| X4_JCS_Converter_1.0.0.exe | `343abba87ebd83bef86d72e11cb70d0ad5126669cb12036aa2ce793e96092d08` |
| X4_JCS_Converter_1.0.0_Windows_x64.zip | `a8071e320210e4a59e031be859b270991aeebe64e758a86f1d4e835a1b2e91ed` |

For the original EXE only, run the following with CPython 3.12.16 in the source directory.

```text
python verify_original.py path/to/X4_JCS_Converter_1.0.0.exe
```

The verifier checks the expected hash before parsing, then compares the ten application modules and 23 PNG files without running the EXE. This comparison does not audit the bundled interpreter, bootloader or third-party components. Compare the uploaded archive hash separately to establish whether it matches the local release.

## Code map

- app.py, language.py, skyline.py and steam.py handle the interface, artwork and path discovery.
- jcs.py, ships.py and boron.py handle collision conversion and ship compatibility.
- patch.py builds and installs standard patches.
- repairs.py and vrofix.py implement optional corrections. Review the folder removal in vrofix.py before using the VRO fix.
