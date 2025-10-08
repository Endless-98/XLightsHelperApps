from cx_Freeze import setup, Executable

buildOptions = dict(packages=[], excludes=[])

import sys
base = 'Win32GUI' if sys.platform == "win32" else None

executables = [
    Executable('color_remapper.py', base=base)
]

setup(
    name='ColorRemapper',
    version='0.1',
    description='xLights Color Remapper',
    options=dict(build_exe=buildOptions),
    executables=executables
)