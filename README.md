# 🌐 WebPulse

> **Lightweight Website Health Intelligence Detection Engine CLI**
> 轻量级网站健康智能检测引擎 CLI

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

---

## 简体中文

### 🎉 项目介绍

**WebPulse** 是一款零依赖（仅标准库+轻量级第三方包）的网站健康智能检测命令行工具。它能够对目标网站进行 **36+ 项全面检测**，覆盖 SSL/TLS 证书、安全头、DNS 配置、性能指标、SEO 优化和无障碍访问等 **7 大类别**，并在终端中以精美的 Rich 格式输出健康评分报告。

**灵感来源**：开发者需要一个自托管的、无需安装 Chrome/Chromium 的轻量网站健康检查工具，而非依赖 UptimeRobot 等付费服务的受限免费版。

**差异化亮点**：
- 🔬 **纯 Python 实现**：无需安装 Chrome/Chromium，零系统依赖陷阱
- 📊 **智能健康评分**：0-100 分量化网站健康状态，一目了然
- 📤 **多格式报告导出**：支持 JSON 和 Markdown 格式导出
- 🎯 **灵活的检测控制**：可按类别、按需跳过，支持 CI/CD 集成
- 🚀 **异步高性能**：基于 httpx 异步 HTTP 客户端，快速完成检测

### ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🔗 **连通性检测** | DNS 解析、HTTP 状态码、响应时间评估 |
| 🔒 **SSL/TLS 检测** | 证书有效期、TLS 版本、加密套件强度、主机名匹配 |
| 🛡️ **安全头检测** | HSTS、CSP、X-Frame-Options、X-Content-Type-Options 等 8 项安全头 |
| 🌐 **DNS 记录检测** | A/AAAA/MX/NS/TXT/CAA 记录、SPF/DMARC 邮件安全 |
| ⚡ **性能检测** | 内容压缩、缓存策略、页面大小、内联资源分析 |
| 🔍 **SEO 检测** | 页面标题、Meta 描述、H1 标签、Open Graph、Canonical URL |
| ♿ **无障碍检测** | 图片 Alt 文本、表单标签、语义化地标、ARIA 属性 |

### 🚀 快速开始

**环境要求**：Python 3.9+

```bash
# 安装
pip install webpulse

# 扫描网站
webpulse scan https://example.com

# 查看版本
webpulse --version

# 查看可用检测类别
webpulse categories
```

### 📖 详细使用指南

```bash
# 完整扫描（所有类别）
webpulse scan https://example.com

# 仅检测 SSL 和安全头
webpulse scan https://example.com --category ssl
webpulse scan https://example.com --category security

# 跳过特定类别
webpulse scan https://example.com --no-dns --no-seo

# 显示详细信息
webpulse scan https://example.com --verbose

# 导出 JSON 报告
webpulse scan https://example.com --json report.json

# 导出 Markdown 报告
webpulse scan https://example.com --markdown report.md

# 自定义超时时间（秒）
webpulse scan https://example.com --timeout 20

# 组合使用
webpulse scan https://example.com -c ssl -v -j ssl_report.json
```

### 💡 设计思路与迭代规划

**设计理念**：以"零系统依赖、开箱即用"为核心，让开发者在任何 Python 环境中都能快速获取网站健康报告。

**技术选型**：
- `typer`：现代化 CLI 框架，自动生成帮助信息
- `rich`：终端富文本渲染，精美报告输出
- `httpx`：异步 HTTP 客户端，支持 HTTP/2
- `dnspython`：纯 Python DNS 查询库

**后续迭代**：
- [ ] 支持 HTML 报告导出
- [ ] 支持批量扫描（从文件读取 URL 列表）
- [ ] 支持配置文件驱动（自定义检测规则）
- [ ] 支持 Webhook 通知（Slack/Discord/飞书）
- [ ] 支持 CI/CD GitHub Actions 集成

### 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！请遵循以下规范：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feat/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feat/amazing-feature`)
5. 发起 Pull Request

