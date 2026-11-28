#ifndef AppVersion
  #define AppVersion "1.3.1"
#endif

[Setup]
AppId={{39C29195-6E58-48C2-BC17-EC0EB8C3D3F2}
AppName=shüsh
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\Shush
DefaultGroupName=shüsh
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputDir=..\..\dist
OutputBaseFilename=Shush-{#AppVersion}-Windows-x64-Setup
UninstallDisplayIcon={app}\Shush.exe
SetupIconFile=Shush.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "..\..\dist\Shush\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Icons]
Name: "{userprograms}\shüsh"; Filename: "{app}\Shush.exe"; WorkingDir: "{app}"; AppUserModelID: "Shush.Desktop"
Name: "{autodesktop}\shüsh"; Filename: "{app}\Shush.exe"; WorkingDir: "{app}"; Tasks: desktopicon; AppUserModelID: "Shush.Desktop"

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueName: "Shush"; ValueType: none; Flags: dontcreatekey uninsdeletevalue

[Run]
Filename: "{app}\Shush.exe"; WorkingDir: "{app}"; Description: "Launch Shush"; Flags: nowait postinstall skipifsilent
