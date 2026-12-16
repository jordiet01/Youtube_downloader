[Setup]
AppName=Descargador
AppVersion=1.0
DefaultDirName={localappdata}\Programs\Descargador
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Descargador-instalador
SetupIconFile=icono.ico

[Files]
Source: "dist\Descargador\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autodesktop}\Descargador"; Filename: "{app}\Descargador.exe"
Name: "{autoprograms}\Descargador"; Filename: "{app}\Descargador.exe"