提交信息请遵循 [Angular 提交规范](https://www.conventionalcommits.org/)。

### 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

## 繁體中文

### 🎉 專案介紹

**WebPulse** 是一款零依賴（僅標準庫+輕量級第三方套件）的網站健康智慧偵測命令列工具。它能夠對目標網站進行 **36+ 項全面偵測**，涵蓋 SSL/TLS 憑證、安全標頭、DNS 設定、效能指標、SEO 最佳化和無障礙存取等 **7 大類別**，並在終端中以精美的 Rich 格式輸出健康評分報告。

**靈感來源**：開發者需要一個自託管的、無需安裝 Chrome/Chromium 的輕量網站健康檢查工具，而非依賴 UptimeRobot 等付費服務的受限免費版。

**差異化亮點**：
- 🔬 **純 Python 實作**：無需安裝 Chrome/Chromium，零系統依賴陷阱
- 📊 **智慧健康評分**：0-100 分量化網站健康狀態，一目了然
- 📤 **多格式報告匯出**：支援 JSON 和 Markdown 格式匯出
- 🎯 **靈活的偵測控制**：可依類別、按需跳過，支援 CI/CD 整合
- 🚀 **非同步高效能**：基於 httpx 非同步 HTTP 用戶端，快速完成偵測

### ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🔗 **連通性偵測** | DNS 解析、HTTP 狀態碼、回應時間評估 |
| 🔒 **SSL/TLS 偵測** | 憑證有效期、TLS 版本、加密套件強度、主機名稱匹配 |
| 🛡️ **安全標頭偵測** | HSTS、CSP、X-Frame-Options、X-Content-Type-Options 等 8 項安全標頭 |
| 🌐 **DNS 記錄偵測** | A/AAAA/MX/NS/TXT/CAA 記錄、SPF/DMARC 郵件安全 |
| ⚡ **效能偵測** | 內容壓縮、快取策略、頁面大小、內嵌資源分析 |
| 🔍 **SEO 偵測** | 頁面標題、Meta 描述、H1 標籤、Open Graph、Canonical URL |
| ♿ **無障礙偵測** | 圖片 Alt 文字、表單標籤、語義化地標、ARIA 屬性 |

### 🚀 快速開始

**環境需求**：Python 3.9+

```bash
# 安裝
pip install webpulse

# 掃描網站
webpulse scan https://example.com

# 查看版本
webpulse --version

# 查看可用偵測類別
webpulse categories
```

### 📖 詳細使用指南

```bash
# 完整掃描（所有類別）
webpulse scan https://example.com

# 僅偵測 SSL 和安全標頭
webpulse scan https://example.com --category ssl
webpulse scan https://example.com --category security

# 跳過特定類別
webpulse scan https://example.com --no-dns --no-seo

# 顯示詳細資訊
webpulse scan https://example.com --verbose

# 匯出 JSON 報告
webpulse scan https://example.com --json report.json

# 匯出 Markdown 報告
webpulse scan https://example.com --markdown report.md

# 自訂逾時時間（秒）
webpulse scan https://example.com --timeout 20
```

### 💡 設計思路與迭代規劃

**設計理念**：以「零系統依賴、開箱即用」為核心，讓開發者在任何 Python 環境中都能快速取得網站健康報告。

**後續迭代**：
- [ ] 支援 HTML 報告匯出
- [ ] 支援批次掃描（從檔案讀取 URL 列表）
- [ ] 支援設定檔驅動（自訂偵測規則）
- [ ] 支援 Webhook 通知（Slack/Discord/飛書）
- [ ] 支援 CI/CD GitHub Actions 整合

### 🤝 貢獻指南

歡迎提交 Issue 和 Pull Request！請遵循 [Angular 提交規範](https://www.conventionalcommits.org/)。

### 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

## English

### 🎉 Introduction

**WebPulse** is a zero-dependency (standard library + lightweight third-party packages only) website health intelligence detection CLI tool. It performs **36+ comprehensive checks** across **7 categories** — SSL/TLS certificates, security headers, DNS configuration, performance metrics, SEO optimization, and accessibility — then outputs a beautifully formatted health score report in your terminal using Rich.

**Inspiration**: Developers need a self-hosted, lightweight website health checker that works without installing Chrome/Chromium, rather than relying on limited free tiers of paid services like UptimeRobot.

**Differentiation Highlights**:
- 🔬 **Pure Python Implementation**: No Chrome/Chromium required, zero system dependency traps
- 📊 **Intelligent Health Scoring**: 0-100 score quantifying website health at a glance
- 📤 **Multi-format Report Export**: JSON and Markdown export support
- 🎯 **Flexible Check Control**: Filter by category, skip as needed, CI/CD friendly
- 🚀 **Async & High Performance**: Built on httpx async HTTP client for fast scanning

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🔗 **Connectivity** | DNS resolution, HTTP status code, response time evaluation |
| 🔒 **SSL/TLS** | Certificate validity, TLS version, cipher strength, hostname match |
| 🛡️ **Security Headers** | HSTS, CSP, X-Frame-Options, X-Content-Type-Options, and 8 more headers |
| 🌐 **DNS Records** | A/AAAA/MX/NS/TXT/CAA records, SPF/DMARC email security |
| ⚡ **Performance** | Content compression, caching strategy, page size, inline resource analysis |
| 🔍 **SEO** | Page title, meta description, H1 tags, Open Graph, canonical URL |
| ♿ **Accessibility** | Image alt text, form labels, semantic landmarks, ARIA attributes |

### 🚀 Quick Start

**Requirements**: Python 3.9+

```bash
# Install
pip install webpulse

# Scan a website
webpulse scan https://example.com

# Check version
webpulse --version

# List available check categories
webpulse categories
```

### 📖 Detailed Usage

```bash
# Full scan (all categories)
webpulse scan https://example.com

# Check only SSL and security headers
webpulse scan https://example.com --category ssl
webpulse scan https://example.com --category security

# Skip specific categories
webpulse scan https://example.com --no-dns --no-seo

# Show verbose output
webpulse scan https://example.com --verbose

# Export JSON report
webpulse scan https://example.com --json report.json

# Export Markdown report
webpulse scan https://example.com --markdown report.md

# Custom timeout (seconds)
webpulse scan https://example.com --timeout 20

# Combine options
webpulse scan https://example.com -c ssl -v -j ssl_report.json
```

### 💡 Design Philosophy & Roadmap

**Design Philosophy**: "Zero system dependencies, works out of the box" — enabling developers to get website health reports in any Python environment instantly.

**Tech Stack**:
- `typer`: Modern CLI framework with auto-generated help
- `rich`: Terminal rich text rendering for beautiful reports
- `httpx`: Async HTTP client with HTTP/2 support
- `dnspython`: Pure Python DNS query library

**Roadmap**:
- [ ] HTML report export
- [ ] Batch scanning (read URL list from file)
- [ ] Config file driven (custom check rules)
- [ ] Webhook notifications (Slack/Discord/Feishu)
- [ ] CI/CD GitHub Actions integration

### 🤝 Contributing

Issues and Pull Requests are welcome! Please follow these guidelines:

1. Fork this repository
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

Commit messages should follow the [Angular Commit Convention](https://www.conventionalcommits.org/).

### 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  <strong>Built with ❤️ by WebPulse Team</strong>
</p>
