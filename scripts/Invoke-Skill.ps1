<#
.SYNOPSIS
PowerShell runner for standalone skill repository web-pwa-offline-service-worker.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/web-pwa-offline-service-worker'
)

$ErrorActionPreference = 'Stop'
$SkillId = '011'
$SkillSlug = 'web-pwa-offline-service-worker'
$RepoUrl = 'https://github.com/vbc-official/web-pwa-offline-service-worker.git'

$RequiredInputs = @(
    @{ Field = 'App Shell & Build Tool'; Detail = 'Framework/bundler (Vite `vite-plugin-pwa`, Next.js Serwist/Workbox, or custom SW) and asset URL patterns.' },
    @{ Field = 'Offline Use Cases'; Detail = 'Which routes must work offline read-only and which mutations must queue for later sync.' },
    @{ Field = 'Auth & Privacy Rules'; Detail = 'Which API endpoints contain user-specific/sensitive data that must bypass persistent offline caches.' },
    @{ Field = 'Manifest & Install Targets'; Detail = 'App name, icons (192x192, 512x512, maskable), theme colors, and display mode (`standalone`).' }
)
$Checklist = @(
    'Valid `manifest.webmanifest` and icon set.',
    'Workbox / Service Worker implementation with explicit per-route caching and expiration rules.',
    'Offline fallback page and idempotent IndexedDB/Background Sync queue (if mutations are in scope).',
    'Safe update-prompt UI and logout cache-cleanup handler.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Progressive Web App Caching, Offline Sync, and Service Workers'
            Category = 'Frontend & Web Engineering'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
