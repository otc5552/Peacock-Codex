; مثبّت ويندوز لـ Peacock Codex V2 — Inno Setup
#define AppName "Peacock Codex"
#define AppVersion "2.0.0"
#define AppPublisher "Peacock Codex"
#define AppExe "PeacockCodex.exe"

[Setup]
AppId={{8F2C1B64-7A3D-4E1B-9C55-PEACOCK00001}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\Peacock Codex
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=PeacockCodex-Setup
SetupIconFile=..\assets\branding\peacock-codex.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
; بيانات المستخدم (الذاكرة والتذكيرات والإعدادات) في مجلد المستخدم، مش في مجلد التثبيت،
; فالتحديث أو إعادة التثبيت مش بيمسحها.
PrivilegesRequiredOverridesAllowed=dialog

[Languages]
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\PeacockCodex\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{group}\فحص الأتمتة"; Filename: "{app}\{#AppExe}"; Parameters: "--selfcheck"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; مش بنلمس {userappdata}\.peacock-codex — ذاكرة المستخدم ومحادثاته بتفضل بعد إلغاء التثبيت
Type: filesandordirs; Name: "{app}"
