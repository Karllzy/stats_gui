# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for pqstats GUI
# Optimized for stats_core module inclusion

import sys
from pathlib import Path

block_cipher = None

# Get the project directory
project_dir = Path(SPECPATH)
src_dir = project_dir / 'src'

# Analysis: find all dependencies
a = Analysis(
    ['src/app_tk.py'],
    pathex=[str(project_dir), str(src_dir)],
    binaries=[],
    datas=[
        # Include stats_core.py as data file (ensures it's available)
        (str(src_dir / 'stats_core.py'), '.'),
        (str(src_dir / '__init__.py'), '.'),
    ],
    hiddenimports=[
        # stats_core module
        'stats_core',
        # scipy dependencies
        'scipy.special.cython_special',
        'scipy.linalg.cython_blas',
        'scipy.linalg.cython_lapack',
        'scipy.integrate',
        'scipy.interpolate',
        'scipy.stats',
        'scipy._lib.messagestream',
        # pandas dependencies
        'pandas._libs.tslibs.np_datetime',
        'pandas._libs.tslibs.nattype',
        'pandas._libs.skiplist',
        'pandas._libs.tslibs.timedeltas',
        # matplotlib dependencies
        'matplotlib.backends.backend_tkagg',
        'matplotlib.backends.backend_agg',
        # PIL/Pillow
        'PIL',
        'PIL._tkinter_finder',
        'PIL._imagingtk',
        # numpy
        'numpy.core._multiarray_umath',
        'numpy.random._common',
        'numpy.random._bounded_integers',
        'numpy.random._mt19937',
        'numpy.random._philox',
        'numpy.random._pcg64',
        'numpy.random._sfc64',
        'numpy.random._generator',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'streamlit',
        'pytest',
        'IPython',
        'jupyter',
        'notebook',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# PYZ: create compressed Python archive
pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher
)

# EXE: create executable
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='pqstats_gui',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window (GUI mode)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None  # You can add an .ico file here if you have one
)

# Optional: Create a macOS .app bundle
if sys.platform == 'darwin':
    app = BUNDLE(
        exe,
        name='pqstats_gui.app',
        icon=None,
        bundle_identifier='com.pqstats.gui',
        info_plist={
            'NSHighResolutionCapable': 'True',
            'LSBackgroundOnly': 'False',
        },
    )
