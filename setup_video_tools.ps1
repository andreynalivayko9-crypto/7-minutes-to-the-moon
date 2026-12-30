# Local video-generation stack setup. Run: powershell -ExecutionPolicy Bypass -File .\setup_video_tools.ps1
$ErrorActionPreference = 'Continue'
Write-Host '== Python packages =='
pip install --quiet pillow numpy imageio imageio-ffmpeg edge-tts
Write-Host '== Check =='
python -c "import PIL, numpy, imageio_ffmpeg; print('Pillow', PIL.__version__, '| numpy', numpy.__version__, '| ffmpeg:', imageio_ffmpeg.get_ffmpeg_exe())"
Write-Host '== Windows voices (offline TTS) =='
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.GetInstalledVoices() | ForEach-Object { Write-Host (' - ' + $_.VoiceInfo.Name + ' | ' + $_.VoiceInfo.Culture) }
$s.Dispose()
Write-Host '== edge-tts neural voices (needs Microsoft service access) =='
python -m edge_tts --list-voices | Select-String '^ru-RU'
Write-Host '== Fonts =='
Get-ChildItem C:\Windows\Fonts\arialbd.ttf, C:\Windows\Fonts\malgunbd.ttf -ErrorAction SilentlyContinue | ForEach-Object { Write-Host (' - ' + $_.Name) }
Write-Host 'Done. Cloud HeyGen/Veo/Replicate/ElevenLabs are NOT connected in this environment (no MCP server, 0 video models at provider) - user accounts/API keys required.'
