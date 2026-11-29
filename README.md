# SphereCompixel

> 免费的本地图片压缩与格式转换工具。纯本地处理，图片不上传任何服务器。
>
> A free local image compression and format conversion tool. Everything runs
> on your machine — images never leave it.

官方网站 / Official website: [www.pcquick.cn](https://www.pcquick.cn)

---

## 目录 / Table of Contents

- [项目简介 / Introduction](#项目简介--introduction)
- [功能特性 / Features](#功能特性--features)
- [技术栈 / Tech Stack](#技术栈--tech-stack)
- [项目结构 / Project Structure](#项目结构--project-structure)
- [环境要求 / Requirements](#环境要求--requirements)
- [安装部署 / Installation](#安装部署--installation)
- [使用方式 / Usage](#使用方式--usage)
- [许可证 / License](#许可证--license)

---

## 项目简介 / Introduction

**中文**

网上的图片压缩工具大多要上传到服务器，涉及隐私的图片不方便。SphereCompixel
解决这个问题：压缩和格式转换全在本机完成，断网也能用。

体积目标：把手机拍的照片从 5MB 压到 500KB，肉眼几乎看不出差别。

**English**

Most online image compressors upload your files to a server, which is awkward
for anything private. SphereCompixel does the work locally: compression and
format conversion happen on your machine, and it works offline.

The target: shrink a 5 MB phone photo to 500 KB with no visible difference.

---

## 功能特性 / Features

| 功能 | 说明 |
|---|---|
| **批量压缩** | 一次处理整个文件夹 |
| **格式转换** | JPG / PNG / WebP / BMP / TIFF 互转 |
| **质量调节** | 1–100 可调，实时预览体积 |
| **尺寸缩放** | 按像素或百分比缩放 |
| **元数据清除** | 去掉 EXIF（含 GPS 位置） |
| **完全离线** | 不联网，不上传 |

| Feature | Description |
|---|---|
| **Batch compression** | Process a whole folder at once |
| **Format conversion** | JPG / PNG / WebP / BMP / TIFF |
| **Quality control** | 1–100 with live size preview |
| **Resizing** | By pixels or percentage |
| **Metadata stripping** | Remove EXIF, including GPS |
| **Fully offline** | No network, no uploads |

---

## 技术栈 / Tech Stack

| 层 | 技术 |
|---|---|
| 语言 | Python 3.10+ |
| 图像处理 | Pillow |
| 界面 | 命令行 / 脚本调用 |

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Imaging | Pillow |
| Interface | CLI / scriptable |

---

## 项目结构 / Project Structure

```
SphereCompixel/
├── main.py          入口
├── requirements.txt
└── output/          处理结果（运行时生成）
```

---

## 环境要求 / Requirements

- **Python** 3.10+
- **Pillow**

- **Python** 3.10+
- **Pillow**

---

## 安装部署 / Installation

### 1. 获取代码 / Clone

```bash
git clone https://github.com/YZP-PCQUICK/sphere-compixel.git
cd sphere-compixel
```

### 2. 创建虚拟环境 / Create a virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
```

### 3. 安装依赖 / Install dependencies

```bash
pip install -r requirements.txt
```

### 4. 运行 / Run

```bash
python main.py
```

---

## 使用方式 / Usage

**中文**

按提示输入源文件夹、目标格式和质量即可。处理结果默认输出到 `output/`。

**English**

Follow the prompts for source folder, target format, and quality. Results go
to `output/` by default.

> 建议先拿几张图试一下，确认质量满意再批量处理。
> Try a few images first to confirm quality before running a batch.

---

## 项目状态 / Project Status

**中文**

开发中。核心的压缩与转换已可用，批量队列和图形界面还在做。

**English**

In development. Core compression and conversion work; batch queueing and a GUI
are in progress.

---

## 许可证 / License

本项目采用 [MIT License](LICENSE)。

Licensed under the [MIT License](LICENSE).

---

<p align="center">
  <sub>图片瘦身，不出本机 · Smaller images, never leaving your machine</sub>
</p>
