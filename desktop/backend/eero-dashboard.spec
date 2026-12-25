# PyInstaller spec for the shared desktop backend (Issues #126 / #127).
#
#   pip install -r requirements.txt pyinstaller
#   pyinstaller --noconfirm desktop/backend/eero-dashboard.spec
#   python desktop/backend/smoke_test.py dist/eero-dashboard/eero-dashboard
#
# The result is a folder (dist/eero-dashboard), not one file: it starts faster and every binary in it can be signed.
# It is built for the machine it runs on: use an Apple silicon Mac for arm64 and an Intel Mac for x86_64.
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).parents[1]
sys.path.insert(0, str(ROOT))  # collect_submodules() has to be able to import the "app" package

a = Analysis(
    [str(ROOT / "desktop/backend/launcher.py")],
    pathex=[str(ROOT)],
    datas=[  # read at run time through app/paths.py
        (str(ROOT / "app/static"), "app/static"),
        (str(ROOT / "app/templates"), "app/templates"),
        (str(ROOT / "app/i18n_locales"), "app/i18n_locales"),
        (str(ROOT / "BUILD_NUMBER"), "."),
        (str(ROOT / "changelog.md"), "."),
        # Apprise finds its plugins by listing its own folders, so the .py files have to be on disk too.
        *collect_data_files("apprise", include_py_files=True),
    ],
    hiddenimports=collect_submodules("app") + collect_submodules("apprise"),
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="eero-dashboard", console=True)
coll = COLLECT(exe, a.binaries, a.datas, name="eero-dashboard")
