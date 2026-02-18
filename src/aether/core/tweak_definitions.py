"""
Tweak Definitions Library — Production-grade Windows optimization tweaks.

Every tweak is a plain Python dict that the TweakLoader converts into a
TweakDefinition dataclass.  This file is the SINGLE SOURCE OF TRUTH for
all tweak logic.  The UI never contains tweak logic.

Sources / Attribution
─────────────────────
• ChrisTitusTech/winutil   — registry combos, service toggles
• Sophia Script            — privacy policies, appx cleanup
• O&O ShutUp10             — telemetry & diagnostic toggles
• W4RH4WK/Debloat-Win10   — hosts blocking, service disabling
"""

# ═══════════════════════════════════════════════════════════════════════
# PRIVACY TWEAKS
# ═══════════════════════════════════════════════════════════════════════

PRIVACY_TWEAKS = [
    {
        "id": "disable_telemetry",
        "name": "Disable Telemetry",
        "description": "Sets telemetry collection to zero (Security level only). Prevents Windows from sending diagnostic data to Microsoft.",
        "category": "privacy",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["telemetry", "privacy", "data-collection"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection",
                    "name": "AllowTelemetry",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection",
                    "name": "AllowTelemetry",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Set AllowTelemetry to 0 (Security)",
                "requires_admin": True
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection",
                    "name": "MaxTelemetryAllowed",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Set MaxTelemetryAllowed to 0",
                "requires_admin": True
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\DataCollection",
                    "name": "AllowTelemetry",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Mirror policy in DataCollection key",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection",
                    "name": "AllowTelemetry",
                    "value": 3,
                    "value_type": "DWord"
                },
                "description": "Restore AllowTelemetry to 3 (Full)"
            },
            {
                "type": "registry_delete",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection",
                    "name": "MaxTelemetryAllowed"
                },
                "description": "Remove MaxTelemetryAllowed policy"
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\DataCollection",
                    "name": "AllowTelemetry",
                    "value": 3,
                    "value_type": "DWord"
                },
                "description": "Restore mirror key"
            }
        ]
    },
    {
        "id": "disable_activity_history",
        "name": "Disable Activity History",
        "description": "Prevents Windows from collecting and sending your activity history (app usage, browsing, etc.) to Microsoft.",
        "category": "privacy",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["activity", "history", "timeline", "privacy"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\System",
                    "name": "EnableActivityFeed",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\System",
                    "name": "EnableActivityFeed",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable Activity Feed policy",
                "requires_admin": True
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\System",
                    "name": "PublishUserActivities",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable publishing user activities",
                "requires_admin": True
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\System",
                    "name": "UploadUserActivities",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable uploading user activities",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "registry_delete",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\System",
                    "name": "EnableActivityFeed"
                }
            },
            {
                "type": "registry_delete",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\System",
                    "name": "PublishUserActivities"
                }
            },
            {
                "type": "registry_delete",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\System",
                    "name": "UploadUserActivities"
                }
            }
        ]
    },
    {
        "id": "disable_advertising_id",
        "name": "Disable Advertising ID",
        "description": "Prevents apps from using your advertising ID for cross-app targeted ads.",
        "category": "privacy",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "Sophia-Script",
        "tags": ["ads", "advertising", "tracking"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\AdvertisingInfo",
                    "name": "Enabled",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\AdvertisingInfo",
                    "name": "Enabled",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable advertising ID"
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\AdvertisingInfo",
                    "name": "Enabled",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Re-enable advertising ID"
            }
        ]
    },
    {
        "id": "disable_location_tracking",
        "name": "Disable Location Tracking",
        "description": "Disables the Windows location platform. Apps will not be able to access your GPS or network location.",
        "category": "privacy",
        "risk_level": "caution",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "O&O-ShutUp10",
        "tags": ["location", "gps", "privacy"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\CapabilityAccessManager\\ConsentStore\\location",
                    "name": "Value",
                    "expected": "Deny"
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\CapabilityAccessManager\\ConsentStore\\location",
                    "name": "Value",
                    "value": "Deny",
                    "value_type": "String"
                },
                "description": "Deny location access globally",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\CapabilityAccessManager\\ConsentStore\\location",
                    "name": "Value",
                    "value": "Allow",
                    "value_type": "String"
                },
                "description": "Re-allow location access globally"
            }
        ]
    },
    {
        "id": "disable_diagnostic_data_viewer",
        "name": "Disable Diagnostic Data",
        "description": "Disables the Connected User Experiences and Telemetry service (DiagTrack) which sends diagnostic data.",
        "category": "privacy",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["diagnostics", "telemetry", "diagtrack"],
        "check_state": [
            {
                "type": "service_status",
                "params": {"name": "DiagTrack", "expected_startup": "Disabled"}
            }
        ],
        "apply": [
            {
                "type": "service_set",
                "params": {"name": "DiagTrack", "startup_type": "Disabled"},
                "description": "Disable DiagTrack service",
                "requires_admin": True
            },
            {
                "type": "service_set",
                "params": {"name": "dmwappushservice", "startup_type": "Disabled"},
                "description": "Disable WAP Push Message Routing",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "service_set",
                "params": {"name": "DiagTrack", "startup_type": "Automatic"},
                "description": "Re-enable DiagTrack"
            },
            {
                "type": "service_set",
                "params": {"name": "dmwappushservice", "startup_type": "Manual"},
                "description": "Re-enable WAP Push"
            }
        ]
    },
    {
        "id": "disable_feedback_notifications",
        "name": "Disable Feedback Prompts",
        "description": "Stops Windows from asking 'How likely are you to recommend Windows?' and similar feedback popups.",
        "category": "privacy",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "Sophia-Script",
        "tags": ["feedback", "notifications", "popups"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Siuf\\Rules",
                    "name": "NumberOfSIUFInPeriod",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Siuf\\Rules",
                    "name": "NumberOfSIUFInPeriod",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Set feedback frequency to zero"
            }
        ],
        "revert": [
            {
                "type": "registry_delete",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Siuf\\Rules",
                    "name": "NumberOfSIUFInPeriod"
                },
                "description": "Remove feedback frequency override"
            }
        ]
    },
    {
        "id": "disable_tailored_experiences",
        "name": "Disable Tailored Experiences",
        "description": "Prevents Microsoft from using your diagnostic data to personalise tips, ads, and recommendations.",
        "category": "privacy",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "Sophia-Script",
        "tags": ["tailored", "personalization", "ads"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Privacy",
                    "name": "TailoredExperiencesWithDiagnosticDataEnabled",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Privacy",
                    "name": "TailoredExperiencesWithDiagnosticDataEnabled",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable tailored experiences"
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Privacy",
                    "name": "TailoredExperiencesWithDiagnosticDataEnabled",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Re-enable tailored experiences"
            }
        ]
    },

    # ═══════════════════════════════════════════════════════════════════
    # PERFORMANCE TWEAKS
    # ═══════════════════════════════════════════════════════════════════

    {
        "id": "disable_hibernation",
        "name": "Disable Hibernation",
        "description": "Disables hibernation and fast startup. Reclaims disk space equal to your RAM size (hiberfil.sys).",
        "category": "performance",
        "risk_level": "caution",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["hibernation", "fast-startup", "disk-space", "power"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKLM",
                    "path": "SYSTEM\\CurrentControlSet\\Control\\Power",
                    "name": "HibernateEnabled",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SYSTEM\\CurrentControlSet\\Control\\Power",
                    "name": "HibernateEnabled",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable hibernate via registry",
                "requires_admin": True
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Power",
                    "name": "HiberbootEnabled",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable fast startup (hiberboot)",
                "requires_admin": True
            },
            {
                "type": "powershell",
                "params": {"code": "powercfg /hibernate off"},
                "description": "Run powercfg to remove hiberfil.sys",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SYSTEM\\CurrentControlSet\\Control\\Power",
                    "name": "HibernateEnabled",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Re-enable hibernate"
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Power",
                    "name": "HiberbootEnabled",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Re-enable fast startup"
            },
            {
                "type": "powershell",
                "params": {"code": "powercfg /hibernate on"},
                "description": "Run powercfg to restore hiberfil.sys"
            }
        ]
    },
    {
        "id": "disable_search_indexing",
        "name": "Disable Windows Search Indexing",
        "description": "Disables the Windows Search indexer service. Reduces disk and CPU usage but makes file searches slower.",
        "category": "performance",
        "risk_level": "caution",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "W4RH4WK/Debloat-Windows-10",
        "tags": ["search", "indexing", "disk", "cpu"],
        "check_state": [
            {
                "type": "service_status",
                "params": {"name": "WSearch", "expected_startup": "Disabled"}
            }
        ],
        "apply": [
            {
                "type": "service_set",
                "params": {"name": "WSearch", "startup_type": "Disabled"},
                "description": "Disable Windows Search service",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "service_set",
                "params": {"name": "WSearch", "startup_type": "Automatic"},
                "description": "Re-enable Windows Search service"
            }
        ]
    },
    {
        "id": "disable_sysmain",
        "name": "Disable SysMain (Superfetch)",
        "description": "Disables the SysMain/Superfetch service. Can reduce disk thrashing on HDDs; SSDs rarely benefit from it.",
        "category": "performance",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["superfetch", "sysmain", "disk", "ram"],
        "check_state": [
            {
                "type": "service_status",
                "params": {"name": "SysMain", "expected_startup": "Disabled"}
            }
        ],
        "apply": [
            {
                "type": "service_set",
                "params": {"name": "SysMain", "startup_type": "Disabled"},
                "description": "Disable SysMain service",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "service_set",
                "params": {"name": "SysMain", "startup_type": "Automatic"},
                "description": "Re-enable SysMain service"
            }
        ]
    },
    {
        "id": "ultimate_performance_plan",
        "name": "Enable Ultimate Performance Plan",
        "description": "Activates the hidden Ultimate Performance power plan for maximum CPU/GPU performance. Higher power consumption.",
        "category": "performance",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["power-plan", "performance", "cpu", "gpu"],
        "check_state": [
            {
                "type": "powershell_check",
                "params": {
                    "code": "$plan = powercfg /getactivescheme; $plan -match 'e9a42b02-d5df-448d-aa00-03f14749eb61'"
                }
            }
        ],
        "apply": [
            {
                "type": "powershell",
                "params": {
                    "code": "powercfg /duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61 2>$null; powercfg /setactive e9a42b02-d5df-448d-aa00-03f14749eb61"
                },
                "description": "Activate Ultimate Performance power plan",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "powershell",
                "params": {
                    "code": "powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e"
                },
                "description": "Switch back to Balanced power plan"
            }
        ]
    },
    {
        "id": "disable_startup_delay",
        "name": "Disable Startup Delay",
        "description": "Removes the artificial 10-second startup delay Windows adds before launching startup programs.",
        "category": "performance",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": True,
        "reversible": True,
        "source_repo": "Sophia-Script",
        "tags": ["startup", "boot", "speed"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Serialize",
                    "name": "StartupDelayInMSec",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Serialize",
                    "name": "StartupDelayInMSec",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Set startup delay to 0ms"
            }
        ],
        "revert": [
            {
                "type": "registry_delete",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Serialize",
                    "name": "StartupDelayInMSec"
                },
                "description": "Remove startup delay override (restores default 10s)"
            }
        ]
    },

    # ═══════════════════════════════════════════════════════════════════
    # GAMING TWEAKS
    # ═══════════════════════════════════════════════════════════════════

    {
        "id": "disable_game_dvr",
        "name": "Disable Game DVR / Game Bar",
        "description": "Disables Xbox Game Bar and Game DVR background recording. Reclaims GPU resources for games.",
        "category": "gaming",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["game-dvr", "game-bar", "xbox", "fps", "gpu"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR",
                    "name": "AllowGameDVR",
                    "expected": 0
                }
            },
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "System\\GameConfigStore",
                    "name": "GameDVR_Enabled",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR",
                    "name": "AllowGameDVR",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable Game DVR via group policy",
                "requires_admin": True
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "System\\GameConfigStore",
                    "name": "GameDVR_Enabled",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable Game DVR in user config"
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\GameDVR",
                    "name": "AppCaptureEnabled",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable app capture"
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SOFTWARE\\Policies\\Microsoft\\Windows\\GameDVR",
                    "name": "AllowGameDVR",
                    "value": 1,
                    "value_type": "DWord"
                }
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "System\\GameConfigStore",
                    "name": "GameDVR_Enabled",
                    "value": 1,
                    "value_type": "DWord"
                }
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\GameDVR",
                    "name": "AppCaptureEnabled",
                    "value": 1,
                    "value_type": "DWord"
                }
            }
        ]
    },
    {
        "id": "disable_fullscreen_optimizations",
        "name": "Disable Fullscreen Optimizations",
        "description": "Disables Windows fullscreen optimizations globally. Can reduce input lag and micro-stuttering in games.",
        "category": "gaming",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["fullscreen", "gaming", "input-lag", "stutter"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "System\\GameConfigStore",
                    "name": "GameDVR_FSEBehavior",
                    "expected": 2
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "System\\GameConfigStore",
                    "name": "GameDVR_FSEBehavior",
                    "value": 2,
                    "value_type": "DWord"
                },
                "description": "Disable fullscreen optimizations"
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "System\\GameConfigStore",
                    "name": "GameDVR_FSEBehaviorMode",
                    "value": 2,
                    "value_type": "DWord"
                },
                "description": "Set FSE behavior mode"
            }
        ],
        "revert": [
            {
                "type": "registry_delete",
                "params": {
                    "hive": "HKCU",
                    "path": "System\\GameConfigStore",
                    "name": "GameDVR_FSEBehavior"
                }
            },
            {
                "type": "registry_delete",
                "params": {
                    "hive": "HKCU",
                    "path": "System\\GameConfigStore",
                    "name": "GameDVR_FSEBehaviorMode"
                }
            }
        ]
    },

    # ═══════════════════════════════════════════════════════════════════
    # UI TWEAKS
    # ═══════════════════════════════════════════════════════════════════

    {
        "id": "show_file_extensions",
        "name": "Show File Extensions",
        "description": "Shows file extensions for all files in Explorer. Important for security — identifies disguised executables.",
        "category": "ui",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "Sophia-Script",
        "tags": ["explorer", "file-extensions", "security"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "HideFileExt",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "HideFileExt",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Show file extensions"
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "HideFileExt",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Hide file extensions"
            }
        ]
    },
    {
        "id": "show_hidden_files",
        "name": "Show Hidden Files",
        "description": "Makes hidden files and folders visible in File Explorer.",
        "category": "ui",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "W4RH4WK/Debloat-Windows-10",
        "tags": ["explorer", "hidden-files"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "Hidden",
                    "expected": 1
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "Hidden",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Show hidden files"
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "Hidden",
                    "value": 2,
                    "value_type": "DWord"
                },
                "description": "Hide hidden files"
            }
        ]
    },
    {
        "id": "explorer_open_to_this_pc",
        "name": "Open Explorer to This PC",
        "description": "Sets File Explorer to open to 'This PC' instead of 'Quick Access' by default.",
        "category": "ui",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "W4RH4WK/Debloat-Windows-10",
        "tags": ["explorer", "this-pc", "quick-access"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "LaunchTo",
                    "expected": 1
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "LaunchTo",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Set Explorer to open to This PC"
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced",
                    "name": "LaunchTo",
                    "value": 2,
                    "value_type": "DWord"
                },
                "description": "Set Explorer to open to Quick Access"
            }
        ]
    },
    {
        "id": "disable_sticky_keys",
        "name": "Disable Sticky Keys Prompt",
        "description": "Disables the Sticky Keys activation shortcut (5x Shift press). Prevents accidental popups during gaming.",
        "category": "ui",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "W4RH4WK/Debloat-Windows-10",
        "tags": ["sticky-keys", "accessibility", "gaming"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "Control Panel\\Accessibility\\StickyKeys",
                    "name": "Flags",
                    "expected": "506"
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "Control Panel\\Accessibility\\StickyKeys",
                    "name": "Flags",
                    "value": "506",
                    "value_type": "String"
                },
                "description": "Disable Sticky Keys shortcut"
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "Control Panel\\Accessibility\\ToggleKeys",
                    "name": "Flags",
                    "value": "58",
                    "value_type": "String"
                },
                "description": "Disable Toggle Keys shortcut"
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "Control Panel\\Accessibility\\StickyKeys",
                    "name": "Flags",
                    "value": "510",
                    "value_type": "String"
                },
                "description": "Re-enable Sticky Keys shortcut"
            },
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "Control Panel\\Accessibility\\ToggleKeys",
                    "name": "Flags",
                    "value": "62",
                    "value_type": "String"
                },
                "description": "Re-enable Toggle Keys shortcut"
            }
        ]
    },

    # ═══════════════════════════════════════════════════════════════════
    # SERVICES TWEAKS
    # ═══════════════════════════════════════════════════════════════════

    {
        "id": "disable_remote_registry",
        "name": "Disable Remote Registry",
        "description": "Disables the Remote Registry service. Prevents external network access to your registry.",
        "category": "services",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "W4RH4WK/Debloat-Windows-10",
        "tags": ["remote-registry", "security", "service"],
        "check_state": [
            {
                "type": "service_status",
                "params": {"name": "RemoteRegistry", "expected_startup": "Disabled"}
            }
        ],
        "apply": [
            {
                "type": "service_set",
                "params": {"name": "RemoteRegistry", "startup_type": "Disabled"},
                "description": "Disable Remote Registry service",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "service_set",
                "params": {"name": "RemoteRegistry", "startup_type": "Manual"},
                "description": "Re-enable Remote Registry service"
            }
        ]
    },
    {
        "id": "disable_remote_assistance",
        "name": "Disable Remote Assistance",
        "description": "Disables Windows Remote Assistance. Prevents unsolicited remote connections.",
        "category": "services",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "O&O-ShutUp10",
        "tags": ["remote-assistance", "security"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKLM",
                    "path": "SYSTEM\\CurrentControlSet\\Control\\Remote Assistance",
                    "name": "fAllowToGetHelp",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SYSTEM\\CurrentControlSet\\Control\\Remote Assistance",
                    "name": "fAllowToGetHelp",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable Remote Assistance",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKLM",
                    "path": "SYSTEM\\CurrentControlSet\\Control\\Remote Assistance",
                    "name": "fAllowToGetHelp",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Re-enable Remote Assistance"
            }
        ]
    },
    {
        "id": "disable_xbox_services",
        "name": "Disable Xbox Background Services",
        "description": "Disables Xbox Live Auth, Game Save, and Networking services. Safe if you don't use Xbox features on PC.",
        "category": "services",
        "risk_level": "caution",
        "requires_admin": True,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "W4RH4WK/Debloat-Windows-10",
        "tags": ["xbox", "services", "background"],
        "check_state": [
            {
                "type": "service_status",
                "params": {"name": "XblAuthManager", "expected_startup": "Disabled"}
            }
        ],
        "apply": [
            {
                "type": "service_set",
                "params": {"name": "XblAuthManager", "startup_type": "Disabled"},
                "description": "Disable Xbox Live Auth Manager",
                "requires_admin": True
            },
            {
                "type": "service_set",
                "params": {"name": "XblGameSave", "startup_type": "Disabled"},
                "description": "Disable Xbox Live Game Save",
                "requires_admin": True
            },
            {
                "type": "service_set",
                "params": {"name": "XboxNetApiSvc", "startup_type": "Disabled"},
                "description": "Disable Xbox Live Networking",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "service_set",
                "params": {"name": "XblAuthManager", "startup_type": "Manual"},
                "description": "Re-enable Xbox Live Auth Manager"
            },
            {
                "type": "service_set",
                "params": {"name": "XblGameSave", "startup_type": "Manual"},
                "description": "Re-enable Xbox Live Game Save"
            },
            {
                "type": "service_set",
                "params": {"name": "XboxNetApiSvc", "startup_type": "Manual"},
                "description": "Re-enable Xbox Live Networking"
            }
        ]
    },

    # ═══════════════════════════════════════════════════════════════════
    # NETWORK TWEAKS
    # ═══════════════════════════════════════════════════════════════════

    {
        "id": "disable_nagle_algorithm",
        "name": "Disable Nagle's Algorithm",
        "description": "Disables TCP Nagle's Algorithm to reduce network latency. Beneficial for online gaming and real-time apps.",
        "category": "network",
        "risk_level": "safe",
        "requires_admin": True,
        "requires_reboot": True,
        "reversible": True,
        "source_repo": "ChrisTitusTech/winutil",
        "tags": ["nagle", "tcp", "latency", "gaming", "network"],
        "check_state": [
            {
                "type": "powershell_check",
                "params": {
                    "code": "$ifaces = Get-ChildItem 'HKLM:\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters\\Interfaces'; $found = $false; foreach ($i in $ifaces) { try { $v = Get-ItemPropertyValue $i.PSPath -Name 'TcpNoDelay' -ErrorAction Stop; if ($v -eq 1) { $found = $true } } catch {} }; $found"
                }
            }
        ],
        "apply": [
            {
                "type": "powershell",
                "params": {
                    "code": "Get-ChildItem 'HKLM:\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters\\Interfaces' | ForEach-Object { Set-ItemProperty $_.PSPath -Name 'TcpNoDelay' -Value 1 -Type DWord -Force; Set-ItemProperty $_.PSPath -Name 'TcpAckFrequency' -Value 1 -Type DWord -Force }"
                },
                "description": "Set TcpNoDelay and TcpAckFrequency on all interfaces",
                "requires_admin": True
            }
        ],
        "revert": [
            {
                "type": "powershell",
                "params": {
                    "code": "Get-ChildItem 'HKLM:\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters\\Interfaces' | ForEach-Object { Remove-ItemProperty $_.PSPath -Name 'TcpNoDelay' -ErrorAction SilentlyContinue; Remove-ItemProperty $_.PSPath -Name 'TcpAckFrequency' -ErrorAction SilentlyContinue }"
                },
                "description": "Remove TcpNoDelay and TcpAckFrequency overrides"
            }
        ]
    },

    # ═══════════════════════════════════════════════════════════════════
    # STORAGE TWEAKS
    # ═══════════════════════════════════════════════════════════════════

    {
        "id": "disable_storage_sense",
        "name": "Disable Storage Sense",
        "description": "Disables automatic Storage Sense that can delete temporary files and empty your recycle bin without asking.",
        "category": "storage",
        "risk_level": "safe",
        "requires_admin": False,
        "requires_reboot": False,
        "reversible": True,
        "source_repo": "Sophia-Script",
        "tags": ["storage-sense", "cleanup", "disk"],
        "check_state": [
            {
                "type": "registry_value",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\StorageSense\\Parameters\\StoragePolicy",
                    "name": "01",
                    "expected": 0
                }
            }
        ],
        "apply": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\StorageSense\\Parameters\\StoragePolicy",
                    "name": "01",
                    "value": 0,
                    "value_type": "DWord"
                },
                "description": "Disable Storage Sense"
            }
        ],
        "revert": [
            {
                "type": "registry_set",
                "params": {
                    "hive": "HKCU",
                    "path": "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\StorageSense\\Parameters\\StoragePolicy",
                    "name": "01",
                    "value": 1,
                    "value_type": "DWord"
                },
                "description": "Re-enable Storage Sense"
            }
        ]
    },
]


# ═══════════════════════════════════════════════════════════════════════
# Master list — collected from all categories above
# ═══════════════════════════════════════════════════════════════════════

ALL_TWEAK_DEFINITIONS: list = PRIVACY_TWEAKS  # Single flat list
