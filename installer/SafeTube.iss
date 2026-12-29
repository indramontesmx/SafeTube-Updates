[Setup]
AppId=SafeTube.Windows
AppName=SafeTube
AppVersion=0.6.0
DefaultDirName={localappdata}\Programs\SafeTube
DefaultGroupName=SafeTube
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=output
OutputBaseFilename=SafeTube-Setup-0.6.0-x64
SetupIconFile=SafeTube.ico
UninstallDisplayIcon={app}\SafeTube.exe
WizardStyle=modern
DisableWelcomePage=no
CloseApplications=yes
[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; Flags: unchecked
[Files]
Source: "..\dist\SafeTube\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\SafeTube"; Filename: "{app}\SafeTube.exe"
Name: "{autodesktop}\SafeTube"; Filename: "{app}\SafeTube.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\SafeTube.exe"; Description: "Launch SafeTube"; Flags: nowait postinstall skipifsilent
