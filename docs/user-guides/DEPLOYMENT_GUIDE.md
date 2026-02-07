# Aether Deployment Guide

Complete guide for deploying, packaging, and distributing the Aether application.

## 📦 Packaging Options

### Option 1: PyInstaller (Recommended)

#### Prerequisites
```bash
pip install pyinstaller
```

#### Basic Build
```bash
# Single executable
pyinstaller --onefile --windowed --name Aether main.py

# With icon
pyinstaller --onefile --windowed --icon=logo/Aether_Textless.ico --name Aether main.py
```

#### Advanced Build Configuration
Create `aether.spec` file:

```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('logo', 'logo'),
        ('font', 'font'),
        ('ui', 'ui'),
        ('core', 'core'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'psutil',
        'wmi',
        'pynvml',
        'win32api',
        'win32con',
        'win32gui',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Aether',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='logo/Aether_Textless.ico',
)
```

#### Build Commands
```bash
# Build with spec file
pyinstaller aether.spec

# Clean build
pyinstaller --clean --onefile --windowed --name Aether main.py
```

### Option 2: cx_Freeze

#### Setup Configuration
Create `setup.py`:

```python
from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but it might need fine tuning.
build_exe_options = {
    "packages": [
        "PySide6",
        "psutil",
        "wmi",
        "pynvml",
        "os",
        "sys",
        "platform",
    ],
    "excludes": [],
    "include_files": [
        ("logo/", "logo/"),
        ("font/", "font/"),
        ("ui/", "ui/"),
        ("core/", "core/"),
    ],
}

# GUI applications require a different base on Windows
base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name="Aether",
    version="1.0.0",
    description="Advanced Hardware Monitoring Application",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "main.py",
            base=base,
            icon="logo/Aether_Textless.ico",
            target_name="Aether.exe"
        )
    ],
)
```

#### Build Commands
```bash
# Install cx_Freeze
pip install cx-Freeze

# Build executable
python setup.py build
```

### Option 3: Poetry Build

#### Configuration
Update `pyproject.toml`:

```toml
[tool.poetry]
name = "aether"
version = "1.0.0"
description = "Advanced Hardware Monitoring Application"
authors = ["Your Name <your.email@example.com>"]

[tool.poetry.dependencies]
python = "^3.11"
PySide6 = "^6.5.0"
psutil = "^5.9.0"
wmi = "^1.5.1"
pynvml = "^11.5.0"
pywin32 = "^306"

[tool.poetry.group.dev.dependencies]
pyinstaller = "^5.13.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

[tool.poetry.scripts]
aether = "main:main"
```

#### Build Commands
```bash
# Build wheel
poetry build

# Install locally
poetry install

# Run built version
poetry run aether
```

## 🚀 Distribution Methods

### Windows Installer (Inno Setup)

#### Installer Script
Create `installer.iss`:

```iss
#define MyAppName "Aether"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Your Company"
#define MyAppURL "https://github.com/yourusername/aether"
#define MyAppExeName "Aether.exe"

[Setup]
AppId={{12345678-1234-1234-1234-123456789012}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={pf}\{#MyAppName}
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename=Aether_Installer
SetupIconFile=logo\Aether_Textless.ico
Compression=lzma
SolidCompression=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\Aether.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "logo\*"; DestDir: "{app}\logo"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{commonprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{commondesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: quicklaunchicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
```

#### Build Installer
```bash
# Download Inno Setup
# Compile installer
"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer.iss
```

### Portable ZIP Distribution

#### Create Portable Package
```bash
# Create distribution directory
mkdir dist\Aether_Portable

# Copy executable and assets
copy dist\Aether.exe dist\Aether_Portable\
xcopy /E /I logo dist\Aether_Portable\logo\
xcopy /E /I font dist\Aether_Portable\font\
copy README.md dist\Aether_Portable\
copy LICENSE dist\Aether_Portable\

# Create portable launcher
echo @echo off > dist\Aether_Portable\Aether_Portable.bat
echo cd /d "%%~dp0" >> dist\Aether_Portable\Aether_Portable.bat
echo start Aether.exe >> dist\Aether_Portable\Aether_Portable.bat

# Create ZIP archive
powershell "Compress-Archive -Path 'dist\Aether_Portable\*' -DestinationPath 'dist\Aether_Portable_v1.0.0.zip'"
```

### Microsoft Store (MSIX)

#### Package.appxmanifest
```xml
<?xml version="1.0" encoding="utf-8"?>
<Package
  xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
  xmlns:mp="http://schemas.microsoft.com/appx/2014/phone/manifest"
  xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
  xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
  IgnorableNamespaces="uap rescap">

  <Identity
    Name="Aether"
    Publisher="CN=Your Publisher"
    Version="1.0.0.0" />

  <mp:PhoneIdentity PhoneProductId="12345678-1234-1234-1234-123456789012" PhonePublisherId="00000000-0000-0000-0000-000000000000"/>

  <Properties>
    <DisplayName>Aether</DisplayName>
    <PublisherDisplayName>Your Publisher</PublisherDisplayName>
    <Logo>Assets\StoreLogo.png</Logo>
  </Properties>

  <Dependencies>
    <TargetDeviceFamily Name="Windows.Universal" MinVersion="10.0.17763.0" MaxVersionTested="10.0.19041.0" />
  </Dependencies>

  <Resources>
    <Resource Language="x-generate"/>
  </Resources>

  <Applications>
    <Application Id="App"
      Executable="$targetnametoken$.exe"
      EntryPoint="$targetentrypoint$">
      <uap:VisualElements
        DisplayName="Aether"
        Description="Advanced Hardware Monitoring Application"
        BackgroundColor="transparent"
        Square150x150Logo="Assets\Square150x150Logo.png"
        Square44x44Logo="Assets\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\Wide310x150Logo.png" />
        <uap:SplashScreen Image="Assets\SplashScreen.png" />
      </uap:VisualElements>
    </Application>
  </Applications>

  <Capabilities>
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
</Package>
```

