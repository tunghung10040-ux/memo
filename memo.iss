[Setup]
AppId={{7E1B6C52-4D0A-4F0E-9C7B-4D656D6F0001}
AppName=Memo
AppVersion=1.0
AppPublisher=Kaisa
DefaultDirName={localappdata}\Programs\Memo
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=installer
OutputBaseFilename=Memo_Setup
SetupIconFile=memo.ico
UninstallDisplayIcon={app}\Memo.exe
Compression=lzma2
SolidCompression=yes
CloseApplications=yes

[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\Memo\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Memo"; Filename: "{app}\Memo.exe"
Name: "{autodesktop}\Memo"; Filename: "{app}\Memo.exe"

[Run]
Filename: "{app}\Memo.exe"; Description: "Memo"; Flags: nowait postinstall skipifsilent
