#ifndef BuildVersion
#define BuildVersion "0.6.1"
#endif
[Setup]
AppId=SafeTube.Windows
AppName=SafeTube
AppVersion={#BuildVersion}
DefaultDirName={localappdata}\Programs\SafeTube
DefaultGroupName=SafeTube
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=output
OutputBaseFilename=SafeTube-Setup-{#BuildVersion}-x64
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

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var ResultCode: Integer;
begin
  if (CurStep = ssDone) and (ExpandConstant('{param:UPDATE|}') <> '') then begin
    Exec(ExpandConstant('{app}\\SafeTube.exe'), '', ExpandConstant('{app}'), SW_SHOWNORMAL, ewNoWait, ResultCode);
  end;
end;