## 🔧 Runtime Dependencies

### Required Libraries
- **PySide6**: Qt6 Python bindings
- **psutil**: System and process utilities
- **wmi**: Windows Management Instrumentation
- **pynvml**: NVIDIA GPU monitoring
- **pywin32**: Windows API access

### Optional Dependencies
- **nvidia-ml-py**: Enhanced NVIDIA GPU support
- **wmi**: Extended Windows management features

## 📋 System Requirements

### Development Environment
- Python 3.11+
- PySide6 development tools
- Windows SDK (for MSIX packaging)
- Inno Setup (for installer creation)

### Target Environment
- Windows 10 version 1903 (19H1) or later
- .NET Framework 4.7.2 or later
- Administrator privileges (recommended)

## 🚀 Continuous Integration

### GitHub Actions Example
```yaml
name: Build and Release

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: windows-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pyinstaller

    - name: Build executable
      run: |
        pyinstaller --onefile --windowed --name Aether main.py

    - name: Create release archive
      run: |
        mkdir release
        copy dist\Aether.exe release\
        copy README.md release\
        copy LICENSE release\
        powershell "Compress-Archive -Path 'release\*' -DestinationPath 'Aether_Windows.zip'"

    - name: Create Release
      uses: actions/create-release@v1
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      with:
        tag_name: ${{ github.ref }}
        release_name: Release ${{ github.ref }}
        draft: false
        prerelease: false

    - name: Upload Release Asset
      uses: actions/upload-release-asset@v1
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      with:
        upload_url: ${{ steps.create_release.outputs.upload_url }}
        asset_path: ./Aether_Windows.zip
        asset_name: Aether_Windows.zip
        asset_content_type: application/zip
```

## 🧪 Testing Deployment

### Automated Testing
```bash
# Install test dependencies
pip install pytest pytest-qt

# Run tests
pytest

# Test executable
dist\Aether.exe --test-mode
```

### Manual Testing Checklist
- [ ] Application launches without errors
- [ ] All dashboard cards display data
- [ ] Quick actions work correctly
- [ ] Settings are saved and loaded
- [ ] No missing dependencies errors
- [ ] Administrator features work (when run as admin)
- [ ] Window resizing works properly
- [ ] High DPI displays render correctly

## 📦 File Structure for Distribution

```
Aether_v1.0.0/
├── Aether.exe              # Main executable
├── logo/                   # Application icons
│   ├── Aether_Icon.ico
│   └── Aether_Textless.png
├── font/                   # Custom fonts
│   └── Zalando_Sans_SemiExpanded/
├── README.md              # User documentation
├── LICENSE                # License file
├── CHANGELOG.md           # Version history
└── uninstaller.exe        # Optional uninstaller
```

## 🔒 Code Signing

### Sign Executable (Windows)
```bash
# Using signtool (Windows SDK required)
signtool sign /f certificate.pfx /p password /d "Aether" /du "https://yourwebsite.com" Aether.exe

# Using Azure Key Vault
az keyvault certificate download --vault-name myvault --name mycert --file certificate.pem
signtool sign /f certificate.pem /d "Aether" Aether.exe
```

### Sign Installer (Inno Setup)
```iss
[Setup]
SignTool=signtool sign /f certificate.pfx /p password $f
SignedUninstaller=yes
```

## 📊 Distribution Analytics

### Track Installations
Add basic telemetry (optional):

```python
import requests
import uuid
import os

def send_install_event():
    try:
        install_id = str(uuid.uuid4())
        with open('install_id.txt', 'w') as f:
            f.write(install_id)

        requests.post('https://api.yourdomain.com/install', json={
            'install_id': install_id,
            'version': '1.0.0',
            'platform': platform.system()
        }, timeout=5)
    except:
        pass  # Fail silently

if not os.path.exists('install_id.txt'):
    send_install_event()
```

## 🆘 Support and Maintenance

### Update Mechanism
```python
import requests
import json

def check_for_updates():
    try:
        response = requests.get('https://api.github.com/repos/yourusername/aether/releases/latest')
        latest_version = response.json()['tag_name']

        with open('version.txt', 'r') as f:
            current_version = f.read().strip()

        if latest_version != current_version:
            # Prompt user to update
            show_update_dialog(latest_version)

    except Exception as e:
        print(f"Update check failed: {e}")
```

### Error Reporting
```python
import traceback
import requests

def report_error(error, context=""):
    try:
        error_data = {
            'error': str(error),
            'traceback': traceback.format_exc(),
            'version': get_version(),
            'context': context
        }
        requests.post('https://api.yourdomain.com/error', json=error_data, timeout=10)
    except:
        pass  # Fail silently
```

## 📝 Release Checklist

- [ ] Code tested on clean Windows installation
- [ ] All dependencies included in build
- [ ] Executable signed with valid certificate
- [ ] Installer tested (if applicable)
- [ ] README and documentation updated
- [ ] Version numbers updated in all files
- [ ] Changelog created
- [ ] Release notes written
- [ ] GitHub release created
- [ ] Download links tested
- [ ] Support channels notified

---

This deployment guide ensures Aether can be professionally packaged and distributed to end users with maximum compatibility and minimal installation friction.