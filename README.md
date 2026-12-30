<p align="left"><img src="Editroom/Assets.xcassets/AppIcon.appiconset/icon_256x256@1x.png" width="108" alt="MDSS Studio 图标"></p>

# MDSS Studio

Mac 上的中文视频剪辑软件，基于开源项目 [Editroom](https://github.com/robbietilton/Editroom) 1.7.2 修改。

和原版相比：

- **中文界面**：菜单、按钮、提示、设置和弹窗都是中文，跟随系统语言。
- **中文字幕**：按标点和词语断句，不在词中间断开，字与字之间没有多余空格；中英混排正常。
- **中文搜索**：可以搜索片段里说过的中文。
- **与原版并存**：名称、图标和资料夹都是独立的，不会影响已安装的 Editroom。
- **不自动更新**：新版本需要手动下载。

## 安装

1. 打开本仓库的 **Actions** 页面，点最新一次打勾的“编译 Mac 版”，在页面底部下载 **MDSS-Studio**。
2. 解压后，把 **MDSS Studio** 拖进“应用程序”。
3. 第一次打开时，macOS 会提示无法验证开发者。到“系统设置 › 隐私与安全性”最下方，点“仍要打开”。

需要 macOS 14 或更新版本；自动字幕需要 macOS 26 或更新版本。

中文文字都在 [`Editroom/Resources/zh-Hans.lproj/Localizable.strings`](Editroom/Resources/zh-Hans.lproj/Localizable.strings)，改等号右边即可。

## 原作者与许可

原版 Editroom 由 Wonder Assembly LLC 开发，采用 [MIT 许可](LICENSE)。本项目是独立修改版，与原作者没有从属关系。以下是原版说明。

---

<p align="left"><img src="docs/readme-icon.png" width="108" alt="Editroom icon"></p>

# Editroom

Fast and powerful video editing for Mac. Free, open source, and always yours.

Editroom has the pro editing tools you need — color grading, speed ramps, transitions, audio mixing, loudness targets and exports in any shape — in a 7.5 MB app that plays 4K in realtime, with no proxies or buffering. Say what you want and watch Claude, ChatGPT or your Mac cut it for you.

Because it's open source, you can download the Xcode project and add, remove, or modify any feature to fit your workflow.

![Editroom](docs/screenshot.webp)

## Installation

Download the latest release from [GitHub Releases](https://github.com/robbietilton/Editroom/releases/latest), open the DMG and drag Editroom to Applications. Editroom checks for updates itself (Editroom › Check for Updates…).

## Features

### Editing
- Sharp from edit to export in 4K, in realtime: no lag, buffering, or proxies
- Opens any format: iPhone, Canon, Sony, Nikon and Fuji footage, and files macOS can't open itself (MXF, MKV, WebM…)
- Markers and in/out points, to mark the moments that matter and work on or export just part of your edit
- Split, ripple delete, close gaps, detach audio, duplicate, freeze frame and reverse
- Text and solids, on as many video and audio tracks as you need
- Transparent video overlays (ProRes 4444 and HEVC with alpha) in playback, scrubbing and export
- Editable keyboard shortcuts

### Color
- Color grading: load your own LUTs or pick a look, then fine-tune exposure, contrast, white balance and saturation
- Copy a grade from one clip and paste it onto others
- Video scopes beside the viewer: waveform, RGB parade and vectorscope, in SDR and HDR

### Speed and transitions
- Speed ramps: slow down part of a clip, then ease back to normal speed
- Dissolve, dip to black or wipe between clips
- Fade picture and sound in and out, with a choice of curves

### Audio
- Cut to the beat: cuts land on the beat of your music automatically
- Solo, mute and set levels per track, with meters and waveforms
- Even out audio levels across clips
- Equalizer on any sound clip: presets like Clearer Voice and Background Music, or set Bass, Mid and Treble yourself
- Voice Isolation: keep the voice and take out background noise

### Export
- Loudness targets: export at the right level for YouTube, podcasts or broadcast (-14 LUFS and others), no audio know-how needed
- Export any shape: turn one edit into vertical, square or portrait, and choose what stays in frame

### Find any moment
- Search for what's in a clip: people, places and things (beach, car, night, laughing, dog…)
- Every clip is transcribed, so you can search what was said

### Magic
Say what you want, and watch it get cut. Type a request like *"Make an intro montage from the best moments. Cut to the beat. Slow-mo on @birthday-party when cake is thrown"* and pick who does the work:

- **Claude** — uses your Claude plan, through the Claude app
- **ChatGPT** — uses your ChatGPT plan, through ChatGPT or Codex
- **Local** — runs entirely on your Mac with Apple's on-device model, with nothing sent anywhere

Mention a clip with `@` or point at the playhead with `@playhead`. Every Magic edit can be undone.

### Works with AI agents
- Claude and ChatGPT can edit an open project directly over MCP, with their own cursor on the timeline. Connect them in Settings › Magic; no API keys needed.

## Requirements

- macOS 14 or later on a Mac with Apple silicon
- Magic's Local option needs Apple Intelligence (macOS 26 or later)
- Magic's Claude and ChatGPT options need the Claude app, or ChatGPT / Codex, signed in to your plan
- Xcode 26 or later (to build from source)

## Building

Open `Editroom.xcodeproj` and run the **Editroom** scheme.

## Releasing

`scripts/release.sh` builds a Release version, signs it with Developer ID, notarizes and staples it, and packages it into `dist/Editroom-<version>.dmg`. `scripts/publish.sh` then creates the GitHub Release and updates the Sparkle feed (`appcast.xml`).

They need, all kept outside this repository:

- a **Developer ID Application** certificate in the login keychain
- notarization credentials saved with `xcrun notarytool store-credentials "editroom-notary" …`
- the Sparkle signing key in the login keychain (`generate_keys --account editroom`)
- [`create-dmg`](https://github.com/create-dmg/create-dmg) (`brew install create-dmg`) and [`gh`](https://cli.github.com)

## License

MIT — see [LICENSE](LICENSE).

Editroom includes [FFmpeg](https://ffmpeg.org) 9.1, licensed under the GNU LGPL 2.1 or later, which it runs as a separate program to open formats macOS can't. See [Vendor/ffmpeg](Vendor/ffmpeg/README.md) for its source and build options. Updates are handled by [Sparkle](https://sparkle-project.org) (MIT).
