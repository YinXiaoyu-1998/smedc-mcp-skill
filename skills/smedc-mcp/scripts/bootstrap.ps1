# Run with powershell.exe -NoProfile -File bootstrap.ps1 <operation>.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$install = $args.Count -gt 0 -and $args[0] -ceq 'install'
$local = $env:LOCALAPPDATA
if ($local -notmatch '^[A-Za-z]:[\\/]' -or $local -match '[/\\]\.\.?([/\\]|$)') {
    throw 'Expected a local absolute LOCALAPPDATA'
}
# Read the native OS architecture even under an emulated host.
$machine = Get-ItemPropertyValue -LiteralPath 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Environment' -Name PROCESSOR_ARCHITECTURE
$arch = switch ($machine) {
    AMD64 { 'x64' }
    ARM64 { 'arm64' }
    default { throw 'Unsupported Windows architecture' }
}
$rows = @(Get-Content -LiteralPath "$PSScriptRoot\node-runtime.tsv" |
    Where-Object { $_ -cmatch "^[^`t]+`twin32`t$arch`t" })
if ($rows.Count -ne 1) { throw 'Missing or ambiguous runtime manifest' }
$row = $rows[0].Split("`t")
$version = $row[0]
$root = "node-v$version-win-$arch"
$file = "$root.zip"
if ($row.Count -ne 8 -or $version -notmatch '^\d+\.\d+\.\d+$' -or
    $row[3] -cne $file -or $row[5] -cne $root -or
    @($row[4,6,7] -cnotmatch '^[a-f0-9]{64}$').Count -ne 0) { throw 'Invalid runtime manifest' }

function Assert-PlainPath([string] $Path) {
    $item = Get-Item -Force -LiteralPath $Path
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Linked runtime path: $Path" }
}

function Assert-Runtime([string] $Directory, [bool] $FirstUse) {
    $exe = "$Directory\node.exe"
    Assert-PlainPath $Directory
    Assert-PlainPath $exe
    if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ne $row[6]) {
        throw 'Node SHA-256 mismatch'
    }
    # Trust-chain checks may contact the CA. Reuse pins the exact same bytes offline.
    if ($FirstUse) {
        $sig = Get-AuthenticodeSignature -LiteralPath $exe
        if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch '(^|, )CN=OpenJS Foundation(,|$)') {
            throw 'Expected a signed OpenJS Foundation executable'
        }
    }
    $actual = & $exe -p "process.versions.node+'-'+process.platform+'-'+process.arch"
    if ($LASTEXITCODE -ne 0 -or $actual -cne "$version-win32-$arch") { throw 'Wrong Node version or architecture' }
}

function Save-Archive([string] $Destination) {
    Add-Type -AssemblyName System.Net.Http
    $handler = [Net.Http.HttpClientHandler]::new()
    $handler.AllowAutoRedirect = $false
    $client = [Net.Http.HttpClient]::new($handler)
    try {
        $client.Timeout = [TimeSpan]::FromMinutes(5)
        $client.MaxResponseContentBufferSize = 100MB
        foreach ($base in 'https://mirrors.huaweicloud.com/nodejs','https://nodejs.org/dist') {
            try { $response = $client.GetAsync("$base/v$version/$file").GetAwaiter().GetResult() }
            catch { continue }
            if ([int]$response.StatusCode -ge 400) { $response.Dispose(); continue }
            if ([int]$response.StatusCode -ne 200) { throw 'Unexpected download response' }
            [IO.File]::WriteAllBytes($Destination, $response.Content.ReadAsByteArrayAsync().GetAwaiter().GetResult())
            if ((Get-FileHash -LiteralPath $Destination -Algorithm SHA256).Hash -ne $row[4]) {
                throw 'Archive SHA-256 mismatch'
            }
            return
        }
        throw 'Node download failed'
    } finally { $client.Dispose() }
}

function Install-Runtime {
    $lock = [IO.FileStream]::new("$parent\.bootstrap-win32-$arch", [IO.FileMode]::CreateNew,
        [IO.FileAccess]::Write, [IO.FileShare]::None, 4096, [IO.FileOptions]::DeleteOnClose)
    $stage = "$parent\.stage-$([IO.Path]::GetRandomFileName())"
    try {
        [void][IO.Directory]::CreateDirectory($stage)
        $archive = "$stage\$file"
        Save-Archive $archive
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zip = [IO.Compression.ZipFile]::OpenRead($archive)
        try {
            foreach ($entry in $zip.Entries) {
                if (!$entry.FullName.StartsWith("$root/", [StringComparison]::Ordinal) -or
                    $entry.FullName -match '[:\\]|/\.\.?(/|$)' -or
                    ($entry.ExternalAttributes -band 0xf0000000) -eq 0xa0000000) {
                    throw 'Unsafe runtime archive'
                }
            }
        } finally { $zip.Dispose() }
        [IO.Compression.ZipFile]::ExtractToDirectory($archive, $stage)
        Assert-Runtime "$stage\$root" $true
        [IO.Directory]::Move("$stage\$root", $target)
    } finally {
        $lock.Dispose()
        if ([IO.Directory]::Exists($stage)) { [IO.Directory]::Delete($stage, $true) }
    }
}

$parent = $local
foreach ($part in 'SMEDC','runtime','versions',$version) {
    $parent = Join-Path $parent $part
    if ($install -and ![IO.Directory]::Exists($parent)) { [void][IO.Directory]::CreateDirectory($parent) }
    Assert-PlainPath $parent
}
$target = "$parent\win32-$arch"
$old = @{}
try {
    foreach ($name in 'NODE_OPTIONS','NODE_PATH','NODE_V8_COVERAGE','NODE_COMPILE_CACHE','NAPI_RS_NATIVE_LIBRARY_PATH') {
        $old[$name] = [Environment]::GetEnvironmentVariable($name)
        [Environment]::SetEnvironmentVariable($name, $null)
    }
    if ([IO.Directory]::Exists($target)) { Assert-Runtime $target $false }
    elseif ($install) { Install-Runtime }
    else { throw 'Runtime missing. Run bootstrap.ps1 install first.' }
    & "$target\node.exe" "$PSScriptRoot\launcher-config.mjs" @args
    exit $LASTEXITCODE
} finally {
    foreach ($name in $old.Keys) { [Environment]::SetEnvironmentVariable($name, $old[$name]) }
}
