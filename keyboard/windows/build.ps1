<# 윈도우 자판 DLL 만들기. Microsoft Keyboard Layout Creator 1.4가 깔린 윈도우에서 실행한다.

    powershell -ExecutionPolicy Bypass -File build.ps1 [-Klc purasugi.klc] [-Out dll]

제작기의 .klc에는 한/영 전환을 적을 자리가 없다. 그래서 제작기에 C 원본까지만 만들게 하고, 여기서 더한 뒤 제작기에 든 컴파일러로 묶는다.
  - 오른쪽 Alt(와 한/영 키) = VK_HANGUL. 이 부호는 일본어 자판의 가나 고정(VK_KANA)과 같은 0x15라,
    한 번 누르면 켜지고 다시 누르면 꺼지는 "가나 고정" 상태가 Caps Lock처럼 윈도우에 남는다
  - 글자 키에 KANALOK 표시를 하고, 가나 고정이 켜졌을 때 낼 영어 글자를 넷째, 다섯째 칸에 적는다
윈도우는 가나 고정이 켜진 글자에는 Caps Lock을 적용하지 않는다(CAPLOK, SGCAPS, CAPLOKALTGR을 모두 시험했다).
그래서 영어일 때는 Caps Lock이 듣지 않고 Shift로만 대문자를 친다.
-Plain을 주면 아무것도 더하지 않고 컴파일한다 (제작기가 만든 DLL과 견주어 볼 때 쓴다).
#>
param([string]$Klc = "$PSScriptRoot\purasugi.klc", [string]$Out = "$PSScriptRoot\dll", [switch]$Plain)
$ErrorActionPreference = "Stop"
$kit = "C:\Program Files (x86)\Microsoft Keyboard Layout Creator 1.4"
$work = Join-Path ([IO.Path]::GetTempPath()) "purasugi-build-$PID"
New-Item -ItemType Directory $work | Out-Null
Copy-Item $Klc "$work\purasugi.klc"
Push-Location $work

function Run($exe, $arguments) {
    $ErrorActionPreference = "Continue"
    $said = & $exe @arguments 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE) { throw "$exe 실패 ($LASTEXITCODE)`n" + ($said -join "`n") }
}

# 꼭 있어야 할 자리를 찾아 바꾼다. 없으면 멈춘다
function Swap([string]$text, [string]$old, [string]$new) {
    if (-not $text.Contains($old)) { throw "C 원본에서 찾을 수 없음: $old" }
    $text.Replace($old, $new)
}

function Add-Latin([string]$c) {
    $other = @{ VK_OEM_4 = "'['", "'{'"; VK_OEM_6 = "']'", "'}'"; VK_OEM_5 = "'\\'", "'|'" }
    $letters = [regex]::Matches($c, "(?m)^  \{('?)(\w+)'?\s*,CAPLOK (,\S+\s*,\S+\s*,\S+\s*)\},\r?\n")   # 자모가 있는 키 = CAPLOK 표시가 있는 줄
    if ($letters.Count -ne 29) { throw "자모 키가 29개가 아니라 $($letters.Count)개" }
    $rows = foreach ($m in $letters) {
        $vk = $m.Groups[2].Value
        $lo, $up = if ($m.Groups[1].Value) { "'" + $vk.ToLower() + "'"; "'$vk'" } else { $other[$vk] }
        $c = $c.Replace($m.Value, "")
        $name = $m.Groups[1].Value + $vk + $m.Groups[1].Value
        "  {$name, CAPLOK | KANALOK $($m.Groups[3].Value),$lo, $up },"
    }
    $table = "static ALLOC_SECTION_LDATA VK_TO_WCHARS5 aVkToWch5[] = {`r`n" + ($rows -join "`r`n") + "`r`n  {0, 0, 0, 0, 0, 0, 0}`r`n};`r`n`r`n"
    $c = Swap $c "static ALLOC_SECTION_LDATA VK_TO_WCHARS3 aVkToWch3[] = {" ($table + "static ALLOC_SECTION_LDATA VK_TO_WCHARS3 aVkToWch3[] = {")
    $c = Swap $c "    {  (PVK_TO_WCHARS1)aVkToWch3, 3" "    {  (PVK_TO_WCHARS1)aVkToWch5, 5, sizeof(aVkToWch5[0]) },`r`n    {  (PVK_TO_WCHARS1)aVkToWch3, 3"
    # 누름 상태(Shift 1, Ctrl 2, Alt 4, 가나 고정 8) → 표의 칸
    $c = [regex]::Replace($c, "(?s)&aVkToBits\[0\],\s*2,\s*\{.*?\}", "&aVkToBits[0],`r`n    10,`r`n    { 0, 1, 2, SHFT_INVALID, SHFT_INVALID, SHFT_INVALID, SHFT_INVALID, SHFT_INVALID, 3, 4, 2 }")
    if (-not $c.Contains("SHFT_INVALID, 3, 4, 2 }")) { throw "누름 상태 표를 찾을 수 없음" }
    Swap $c "{ 0x38, X38 | KBDEXT              }," "{ 0x38, VK_HANGUL | KBDEXT }, { 0xF2, VK_HANGUL | KBDEXT },"   # 오른쪽 Alt, 따로 있는 한/영 키
}

