[Setup]
AppName=Youtube Downloader
AppVersion=1.0
DefaultDirName={localappdata}\Programs\Youtube Downloader
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Youtube-Downloader-instalador
SetupIconFile=icono.ico

[Files]
Source: "dist\Youtube Downloader\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autodesktop}\Youtube Downloader"; Filename: "{app}\Youtube Downloader.exe"
Name: "{autoprograms}\Youtube Downloader"; Filename: "{app}\Youtube Downloader.exe"
