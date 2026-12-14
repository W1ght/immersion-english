---
title: 工具
icon: build
description: 只推荐四个：Fushi、Hoshi Reader、Anki 和物书堂辞書，足够覆盖整条学习流水线。
---

## 推荐工具

工具贵精不贵多，只要“**查词 → 制卡 → 复习**”这条流水线跑得顺手，就已经足够。本指南只推荐下面四个工具——其中 **Fushi 一个就能包办几乎所有环节**，其余三个按个人习惯选用：

| 工具 | 平台 | 定位与用途 |
| --- | --- | --- |
| [Fushi](https://fushi.moe/zh-cn/) | Windows / macOS / Linux / Android / iOS | **一站式主力**：找资源、下载、看视频 / 读书 / 看漫画 / 听歌 / 玩游戏、点词查义、一键制卡、内置背卡复习（RWKV） |
| [Hoshi Reader](https://github.com/HuangAntimony/Hoshi-Reader-Android) | Android（iOS / 桌面另有版本） | 专注 EPUB 小说阅读，支持查词制卡、有声书同步与墨水屏模式 |
| [Anki](https://apps.ankiweb.net) | 全平台 | 老牌间隔重复软件；已在深度使用的老用户可以继续留用 |
| [物书堂 辞書](https://www.monokakido.jp/ja/dictionaries/app/) | iOS / macOS | 体验最出色的正版辞书 App，适合精查细读 |

### Fushi

[Fushi](https://fushi.moe/zh-cn/) 是一款免费开源（GPLv3）的**一站式**（All in One）沉浸学习应用，覆盖 Windows、macOS、Linux、Android 和 iOS 五大平台，全部功能免费、无任何内购。从**获取语料**到**背卡复习**，整套流程都收拢在同一个应用里，无需再东拼西凑播放器、阅读器和背词软件：

- **找资源与下载**：内置搜索，接入 BT 站或 Torznab 索引器后可整季下载、订阅追更并自动入库；也支持直连 Jellyfin / Emby / Plex，或通过 Mihon / Aniyomi 扩展在线看视频与漫画（iOS 版受 App Store 政策限制，不含在线源与下载功能）
- **视频**：内外挂字幕均支持，点字幕中的单词即可查义，支持逐句跳转、单句复读，以及开启副字幕作双语过渡
- **阅读**：支持导入 EPUB / PDF / TXT，点选正文查词；导入配套有声书后，支持朗读逐句高亮同步
- **漫画**：内置 OCR，点选对话框文字即可查词
- **音乐**：支持导入本地曲库、MV 或连接 Jellyfin / Subsonic，点击歌词即可查词制卡，卡片音频直接截取自原曲片段
- **游戏**：Windows 端支持文本 Hook 或画面 OCR 抓取对话台词，边玩边查
- **词典**：原生支持 Yomitan 与 MDX / MDD 格式，可同时展示多本词典释义
- **一键制卡**：点击加号即可打包原句、画面截图 / 动图与原声片段生成复习卡
- **内置复习**：全平台内置“Fushi 复习”，默认采用更新的 **RWKV** 神经网络排程（精准度高于 FSRS，详见[复习算法](#复习算法推荐-rwkv)），也可切换为 FSRS-7；支持导入 Anki 卡组（`.apkg` / `.colpkg`）与 CSV，并支持多设备同步。习惯 Anki 的用户也可以继续把卡片发往 Anki
- **多端同步**：手机、平板与电脑之间自动同步阅读和观影进度

**学英语需注意**：Fushi 的新手引导、推荐词典包以及官网的漫画 / 游戏 OCR 演示均以日语为主，英文场景下的 OCR 表现以实际体验为准。软件能查哪种语言取决于你导入的词典，学英语只需自行补齐英语词典：

- **Yomitan 格式**：详见 [Yomitan 词典指南 · 英语](https://w1ght.github.io/yomitan-guide/#英语)，也可到 [Yomitan 辞典列表](https://yomitan.wiki/dictionaries/)挑选（英英、英汉均有）
- **MDX 格式**：手头已有的 MDX 英语词典可直接导入，获取途径见[辞典与语料库](#盗版辞典)一章

常用入口：[下载](https://fushi.moe/zh-cn/download) · [常见问题](https://fushi.moe/faq) · [导入辞典说明](https://fushi.moe/faq/dictionaries) · [GitHub](https://github.com/hajisensai/Fushi)

### Hoshi Reader

如果你平时主要在手机或墨水屏设备上读英文小说，更偏爱轻量专注的阅读器，可以试试 Hoshi Reader。

[Hoshi Reader Android](https://github.com/HuangAntimony/Hoshi-Reader-Android) 是一款纯粹的 EPUB 阅读器，**原生明确支持英语**（同时支持日语、中文与韩语）：

- 导入 Yomitan 词典实现点词查义，一键生成 Anki 卡片
- 支持有声书逐句高亮同步与 TTS 朗读
- 支持按书籍语言自动切换对应的词典、排版与制卡配置
- 针对墨水屏优化显示，并支持音量键翻页

下载地址：[GitHub Releases](https://github.com/HuangAntimony/Hoshi-Reader-Android/releases/latest)

此外还有 [iOS 版](https://apps.apple.com/app/hoshi-reader/id6758244332)与[桌面版](https://github.com/Manhhao/Hoshi-Reader-Desktop)（Windows / macOS），不过这两个版本目前仍主要围绕日语设计，读英文书是否趁手建议亲自试用。

### Anki

[Anki](https://apps.ankiweb.net) 取名自日语「暗記（あんき）」，是目前用户基数最大的间隔重复记忆系统（SRS）。只要合理制卡，你可以把任何需要长期记住的知识交给它，用尽量少的时间换取尽量高的留存率。

- 官网：<https://apps.ankiweb.net>
- 官方手册：<https://docs.ankiweb.net>

**现在的首选是直接用 Fushi 复习**：它能无痛导入现成的 `.apkg` 卡组，且默认自带精度更高的 RWKV 算法（见下文[复习算法](#复习算法推荐-rwkv)）。相比之下，官方 Anki 虽然已内置 FSRS，但**默认启用的仍是三十多年前的固定公式 SM-2**——如果你打算继续留在 Anki，请务必第一时间在卡组设置中**手动打开 FSRS**。

想在 Anki 桌面端体验 RWKV 的用户，可以试试非官方分支 [JSchoreels/anki](https://github.com/JSchoreels/anki)，它内置了 RWKV 排程（含 RWKV-Instant / RWKV-Curve 两种模式）和 FSRS-7，详见其 [RWKV FAQ](https://github.com/JSchoreels/anki/blob/main/RWKV_FAQ.md)。不过它**并非官方版本，仍处于实验阶段**，且仅限桌面端——同步到手机后，AnkiDroid 与 AnkiMobile 依然会回退到 FSRS-6 排程。

当然，Fushi 和 Anki 也完全可以搭档使用：在 Fushi 里完成查词与一键制卡，再把卡片同步到 Anki 复习（电脑端经 AnkiConnect，安卓端对接 AnkiDroid，iPhone 对接 AnkiMobile，内置 Lapis 模板可一键建好牌组）。

### 复习算法：推荐 RWKV

排程算法的核心任务只有一个：**尽可能准确地预测你此刻还记不记得这张卡。**[Fushi 的技术说明](https://fushi.moe/faq/rwkv)引用了公开评测基准 [srs-benchmark](https://github.com/open-spaced-repetition/srs-benchmark)（基于约一万名 Anki 用户、超过 5 亿条真实复习记录）的对比数据：

| 算法 | AUC（越高越准） |
| --- | --- |
| **RWKV**（Fushi 复习默认；Anki 需使用非官方分支） | 0.845 |
| FSRS-7（按个人复习数据优化） | 0.748 |
| FSRS-6（Anki 官方内置，需手动开启） | 0.683 |
| SM-2（Anki 默认） | 0.561 |

RWKV 是一个预训练好的神经网络模型：它不需要你先攒几个月的个人历史数据，而是直接结合你的全局复习轨迹（包括同牌组其他卡片的表现、当天作答状态以及思考耗时）来动态推算回忆概率。与 FSRS 不同，**RWKV 不再给卡片绑死固定的“到期日”**，每张卡何时再次露面会随着整体记忆状态实时调整。

在 Fushi 复习中使用 RWKV 时，建议按以下方式配置：

- **目标记忆率设在 60%～80%**：切忌照搬 Anki 里常用的 90%，否则系统会为了死守高留存率而把同一批卡反复推给你
- **学习步长 / 重学步长直接留空**：答错的卡片隔多久再出现，全权交给 RWKV 动态判断
- **保留每日复习上限**（默认每天 200 次作答）：刷到上限就收工，不必强求每天把队列清空
- **迁移初期的“爆卡”不必慌张**：刚从 FSRS 切换过来时，由于 RWKV 不沿用原有的到期日，待复习数可能一下子跳出几百上千张；先把目标记忆率调低一些，正常刷几天积压就会自然消化
- **如实打分**：全程只按“重来”和“良好”完全没问题，关键在于**诚实**——没想起来就老实点“重来”，不要心软拿“困难”凑合

### 推荐卡组

入门过渡阶段，推荐 [5mdld](https://github.com/5mdld?tab=repositories) 制作的两套高质量英语卡组。需要反复提醒的是，**两套卡组体量都非常庞大，千万不要妄想全部背完，用它们跨过入门门槛就够了**：

- **[Oxford 5k CEFR + COCA 20k](https://github.com/5mdld/anki-english-oald-decks)**（也可在 [AnkiWeb](https://ankiweb.net/shared/info/1383468581) 获取）：
  - 词条取自牛津高阶（OALD），配备英美双音和地道例句，并支持按需显示中文翻译
  - 分为 CEFR A1～C1 核心词（约 1.1 万张卡）与 COCA 词频扩展（约 3.1 万张卡）两部分
  - **建议只挑 CEFR 部分里你还不会的等级来背**（比如从 A2 或 B1 起步），刷到 B1～B2 水平就可以全面转向沉浸，改由自己挖词制卡
- **[Merriam-Webster Learner's 60k](https://github.com/5mdld/anki-english-mwld-decks)**：
  - 收录 6 万高频词条，释义、例句与发音均源自韦氏学习词典
  - 偏重美式英语，同样只需背最前面那一批高频词即可

这两套卡组均按义项拆卡，遇到早已烂熟于心的词义，直接暂停（Suspend）跳过，把时间省给真正陌生的词。

#### Anki 常见问题

**1. 导入卡组时报错怎么办？**

绝大多数情况是从第三方网站下到了过旧的 Anki 版本。请卸载后前往[官网](https://apps.ankiweb.net)下载最新版。

**2. 四个评分按钮该怎么按？**

看到卡片正面时，先在脑中努力回忆背面内容，再翻面核对：

| 回忆情况 | 对应按钮 | 说明 |
| --- | --- | --- |
| 没想起来，或记错了 | 重来（Again） | 只要没答对就点这个 |
| 费了很大劲才勉强想起来（且正确） | 困难（Hard） | 必须是答对的前提下才能点 |
| 比较顺畅地想起来（且正确） | 良好（Good） | 日常最常用的默认选项 |
| 一眼秒答、滚瓜烂熟 | 简单（Easy） | 很少需要用到 |

如果觉得四个选项让人纠结，最省心的做法是**全程只用“重来”和“良好”**。

**3. 下次复习一下子排到几十天后，靠谱吗？**

先确认自己已经开启了 FSRS（使用 Fushi 复习则默认由 RWKV 排程，见[复习算法](#复习算法推荐-rwkv)）。只要算法无误，请放手信任它的间隔计算——人为干预或出于焦虑强行提前复习，反而会打乱预测模型。如果按钮上显示的间隔天数容易分散注意力，可以直接在设置里将其隐藏。

**4. 卡片正面要不要放发音？**

取决于这张卡想练什么能力：

- 练**阅读识词**：正面只放单词或例句，不放音频，避免靠声音提示“作弊”
- 练**听力辨音**：可以单独制作“听音卡”（正面只放音频），但别把两种训练混在同一张卡里

**5. 卡片做成什么形式效果最好？**

强烈推荐“**句子卡**”：正面放你在沉浸中实际遇到的**原句**（高亮目标生词），背面放释义、音标、原声与画面截图。带着语境背词，无论是记忆牢固度还是实战迁移能力，都远胜于干巴巴的单词卡。使用 Fushi 或 Hoshi Reader 一键制卡，默认生成的就是这种形式。

### 物书堂 辞書

[物书堂（物書堂）的「辞書」App](https://www.monokakido.jp/ja/dictionaries/app/) 仅支持 iOS / macOS，是目前苹果生态里排版最考究、查词体验最顶级的正版辞书软件。

它的特点是软件本身免费、每本辞典按需单买（价格不低，但品质物有所值），平台上架了牛津高阶、柯林斯 COBUILD、牛津搭配等一系列权威英英辞典。具体怎么买最划算以及推荐书单，详见[辞典与语料库](#物书堂-辞書ios--macos)一章。
