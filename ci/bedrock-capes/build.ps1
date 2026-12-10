param(
    [Parameter(Mandatory)][string]$Jdk,
    [Parameter(Mandatory)][string]$DependencyClasspath
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$root = $PSScriptRoot
$out = Join-Path $root 'build'
$classes = Join-Path $out 'classes'
New-Item -ItemType Directory -Force -Path $classes | Out-Null
$java = Join-Path $Jdk 'bin/java.exe'
$javac = Join-Path $Jdk 'bin/javac.exe'
$jar = Join-Path $Jdk 'bin/jar.exe'
$packagePath = 'net/enthusia/capes'
$source = Join-Path $root "src/$packagePath"

& $javac -d $classes (Join-Path $source 'CapeState.java') (Join-Path $root "test/$packagePath/CapeStateCheck.java")
if ($LASTEXITCODE) { throw 'Cape state check did not compile' }
& $java -cp $classes net.enthusia.capes.CapeStateCheck
if ($LASTEXITCODE) { throw 'Cape state check failed' }

& $javac -proc:none -cp "$classes;$DependencyClasspath" -d $classes (Join-Path $source 'CapeProxy.java') (Join-Path $source 'CapeBackend.java')
if ($LASTEXITCODE) { throw 'Plugin compilation failed' }
& $jar --create --file (Join-Path $out 'EnthusiaBedrockCapes-Velocity-0.1.0.jar') -C (Join-Path $root 'proxy') velocity-plugin.json -C $classes "$packagePath/CapeState.class" -C $classes "$packagePath/CapeProxy.class"
if ($LASTEXITCODE) { throw 'Velocity artifact packaging failed' }
& $jar --create --file (Join-Path $out 'EnthusiaBedrockCapes-SMP-0.1.0.jar') -C (Join-Path $root 'backend') plugin.yml -C (Join-Path $root 'backend') config.yml -C $classes "$packagePath/CapeState.class" -C $classes "$packagePath/CapeBackend.class"
if ($LASTEXITCODE) { throw 'SMP artifact packaging failed' }
