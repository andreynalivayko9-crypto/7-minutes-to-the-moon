$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$items = Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot 'video_assets\scenes.json') | ConvertFrom-Json
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Irina Desktop')
$s.Rate = -1
$s.Volume = 100
foreach ($it in $items) {
  if (Test-Path $it.wav) { continue }
  $s.SetOutputToWaveFile($it.wav)
  $s.Speak($it.text)
  Write-Host "TTS ep$($it.episode) scene$($it.scene)"
}
$s.Dispose()
Write-Host 'TTS done'
