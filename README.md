# Topic to Whiteboard Video

一个可独立运行的 Codex Skill：把中文选题、文章或口播稿制作成 16:9 手绘白板视频，覆盖文案、分镜、逐对象绘制、配音对齐、封面、字幕与成片检查。

## 演示视频

下面这条视频由本 Skill 根据“介绍这个工具”的中文选题完成，包含终稿确认、四段语义画面、本地 Voicebox 中文声线、逐笔手势动画、双尺寸封面和烧录字幕。

[![不会剪辑，也能做白板视频](demo/cover-16x9.png)](demo/topic-to-whiteboard-video-demo.mp4)

[点击播放完整 MP4](demo/topic-to-whiteboard-video-demo.mp4) · [查看 4:3 发布封面](demo/cover-4x3.png) · [查看成片预览](demo/preview.png)

演示画面由 AI 生成；旁白由获得授权的本地克隆声线生成。使用者仍需按发布平台要求标识 AI 生成内容，并自行确认声音和素材授权。

## 能做什么

- 将一个核心观点拆成 3–4 个语义场景
- 使用内置白板渲染器逐对象绘制，并显示跟随笔迹的手势
- 使用已有录音，或在本地 Voicebox 可用时合成中文旁白
- 生成 16:9 视频封面和配套 4:3 发布封面
- 合成旁白、封面及中文字幕，输出完整 MP4
- 提供 12 秒、无旁白的快速预览模式

## 安装

将仓库克隆到 Codex Skills 目录：

```bash
git clone https://github.com/jacky0371-byte/topic-to-whiteboard-video.git \
  ~/.codex/skills/topic-to-whiteboard-video
```

重新启动 Codex，或开始一个新任务，使 Skill 被重新发现。

## 环境要求

必需：

- Python 3
- FFmpeg 与 FFprobe
- Pillow
- NumPy

可选：

- Voicebox 本地服务和中文声音配置，用于旁白合成
- `mlx_whisper`，用于从实际音频生成时间轴

运行环境检查：

```bash
python3 ~/.codex/skills/topic-to-whiteboard-video/scripts/doctor.py
```

## 使用

在 Codex 中直接描述任务，例如：

```text
使用 topic-to-whiteboard-video，把“你用 AI 做得越快，截止时间为什么越短”制作成完整白板视频。
```

完整模式会先确认口播终稿，再进入画面、旁白和视频生产。详细工作流与边界见 [SKILL.md](SKILL.md)。

## 输出约定

- 始终以 16:9 制作视频
- 完整模式输出最终 MP4、16:9 封面和 4:3 发布封面
- 临时布局、字幕和诊断帧写入 `work/`
- 最终图片和视频写入 `outputs/`
- `work/` 与 `outputs/` 默认不会提交到 Git

发布 AI 生成的画面、声音或视频时，请遵守所在平台的标识规则，并确保声音、肖像和素材已获得必要授权。

## 许可与来源

项目代码以 [MIT License](LICENSE) 发布。内置白板渲染器包含基于其他 MIT 项目的本地改造，具体来源和改动说明见 [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES)。
