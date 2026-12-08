; Bridgely installer (Inno Setup 6). build.bat compiles this after PyInstaller.
#define AppVersion "1.1.0"

[Setup]
AppId={{8B2D4E61-5A9C-4F3B-A7D2-B41D6E1C0F22}
AppName=Bridgely
AppVersion={#AppVersion}
AppPublisher=Orhan Doğan Kaplan
AppPublisherURL=https://github.com/orhandogankaplan
DefaultDirName={localappdata}\Programs\Bridgely
DefaultGroupName=Bridgely
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=Bridgely-Setup
SetupIconFile=..\build\Bridgely.ico
UninstallDisplayIcon={app}\Bridgely.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
Name: "autostart"; Description: "Start Bridgely when Windows starts"

[Files]
Source: "..\dist\Bridgely\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Bridgely"; Filename: "{app}\Bridgely.exe"
Name: "{autodesktop}\Bridgely"; Filename: "{app}\Bridgely.exe"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Bridgely"; ValueData: """{app}\Bridgely.exe"" --background"; Flags: uninsdeletevalue; Tasks: autostart

[Run]
Filename: "{app}\Bridgely.exe"; Description: "Open Bridgely now"; Flags: nowait postinstall skipifsilent
