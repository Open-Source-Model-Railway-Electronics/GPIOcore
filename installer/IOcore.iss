; IOcore installer (Inno Setup). Built by build_installer.py (also run by build.py), or by hand:
;   ISCC.exe /DAppVersion=0.1.0 /DSourceDir=..\installer-files installer\IOcore.iss
; Installs the contents of installer-files/ (GUI, firmware hex, simulator, avrdude, examples, presets)
; to Program Files\IOcore, and installer-files/hardware/ (Gerbers, BOM, CPL per board) to Documents\IOcore\Hardware.
; The board configuration files (<name>.json) in Documents\IOcore are never touched.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef SourceDir
  #define SourceDir "..\installer-files"
#endif
#ifndef OutputDir
  #define OutputDir "..\installer\output"
#endif

[Setup]
AppId={{6F3B2C1E-9A4D-4C7B-8E21-5D0A7C3F9B42}
AppName=IOcore
AppVersion={#AppVersion}
AppVerName=IOcore {#AppVersion}
AppPublisher=Open-Source-Model-Railway-Electronics
AppPublisherURL=https://github.com/Open-Source-Model-Railway-Electronics/IO-Core
DefaultDirName={autopf}\IOcore
DefaultGroupName=IOcore
DisableProgramGroupPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#OutputDir}
OutputBaseFilename=IOcore-v{#AppVersion}-setup
UninstallDisplayIcon={app}\IOcoreGUI.exe
SetupIconFile=..\software\IOcore-Configurator\ui\oshw.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; the PCB production files go to the Documents folder of the user who runs the setup
UsedUserAreasWarning=no

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Shortcuts:"; Flags: unchecked

[Files]
; everything build.py put in installer-files/; a new version replaces the old files (presets and examples included)
Source: "{#SourceDir}\*"; DestDir: "{app}"; Excludes: "\hardware,.gui-files.txt"; Flags: ignoreversion recursesubdirs createallsubdirs
; Gerbers, BOM and CPL of the boards (releaseBoardsFiles.py), to order them at JLCPCB
Source: "{#SourceDir}\hardware\*"; DestDir: "{userdocs}\IOcore\Hardware"; Flags: ignoreversion recursesubdirs createallsubdirs skipifsourcedoesntexist

[InstallDelete]
; files of an older version that are no longer shipped
Type: filesandordirs; Name: "{app}\presets"
Type: filesandordirs; Name: "{app}\examples"
Type: filesandordirs; Name: "{userdocs}\IOcore\Hardware"

[Icons]
Name: "{autoprograms}\IOcore"; Filename: "{app}\IOcoreGUI.exe"
Name: "{autoprograms}\IOcore PCB files"; Filename: "{userdocs}\IOcore\Hardware"
Name: "{autodesktop}\IOcore"; Filename: "{app}\IOcoreGUI.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\IOcoreGUI.exe"; Description: "Start IOcore"; Flags: nowait postinstall skipifsilent
