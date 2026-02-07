# Aether

Advanced Hardware Monitoring and Optimization Application for Windows

A comprehensive system monitoring tool built with Python and PySide6, featuring real-time hardware monitoring, intelligent optimization recommendations, and one-click maintenance actions.

![Aether Dashboard](docs/Aether_Workflow.png)

## ✨ Features

### 🔍 **Real-Time Hardware Monitoring**
- **CPU Monitoring**: Usage, frequency, temperature, and core details
- **GPU Monitoring**: NVIDIA/AMD GPU stats, memory usage, temperature
- **Memory Monitoring**: RAM usage, virtual memory, and optimization
- **Storage Monitoring**: Drive usage, read/write speeds, health status
- **Network Monitoring**: Bandwidth usage, connection status, throughput
- **Temperature Summary**: Aggregated thermal monitoring across all components
- **System Information**: Comprehensive OS and hardware details

### 🧠 **Intelligent Analysis**
- **Health Score**: 0-100 system health rating based on multiple factors
- **Smart Recommendations**: Personalized optimization suggestions
- **Priority Alerts**: Color-coded warnings for critical system issues
- **Performance Insights**: Real-time analysis of system bottlenecks

### ⚡ **Quick Actions**
- **RAM Clearing**: Free up system memory instantly
- **Disk Cleanup**: Remove temporary files and system cache
- **Registry Optimization**: Clean and optimize Windows registry
- **Network Reset**: Clear DNS cache and reset network settings
- **System Tuning**: Apply performance optimizations and tweaks

### 🎨 **Modern UI/UX**
- **Dark Theme**: Professional dark interface with gradients
- **Card-Based Layout**: Organized dashboard with modular components
- **Real-Time Updates**: Live data refresh every second
- **Responsive Design**: Adapts to different screen sizes
- **Smooth Animations**: Polished transitions and hover effects

## 🚀 Getting Started

### Prerequisites
- **Python 3.11+** (recommended)
- **Windows 10/11** (64-bit)
- **Administrator privileges** (recommended for full functionality)

### Installation

1. **Clone or Download**
   ```bash
   git clone https://github.com/yourusername/aether.git
   cd aether
   ```

2. **Install Dependencies**
   ```bash
   # Using Poetry (recommended)
   pip install poetry
   poetry install

   # Or using pip
   pip install -r requirements.txt
   ```

3. **Launch Application**
   ```bash
   # Main application
   python main.py

   # Or use provided launchers
   ./run_aether.bat          # Standard launcher
   ./run_aether_admin.vbs    # Admin mode launcher
   ./run_aether_silent.vbs   # Silent background mode
   ```

## 📋 System Requirements

### Minimum Requirements
- **OS**: Windows 10 (64-bit)
- **RAM**: 4GB
- **Storage**: 100MB free space
- **Display**: 1920x1080 resolution

### Recommended Requirements
- **OS**: Windows 11 (64-bit)
- **RAM**: 8GB+
- **Storage**: 500MB free space
- **Display**: 2560x1440 resolution or higher

## 🏗️ Architecture

```
Aether/
├── core/                    # Core system modules
│   ├── unified_monitor.py   # Hardware monitoring engine
│   ├── memory_manager.py    # RAM optimization
│   ├── cleanup_engine.py    # Disk cleanup
│   ├── registry_tweaks.py   # Registry optimization
│   └── tweak_engine.py      # System tweaks
├── ui/                      # User interface
│   ├── main_window.py       # Main application window
│   ├── modern_components.py # Dashboard cards
│   ├── splash_screen.py     # Startup splash
│   └── content_pages/       # Feature pages
├── main.py                  # Application entry point
├── pyproject.toml          # Project configuration
└── run_aether.*            # Launch scripts
```

## 🔧 Configuration

### Settings File
Aether uses `aether_settings.json` for configuration:

```json
{
  "theme": "dark",
  "auto_start": false,
  "update_interval": 1000,
  "enable_logging": true,
  "log_level": "INFO"
}
```

### Environment Variables
- `AETHER_LOG_LEVEL`: Set logging level (DEBUG, INFO, WARNING, ERROR)
- `AETHER_NO_ADMIN`: Skip administrator privilege checks
- `AETHER_PORTABLE`: Run in portable mode

## 📊 Dashboard Cards

Aether's dashboard includes 10+ monitoring cards:

1. **CPU Monitor** - Processor usage and temperature
2. **Memory Monitor** - RAM usage and optimization
3. **GPU Monitor** - Graphics card statistics
4. **Network Monitor** - Bandwidth and connectivity
5. **Storage Monitor** - Drive usage and health
6. **Temperature Summary** - Thermal monitoring overview
7. **Health Score** - System health rating
8. **Recommendations** - Optimization suggestions
9. **Quick Actions** - One-click maintenance
10. **System Information** - OS and hardware details

## 🛠️ Development

### Setting Up Development Environment
```bash
# Install development dependencies
poetry install --with dev

# Run tests
poetry run pytest

# Run linting
poetry run black .
poetry run isort .
```

### Building Executable
```bash
# Using PyInstaller
poetry run pyinstaller --onefile --windowed main.py

# Or using cx_Freeze
poetry run python setup.py build
```

### Code Structure
- **Separation of Concerns**: UI, business logic, and data layers
- **Modular Design**: Each feature in separate modules
- **Error Handling**: Comprehensive exception handling
- **Logging**: Structured logging throughout the application

## 📈 Performance

- **Real-time Updates**: < 100ms response time
- **Memory Usage**: ~50MB base memory footprint
- **CPU Usage**: < 2% during normal operation
- **Battery Impact**: Minimal power consumption

## 🔒 Security & Privacy

- **No Data Collection**: All monitoring is local only
- **Administrator Rights**: Optional, only for advanced features
- **Secure Storage**: Settings stored locally in JSON format
- **Open Source**: Fully auditable codebase

## 🐛 Troubleshooting

### Common Issues

**Application won't start**
- Ensure Python 3.11+ is installed
- Check administrator privileges
- Verify all dependencies are installed

**High CPU usage**
- Reduce update frequency in settings
- Close unnecessary background applications
- Check for conflicting monitoring software

**Missing hardware data**
- Run as administrator for full access
- Update device drivers
- Check Windows services (WMI, Performance Counters)

### Logs
Logs are stored in the `logs/` directory with detailed error information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 style guidelines
- Add tests for new features
- Update documentation
- Maintain backward compatibility

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **PySide6** for the Qt framework
- **psutil** for system monitoring
- **NVIDIA Management Library** for GPU monitoring
- **WMI** for Windows system information

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/aether/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/aether/discussions)
- **Documentation**: [Wiki](https://github.com/yourusername/aether/wiki)

---

**Made with ❤️ for Windows users who demand the best from their systems.**