Run "$kit\bin\i386\kbdutool.exe" @("-u", "-s", "purasugi.klc")
if (-not $Plain) {
    [IO.File]::WriteAllText("$work\purasugi.C", (Add-Latin ([IO.File]::ReadAllText("$work\purasugi.C"))), [Text.Encoding]::ASCII)
}

$defines = "NOGDICAPMASKS NOWINMESSAGES NOWINSTYLES NOSYSMETRICS NOMENUS NOICONS NOSYSCOMMANDS NORASTEROPS NOSHOWWINDOW OEMRESOURCE NOATOM NOCLIPBOARD NOCOLOR NOCTLMGR NODRAWTEXT NOGDI NOKERNEL NONLS NOMB NOMEMMGR NOMETAFILE NOMINMAX NOMSG NOOPENFILE NOSCROLL NOSERVICE NOSOUND NOTEXTMETRIC NOWINOFFSETS NOWH NOCOMM NOKANJI NOHELP NOPROFILER NODEFERWINDOWPOS NOMCX WIN32_LEAN_AND_MEAN Roster STD_CALL _WIN32_WINNT=0x0500 WINVER=0x0500 _WIN32_IE=0x0500".Split(" ") | ForEach-Object { "-D$_" }
$path = $env:PATH
foreach ($t in @("amd64", "amd64\", "AMD64", @()), @("i386", "", "IX86", @()), @("wow64", "", "IX86", @("-DBUILD_WOW6432", "-D_WOW6432_")), @("ia64", "ia64\", "IA64", @())) {
    $name, $sub, $machine, $more = $t
    $bin = "$kit\bin\i386\$sub"; $env:PATH = "$bin;$kit\bin\i386;$path"
    $lib = if ($sub) { $sub.TrimEnd("\") } else { "i386" }
    Run "${bin}cl.exe" (@("-nologo", "-I$kit\inc") + $defines + "/MD /c /Zp8 /Gy /W3 /WX /Gz /Gm- /EHs-c- /GR- /GF -Z7 /Oxs".Split(" ") + $more + "purasugi.c")
    Run "$kit\bin\i386\rc.exe" @("-r", "-i$kit\inc", "-DSTD_CALL", "-DWIN32=100", "-D_NT1X_=100", "-DWINNT=1", "-D_WIN32_WINNT=0x0500", "-DWINVER=0x0400", "-DWIN32_LEAN_AND_MEAN=1", "-DNDEBUG", "-l", "409", "purasugi.rc")
    New-Item -ItemType Directory -Force "$Out\$name" | Out-Null
    # 윈도우는 자판 DLL에서 .data만 읽어 간다 → 모두 그리로 모은다 (제작기와 같다)
    $readonly = if ($name -eq "ia64") { ".srdata" } else { ".rdata" }
    $merge = "-merge:.edata=.data", "-merge:$readonly=.data", "-merge:.text=.data", "-merge:.bss=.data", "-section:.data,re"
    Run "${bin}link.exe" ($merge + @("-nologo", "-MACHINE:$machine", "-SECTION:INIT,d", "-OPT:REF", "-OPT:ICF", "-IGNORE:4039,4078", "-noentry", "-dll", "-libpath:$kit\lib\$lib", "-subsystem:native,5.0", "-PDBPATH:NONE", "-STACK:0x40000,0x1000", "/opt:nowin98", "-osversion:4.0", "-version:4.0", "/release", "-def:purasugi.def", "purasugi.res", "purasugi.obj", "-out:$Out\$name\purasugi.dll"))
}
$env:PATH = $path
Pop-Location
Remove-Item $work -Recurse
Get-ChildItem $Out -Recurse -Filter purasugi.dll | ForEach-Object { "$($_.Directory.Name)\$($_.Name) $($_.Length)" }
