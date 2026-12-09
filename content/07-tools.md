---
title: 工具
icon: build
description: 只推荐四个：Fushi、Hoshi Reader、Anki、物书堂辞书，够用了。
---

## 推荐工具

工具不在多，**查词 + 制卡 + 复习**这条流水线顺手就够了。本指南只推荐下面四个，其中 **Fushi 一个就能包办全部**，其余按需选用：

| 工具 | 平台 | 用来做什么 |
| --- | --- | --- |
| [Fushi](https://fushi.moe/zh-cn/) | Windows / macOS / Linux / Android / iOS | **一站式**：找资源、下载、看视频 / 读书 / 漫画 / 听歌 / 玩游戏、点词查词、一键制卡、背卡复习（RWKV） |
| [Hoshi Reader](https://github.com/HuangAntimony/Hoshi-Reader-Android) | Android（iOS / 桌面另有版本） | 专注读 EPUB 小说，查词制卡、有声书同步、墨水屏模式 |
| [Anki](https://apps.ankiweb.net) | 全平台 | 经典间隔重复软件；已经在用的可以继续用 |
| [物书堂 辞書](https://www.monokakido.jp/ja/dictionaries/app/) | iOS / macOS | 正版辞典，排版和查词体验最好 |

### Fushi

[Fushi](https://fushi.moe/zh-cn/) 是一款免费开源（GPLv3）的**一站式（All in One）**沉浸学习应用，支持 Windows、macOS、Linux、Android、iOS，所有功能免费、没有内购。从**找资源**到**背卡复习**，整条流水线都在一个 App 里，不用另装播放器、阅读器或 Anki：

- **找资源、下载**：应用内搜索，添加自己的 BT 站 / Torznab 索引器后可以整季下载、订阅自动追更、自动入库；也能连 Jellyfin / Emby / Plex，或装 Mihon / Aniyomi 扩展在线看视频和漫画（iOS 版按 App Store 规定不含在线源和下载）
- **视频**：点字幕里的单词就能查词，外挂和内封字幕都支持，可以逐句跳转、重复本句、开副字幕做双语过渡
- **阅读**：导入 EPUB / PDF / TXT，点正文查词；配上有声书音频，朗读逐句高亮跟随
- **漫画**：内置 OCR，点对话框里的字就能查词
- **音乐**：本地音乐、MV 或 Jellyfin / Subsonic 上的歌都能放进音乐库，歌词里的词点一下就查、一键制卡，句子音频直接截自歌曲
- **游戏**：Windows 上用文本 Hook 或 OCR 把台词接进来查词
- **辞典**：直接导入 Yomitan 和 MDX / MDD 格式，同时显示多本辞典的释义
- **一键制卡**：点加号生成带原句、截图 / 动图和原声的卡片
- **背卡复习**：内置 Fushi 复习，五个平台都有，默认用最新的 **RWKV** 神经网络排程（比 FSRS 更准，见[复习算法](#复习算法推荐-rwkv)），也可以改用 FSRS-7；能导入 Anki 卡组（`.apkg` / `.colpkg`）和 CSV，复习库可以多设备同步。习惯 Anki 的也能把卡发到 Anki
- **多设备互联**：手机、平板、电脑之间同步阅读和观看进度

**学英语要注意**：Fushi 的新手引导和推荐辞典包是按日语准备的，漫画 / 游戏 OCR 等功能官网也是以日语为例，英文效果以实际体验为准。能查哪种语言取决于你导入的辞典，学英语需要自己导入英语辞典：

- Yomitan 格式的英语辞典见本站的 [Yomitan 词典指南](yomitan/#英语)，也可以在 [Yomitan 辞典列表](https://yomitan.wiki/dictionaries/)里找（英英、英汉都有）
- 手上有 MDX 格式的英语辞典，也可以直接导入，见[辞典与语料库](#盗版辞典)一章

相关链接：[下载](https://fushi.moe/zh-cn/download) · [常见问题](https://fushi.moe/faq) · [导入辞典](https://fushi.moe/faq/dictionaries) · [GitHub](https://github.com/hajisensai/Fushi)

### Hoshi Reader

如果你只读小说、想要一个更轻量的阅读器，可以用 Hoshi Reader。

[Hoshi Reader Android](https://github.com/HuangAntimony/Hoshi-Reader-Android) 是一款 EPUB 阅读器，**明确支持英语**（同时支持日语、中文、韩语）：

- 导入 Yomitan 辞典点词查词，一键做成 Anki 卡片
- 有声书逐句同步，支持 TTS 朗读
- 可以按语言自动切换辞典、阅读和制卡配置
- 墨水屏模式、音量键翻页

下载：[GitHub Releases](https://github.com/HuangAntimony/Hoshi-Reader-Android/releases/latest)

另外还有 [iOS 版](https://apps.apple.com/app/hoshi-reader/id6758244332)和[桌面版](https://github.com/Manhhao/Hoshi-Reader-Desktop)（Windows / macOS），它们目前主要面向日语，读英文书是否顺手请以实际体验为准。

### Anki

[Anki](https://apps.ankiweb.net)，取名自日语「暗記（あんき）」，是世界上使用最广泛的间隔重复记忆系统（SRS）。你可以把想记住的任何东西交给它，用最少的时间达到最好的记忆效果。

- 官网：<https://apps.ankiweb.net>
- 官方手册：<https://docs.ankiweb.net>

**现在更推荐用 Fushi 复习**：Fushi 复习能直接导入 Anki 的 `.apkg` 卡组，并用更准的 RWKV 排程（见下文[复习算法](#复习算法推荐-rwkv)）。官方 Anki 只内置了 FSRS，而且 **默认算法仍是 SM-2**（三十多年前的固定公式），如果继续用 Anki，请务必在卡组设置里**手动开启 FSRS**。

想在 Anki 里用 RWKV，可以试非官方分支 [JSchoreels/anki](https://github.com/JSchoreels/anki)：它在 Anki 桌面版里加入了 RWKV 排程（RWKV-Instant / RWKV-Curve 两种模式）和 FSRS-7，详见它的 [RWKV FAQ](https://github.com/JSchoreels/anki/blob/main/RWKV_FAQ.md)。注意它**不是官方版本、仍属实验性**，而且只有桌面端：同步到手机后，AnkiDroid / AnkiMobile 仍按 FSRS-6 排程。

Fushi 和 Anki 也可以一起用：在 Fushi 里查词制卡，把卡片发到 Anki 复习（电脑经 AnkiConnect，安卓用 AnkiDroid，iPhone 用 AnkiMobile，内置 Lapis 模板一键建牌组）。

### 复习算法：推荐 RWKV

排程算法只做一件事：猜准你此刻还记不记得这张卡。[Fushi 的说明](https://fushi.moe/faq/rwkv)引用了公开基准 [srs-benchmark](https://github.com/open-spaced-repetition/srs-benchmark)（约一万名 Anki 用户、5 亿多条复习记录）：

| 算法 | AUC（越高越准） |
| --- | --- |
| **RWKV**（Fushi 复习默认；Anki 需用非官方分支） | 0.845 |
| FSRS-7（按本人数据优化） | 0.748 |
| FSRS-6（Anki 内置，需手动开启） | 0.683 |
| SM-2（Anki 默认） | 0.561 |

RWKV 是预训练好的神经网络，读你全部的复习记录（包括同牌组其他卡、当天状态和作答耗时）来估计回忆率，不用先攒数据。和 FSRS 不同，**它没有固定的到期日**，卡片何时出现随整体状态实时变化。

Fushi 复习用 RWKV 时的推荐设置：

- **目标记忆率设在 60%–80%**，不要照搬 Anki 的 90%，否则同一批卡会反复出现
- **学习步长 / 重学步长留空**，答错的卡什么时候再出交给 RWKV
- **保留每日复习上限**（默认 200 次作答），做到上限就停，不需要一天清空
- 刚从 FSRS 切过来，到期数一下冒出几百上千张是正常的（RWKV 不看原到期日），先降目标记忆率，积压几天就会消化完
- 只按“重来”和“良好”完全没问题，但要**如实按**：想不起来就按“重来”，不要用“困难”代替

### 推荐卡组

入门可以背 [5mdld](https://github.com/5mdld?tab=repositories) 做的两套英语卡组。**量都非常大，不建议背完，入个门就够了**：

- [Oxford 5k CEFR + COCA 20k](https://github.com/5mdld/anki-english-oald-decks)（也可以从 [AnkiWeb](https://ankiweb.net/shared/info/1383468581) 下载）：
  - 数据来自牛津高阶（OALD），带英美音和例句，可以打开中文翻译
  - 分成 CEFR A1～C1 核心词（约 1.1 万张卡）和 COCA 词频扩展（约 3.1 万张卡）
  - **建议只背 CEFR 部分里你还不会的等级**（比如从 A2 或 B1 开始），背到 B1～B2 就可以转向沉浸，靠自己制卡
- [Merriam-Webster Learner's 60k](https://github.com/5mdld/anki-english-mwld-decks)：
  - 6 万个高频词，释义、例句和发音来自韦氏学习词典
  - 偏美式英语，同样只背最前面的高频部分就行

每个义项是一张卡，已经认识的直接暂停（Suspend）掉，别浪费时间。

#### Anki 常见问题

**1. 卡组导入时报错**

大概率是从非官方网站下载了旧版 Anki。请从[官网](https://apps.ankiweb.net)下载最新版。

**2. 四个按钮该怎么选？**

在看到卡片正面时，回忆背面的内容，然后翻到背面检验。

| 回忆效果 | 按钮 | 备注 |
| --- | --- | --- |
| 没能回忆起来或记错了 | 重来（Again） | 忘了就点 |
| 费了不少功夫才想起来（且正确） | 困难（Hard） | 没答对就不要点 |
| 比较轻松地想起来（且正确） | 良好（Good） | 最常用 |
| 滚瓜烂熟 | 简单（Easy） | 很少用 |

如果还是不清楚，最简单的方法是**只用“重来”和“良好”两个按钮**。

**3. 下次复习排到 xx 天后了怎么办？**

先确保开启了 FSRS（用 Fushi 复习的话是 RWKV，见[复习算法](#复习算法推荐-rwkv)）。如果你不信任排程算法，就别用 SRS。如果按钮上的时间会干扰你选择，可以在设置中关闭显示。

**4. 卡片正面要放发音吗？**

看你练的是什么：

- 想练**阅读识词**：正面只放单词和例句，不放发音
- 想练**听力辨音**：可以单独做一张“听音卡”（正面只有音频），但不要和阅读卡混在一起

**5. 卡片应该怎么做？**

推荐“**句子卡**”：正面是你在沉浸中遇到的**原句**（生词高亮），背面是释义、音标、发音、截图或音频。比孤立地背单词效果好得多。用 Fushi 或 Hoshi Reader 制卡，默认就是这种卡。

### 物书堂 辞書

[物书堂（物書堂）的「辞書」App](https://www.monokakido.jp/ja/dictionaries/app/) 是最好的正版辞书 App，仅支持 iOS / macOS。排版精良，查词体验极佳；缺点是每本辞典都要单独购买，而且不便宜。

- 推荐在**日区 App Store** 购买，价格最便宜
- **每年四月全场打折**，错过等一年
- 物书堂上架了牛津、柯林斯 COBUILD 等多本英英辞典，具体推荐见[辞典与语料库](#物书堂-辞書ios--macos)一章
