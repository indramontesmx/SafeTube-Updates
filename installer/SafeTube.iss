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
RestartApplications=no
[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; Flags: unchecked
[Files]
Source: "..\dist\SafeTube\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\SafeTube"; Filename: "{app}\SafeTube.exe"
Name: "{autodesktop}\SafeTube"; Filename: "{app}\SafeTube.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\SafeTube.exe"; WorkingDir: "{app}"; Description: "Launch SafeTube"; Flags: nowait postinstall skipifsilent; Check: NotUpdate
Filename: "{app}\SafeTube.exe"; WorkingDir: "{app}"; Flags: nowait skipifnotsilent runasoriginaluser; Check: IsUpdate

[Code]
function IsUpdate: Boolean;
var I: Integer;
begin
  Result := False;
  for I := 1 to ParamCount do
    if CompareText(ParamStr(I), '/UPDATE') = 0 then begin
      Result := True;
      Exit;
    end;
end;

function NotUpdate: Boolean;
begin
  Result := not IsUpdate;
end;
