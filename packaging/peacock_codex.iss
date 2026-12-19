; مثبّت ويندوز لـ Peacock Codex V2 — Inno Setup
#define AppName "Peacock Codex"
#define AppVersion "2.0.1"
#define AppPublisher "Peacock Codex"
#define AppExe "PeacockCodex.exe"
#define CliExe "peacock.exe"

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
; بنضيف مجلد التطبيق للـ PATH، فخلي ويندوز ياخد باله من التغيير
ChangesEnvironment=yes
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
Name: "{group}\{#AppName} — سطر الأوامر"; Filename: "{cmd}"; Parameters: "/k ""{app}\{#CliExe}"" --help"; WorkingDir: "{app}"; Comment: "نافذة أوامر جاهزة على peacock"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Registry]
; peacock.exe على PATH المستخدم، عشان `peacock` يشتغل في أي نافذة أوامر جديدة
Root: HKCU; Subkey: "Environment"; ValueType: expandsz; ValueName: "Path"; ValueData: "{code:PathWithApp}"; Flags: preservestringtype; Check: NeedsAddPath

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent
Filename: "{cmd}"; Parameters: "/k ""{app}\{#CliExe}"" --help"; Description: "جرّب سطر الأوامر: peacock --help"; Flags: postinstall nowait skipifsilent unchecked

[UninstallDelete]
; مش بنلمس {userappdata}\.peacock-codex — ذاكرة المستخدم ومحادثاته بتفضل بعد إلغاء التثبيت
Type: filesandordirs; Name: "{app}"

[Code]
const
  EnvironmentKey = 'Environment';

{ هل مجلد التطبيق ناقص من PATH المستخدم؟ }
function NeedsAddPath: Boolean;
var
  Current, AppDir: string;
begin
  AppDir := ExpandConstant('{app}');
  if not RegQueryStringValue(HKCU, EnvironmentKey, 'Path', Current) then
  begin
    Result := True;
    Exit;
  end;
  Result := Pos(';' + Uppercase(AppDir) + ';', ';' + Uppercase(Current) + ';') = 0;
end;

{ قيمة PATH الجديدة: القديمة + مجلد التطبيق }
function PathWithApp(Param: string): string;
var
  Current, AppDir: string;
begin
  AppDir := ExpandConstant('{app}');
  if RegQueryStringValue(HKCU, EnvironmentKey, 'Path', Current) and (Current <> '') then
    Result := Current + ';' + AppDir
  else
    Result := AppDir;
end;

{ وقت إلغاء التثبيت بنشيل مجلد التطبيق من PATH تاني }
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Current, AppDir, Updated: string;
  Start: Integer;
begin
  if CurUninstallStep <> usPostUninstall then
    Exit;
  if not RegQueryStringValue(HKCU, EnvironmentKey, 'Path', Current) then
    Exit;
  AppDir := ExpandConstant('{app}');
  Updated := ';' + Current + ';';
  Start := Pos(';' + Uppercase(AppDir) + ';', Uppercase(Updated));
  if Start = 0 then
    Exit;
  Delete(Updated, Start, Length(AppDir) + 1);
  if (Length(Updated) > 0) and (Updated[1] = ';') then
    Delete(Updated, 1, 1);
  if (Length(Updated) > 0) and (Updated[Length(Updated)] = ';') then
    Delete(Updated, Length(Updated), 1);
  RegWriteExpandStringValue(HKCU, EnvironmentKey, 'Path', Updated);
end;
