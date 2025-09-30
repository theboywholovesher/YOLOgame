# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

# 收集所有数据文件
datas = []

# 添加模型文件
datas.append(('models/yolov8n-pose.engine', 'models'))

# 添加音乐文件
datas.append(('videos/哈基米音乐-不在曼波_爱给网_aigei_com.mp3', 'videos'))

# 添加图片文件夹（如果存在）
if os.path.exists('pics'):
    datas.append(('pics', 'pics'))

# 收集所有子模块
hiddenimports = collect_submodules('ultralytics')
hiddenimports.extend([
    'cv2',
    'pygame',
    'torch',
    'torchvision',
    'numpy',
    'PIL',
    'multiprocessing',
    'threading'
])

a = Analysis(
    ['main.py'],
    pathex=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='YOLOgame',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 设置为False以隐藏控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 可以添加图标文件路径
    onefile=False

)
