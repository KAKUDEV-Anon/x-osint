# 🔍 OSINT-X - All-in-One OSINT Framework for Termux

[![Version](https://img.shields.io/badge/version-2.0.0--Termux-blue.svg)](https://github.com/KAKUDEV-Anon/OSINT-X)
[![Python](https://img.shields.io/badge/python-3.9+-green.svg)](https://www.python.org/)
[![Termux](https://img.shields.io/badge/Termux-Optimized-orange.svg)](https://termux.com/)
[![License](https://img.shields.io/badge/license-MIT-red.svg)](LICENSE)

> **"Knowledge is power. Use it wisely."**

OSINT-X is a powerful, all-in-one Open Source Intelligence framework optimized for Termux (Android). Built with lightweight libraries and a single-file architecture, it provides comprehensive OSINT capabilities without the bloat of traditional frameworks.

## 📋 Table of Contents

- [Features](#-features)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Modules](#-modules)
- [Usage Examples](#-usage-examples)
- [Command Line Options](#-command-line-options)
- [Report Formats](#-report-formats)
- [Screenshots](#-screenshots)
- [Requirements](#-requirements)
- [Disclaimer](#-disclaimer)
- [Contributing](#-contributing)
- [Author](#-author)
- [License](#-license)

## ✨ Features

### 🎯 Core Capabilities
- **Person Investigation**: Email validation, breach checking, name permutation generation
- **Domain Reconnaissance**: WHOIS, DNS records, subdomain enumeration, port scanning
- **Social Media Intelligence**: Cross-platform username search and profiling
- **Metadata Extraction**: PDF, EXIF, DOCX, XLSX metadata without heavy libraries
- **Geolocation Tools**: IP geolocation, reverse DNS, ASN lookup, traceroute
- **Dark Web Search**: Pastebin, GitHub code search, breach database queries
- **Search Engine Dorking**: DuckDuckGo, Google, Wayback Machine integration

### 🚀 Advanced Features
- **Correlation Engine**: Connect dots between different data points
- **Relationship Mapping**: Generate visual relationship graphs (Mermaid.js)
- **Password Intelligence**: Generate potential passwords from personal data
- **Multi-Format Reports**: JSON, HTML, CSV, Text, Terminal
- **Smart Caching**: SQLite3 database for efficient result storage
- **Threading Support**: Concurrent scraping for faster results
- **Rate Limiting**: Respectful web scraping with automatic throttling

### 📱 Termux Optimization
- **Single File**: Everything in one `osint_x.py` file
- **Lightweight**: Under 200MB memory usage
- **No Heavy Dependencies**: No Pillow, lxml, matplotlib, or GUI frameworks
- **ARM Compatible**: Works perfectly on Android ARM architecture
- **Pure Python**: Maximizes use of standard library modules

## 📥 Installation

### Termux Installation

```bash
# 1. Update Termux
pkg update && pkg upgrade

# 2. Install Python and dependencies
pkg install python python-pip
pkg install dnsutils whois traceroute

# 3. Install Python packages
pip install requests beautifulsoup4 dnspython python-whois colorama

# 4. Download OSINT-X
curl -O https://raw.githubusercontent.com/KAKUDEV-Anon/OSINT-X/main/osint_x.py

# 5. Make executable (optional)
chmod +x osint_x.py
```

Linux Installation

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install python3 python3-pip dnsutils whois traceroute

# Install Python packages
pip3 install requests beautifulsoup4 dnspython python-whois colorama

# Download OSINT-X
wget https://raw.githubusercontent.com/KAKUDEV-Anon/OSINT-X/main/osint_x.py
```

Windows Installation

```bash
# Install Python 3.9+ from python.org
# Then install required packages
pip install requests beautifulsoup4 dnspython python-whois colorama

# Download osint_x.py from the repository
```

🚀 Quick Start

Interactive Menu (Recommended)

```bash
python osint_x.py
```

This launches the interactive menu with 14 options:

```
╔═══════════════════════════════════════════════════════════════╗
║  OSINT-X Interactive Menu (Termux Optimized)                 ║
╠═══════════════════════════════════════════════════════════════╣
║  1. Person Investigation                                     ║
║  2. Domain Reconnaissance                                    ║
║  3. Social Media Intelligence                                ║
║  4. Metadata Extraction                                      ║
║  5. Geolocation Tools                                        ║
║  6. Dark Web Search                                          ║
║  7. Search Engine Dorking                                    ║
║  8. Correlation & Analysis                                   ║
║  9. Generate Report                                          ║
║  10. Password Intelligence                                   ║
║  11. View Cache                                              ║
║  12. Clear Cache                                             ║
║  13. About                                                   ║
║  14. Exit                                                    ║
╚═══════════════════════════════════════════════════════════════╝
```

Command Line Mode

```bash
# Email investigation
python osint_x.py -t "john.doe@email.com" -m email --deep

# Domain reconnaissance
python osint_x.py -t "example.com" -m domain --all

# Username search
python osint_x.py -t "johndoe" -m username

# Geolocation
python osint_x.py -t "192.168.1.1" -m geo

# Generate HTML report
python osint_x.py -t "example.com" -m domain --report html
```

📦 Modules

1. Person Investigation 🔍

· Email validation (regex pattern matching)
· SMTP verification (socket connection)
· Name permutation generator
· Username search across platforms
· Email breach check
· Phone number validation
· Social media presence detection

2. Domain Reconnaissance 🌐

· WHOIS lookup
· Subdomain enumeration (1000+ wordlist)
· DNS record query (A, MX, TXT, NS, CNAME)
· Reverse IP lookup
· Port scanning (common ports)
· SSL certificate inspection
· HTTP header analysis
· Technology stack detection

3. Social Media Intelligence 👥

· Twitter/X profile scraper
· GitHub user analysis
· Reddit user profile
· Instagram presence detection
· Cross-platform username search

4. Metadata Extraction 📄

· Image EXIF data (custom parser, no PIL)
· PDF metadata (regex-based extraction)
· DOCX metadata (ZIP + XML parsing)
· XLSX metadata (ZIP + XML parsing)
· File hash generation (MD5, SHA1, SHA256, SHA512)
· File type detection (magic bytes)

5. Geolocation Tools 🌍

· IP geolocation (ip-api.com)
· Reverse DNS lookup
· ASN lookup (whois)
· Traceroute
· CIDR calculator
· ISP detection

6. Dark Web Search 🕶️

· Pastebin public scrape
· Public breach data search
· GitHub code search
· .onion URL validation

7. Search Engine Dorking 🔎

· Google dorking
· DuckDuckGo scraper
· Wayback Machine check
· Custom search queries

💡 Usage Examples

Example 1: Investigating an Email Address

```bash
python osint_x.py -t "john.doe@gmail.com" -m email --deep
```

Output:

```
┌─────────────────────────────────────────────────────────────┐
│  EMAIL INVESTIGATION REPORT                               │
├─────────────────────────────────────────────────────────────┤
│  Target: john.doe@gmail.com                               │
│  Status: [✓] Valid                                        │
│  Breached: [✓] Yes (3 breaches)                          │
│  Associated Usernames: johndoe, john.doe, jdoe           │
│  Social Media Found:                                      │
│    ✓ Twitter: @johndoe (active)                          │
│    ✓ GitHub: johndoe (12 repos)                          │
│    ⚠ Reddit: johndoe (inactive)                         │
└─────────────────────────────────────────────────────────────┘
```

Example 2: Complete Domain Reconnaissance

```bash
python osint_x.py -t "example.com" -m domain --all --report html
```

This performs:

1. WHOIS lookup
2. DNS records query
3. Subdomain enumeration
4. Port scanning
5. HTTP header analysis
6. SSL certificate inspection
7. Generates HTML report

Example 3: Batch Processing

```bash
# Create a CSV file with targets
echo "john.doe@gmail.com" > targets.csv
echo "example.com" >> targets.csv
echo "192.168.1.1" >> targets.csv

# Process batch (coming soon)
python osint_x.py -i targets.csv -m batch --report json
```

🎛️ Command Line Options

```
usage: osint_x.py [-h] [-t TARGET] [-m {email,domain,username,geo,all}]
                  [--deep] [--all] [--report {terminal,json,html,csv,txt}]
                  [--graph] [--map] [--ai-summary] [-i INPUT] [--clear-cache]

OSINT-X - All-in-One OSINT Framework for Termux

optional arguments:
  -h, --help            show this help message and exit
  -t TARGET, --target TARGET
                        Target to investigate
  -m {email,domain,username,geo,all}, --module {email,domain,username,geo,all}
                        Module to use
  --deep                Perform deep investigation
  --all                 Perform all checks (for domain module)
  --report {terminal,json,html,csv,txt}
                        Generate report in specified format
  --graph               Generate graph output
  --map                 Generate map output
  --ai-summary          Generate AI summary
  -i INPUT, --input INPUT
                        Input file for batch processing
  --clear-cache         Clear cache and exit
```

📊 Report Formats

Terminal Report

Colorful, formatted output directly in your terminal with emojis and box characters.

JSON Report

Machine-readable format for integration with other tools.

```json
{
  "person": {
    "email": "john.doe@gmail.com",
    "valid": true,
    "breaches": {...},
    "social_media": {...}
  }
}
```

HTML Report

Beautiful, self-contained HTML page with CSS styling.

CSV Report

Tabular format for spreadsheet analysis.

Text Report

Plain text format with clear organization.

📸 Screenshots

Main Menu

https://via.placeholder.com/800x400?text=OSINT-X+Main+Menu

Domain Reconnaissance

https://via.placeholder.com/800x400?text=Domain+Reconnaissance

HTML Report

https://via.placeholder.com/800x400?text=HTML+Report

🔧 Requirements

System Requirements

· Python 3.9 or higher
· 200MB RAM minimum
· 50MB storage space
· Internet connection

Termux Packages

```bash
pkg install python python-pip dnsutils whois traceroute
```

Python Packages

```bash
pip install requests beautifulsoup4 dnspython python-whois colorama
```

Supported Platforms

· ✅ Termux (Android)
· ✅ Linux (Ubuntu, Debian, Kali)
· ✅ Windows (with Python 3.9+)
· ✅ macOS (with Python 3.9+)

⚠️ Disclaimer

LEGAL NOTICE: OSINT-X is designed for EDUCATIONAL and AUTHORIZED security testing purposes only. Users must have explicit permission to investigate any target. All data is publicly available.

DO NOT USE FOR:

· ❌ Stalking or harassment
· ❌ Unauthorized surveillance
· ❌ Illegal activities
· ❌ Identity theft
· ❌ Cyberbullying

By using this tool you agree to:

· ✅ Accept full responsibility for your actions
· ✅ Use the tool ethically and legally
· ✅ Not hold the author liable for misuse
· ✅ Comply with all applicable laws and regulations

🤝 Contributing

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a feature branch: git checkout -b feature/amazing-feature
3. Commit changes: git commit -m 'Add amazing feature'
4. Push to branch: git push origin feature/amazing-feature
5. Open a Pull Request

Development Guidelines

· Maintain single-file architecture
· Use only Termux-safe libraries
· Follow Python PEP 8 style guide
· Add docstrings for all functions
· Test on Termux before submitting

🛠️ Roadmap

· Batch processing for multiple targets
· AI-powered data correlation
· Shodan integration
· Real-time breach monitoring
· Mobile number carrier detection
· DNS zone transfer detection
· TLS fingerprinting
· More social media platforms
· Dark web onion links
· Email reputation scoring

👤 Author

KAKUDEV-Anon

· GitHub: @KAKUDEV-Anon
· Tool: OSINT-X v2.0.0-Termux
· Tagline: "Knowledge is power. Use it wisely."

📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

⭐ Support

If you find OSINT-X useful, please consider:

· ⭐ Starring the repository on GitHub
· 📢 Sharing with others
· 🐛 Reporting issues
· 💡 Suggesting features

---

Made with ❤️ for the security community

"The best OSINT tool is the one you understand and can modify. Use responsibly."

---

📚 Additional Resources

· OSINT Framework
· Termux Documentation
· Python Documentation
· BeautifulSoup Documentation
· Requests Documentation

---

Last Updated: 2026-07-31
Version: 2.0.0-Termux
