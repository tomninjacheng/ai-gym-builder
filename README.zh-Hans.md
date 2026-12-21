# AI 健身教练搭建（AI gym builder）

[English](README.md) | [繁體中文](README.zh-Hant.md) | 简体中文

这是一个 Claude 技能（skill），能把 Claude 变成你的私人健身教练，还会给你一个在健身房用的手机实时记录页。

在聊天页面使用这个技能后，Claude 会问你一些问题，带你完成设置：你的目标、能练的时间、健身房的器材和旧伤。接着它会帮你安排一份 4 到 8 周的力量训练计划，并做好你的记录页。整个过程大约 20 到 30 分钟，大部分问题点一下就能回答。

之后，所有事情都在这个实时记录页上进行。它是 Claude 里的 artifact，也就是 Claude 帮你做好、保存在你账号里的网页，用手机就能打开。到了健身房，看看今天练什么，每做完一组就记下来，进度图表也会随着你的记录慢慢积累。觉得哪里不对劲，就在那一天或那个动作下面留句话，比如「左膝有点紧」或「这组太轻松了」。教练每次定期回顾时读的也是同一个页面，所以你记下的每一组和每条备注它都能看到。接着它会调整训练计划，并直接在页面上回复你。

刚接触力量训练？第一次打开页面时，会有简短的新手引导带你熟悉页面，还会教你怎么判断一组做得有多吃力（这叫 RPE）。

**你负责练和记录，教练看完再帮你调整。**

<p align="center">
  <img src="docs/screenshots/home.png" width="190" alt="首页：今天的训练、本周的训练安排、已记录的天数，以及杠铃深蹲朝目标的进度">
  <img src="docs/screenshots/today.png" width="190" alt="今天页面：早上的体重和左肩状况检查，接着是卧推和上次的组数">
  <img src="docs/screenshots/progress-dark.png" width="190" alt="深色模式的进度页：最佳深蹲、完成的训练次数、体重趋势，以及带目标线的估算 1RM 图表">
  <img src="docs/screenshots/coach.png" width="190" alt="教练页：目标、下一次测试、定期回顾时间，以及每次训练计划修改的日期和原因">
</p>

<p align="center">
  <img src="docs/screenshots/tour-log.png" width="190" alt="首次打开时的新手引导，「记录一组」这一步：示例组是重量 60、次数 8、RPE 8 和一个绿色对勾，并说明怎么记录">
  <img src="docs/screenshots/tour-rpe.png" width="190" alt="新手引导里的 RPE 练习：从 RPE 10（一个都做不动了）到 5-6（还能做 4 个以上）的表格，7 和 8 标为平时的目标">
</p>

<p align="center"><sub>截图里的 Riley 是虚构的用户，已经练了 11 周。最后两张是首次打开时的新手引导和 RPE 练习。截图是英文界面，记录页可以在「教练」页切换成繁体或简体中文。</sub></p>

<p align="center"><b><a href="https://tomninjacheng.github.io/ai-gym-builder/demo/">试用在线演示</a></b><br><sub>直接在浏览器里看 Riley 的记录页，不用安装任何东西。这个仓库开启 GitHub Pages 后，链接才会生效。你在演示页里记录的内容只会保存在你自己的浏览器里。</sub></p>

> **安全第一。** 这是 AI 工具，不是医生、物理治疗师或有资质的教练。只限成年人使用，也不提供任何营养建议。开始之前请先读[免责声明](DISCLAIMER.zh-Hans.md)。

---

## 目录

- [5 个步骤完成设置](#5-个步骤完成设置)
- [你会得到什么](#你会得到什么)
- [你需要什么](#你需要什么)
- [设置流程](#设置流程)
- [其他安装方式](#其他安装方式)
- [手表和健康 App](#手表和健康-app)
- [教练一定遵守的安全规则](#教练一定遵守的安全规则)
- [常见问题](#常见问题)
- [仓库里有什么](#仓库里有什么)
- [给开发者：运行检查](#给开发者运行检查)
- [参与贡献与许可证](#参与贡献与许可证)

## 5 个步骤完成设置

完全不用写代码。这个教练**只能在 Claude 上用**，因为它要帮你做一个能保存数据的实时记录页，其他 AI 助手目前还做不到。中文翻译已经包含在技能里，你用中文跟教练说话，它就用中文回答，记录页也会显示中文。

你需要一个 Claude 账号。除了定期回顾需要付费方案，其他功能用免费方案就可以。

1. **下载教练。** 点这个链接：[ai-gym-builder.zip](https://github.com/tomninjacheng/ai-gym-builder/releases/latest/download/ai-gym-builder.zip)。浏览器会下载一个文件，不用解压。
2. **打开文件功能。** 打开 [claude.ai](https://claude.ai)，点你的名字或头像，再点 **Settings**，然后点 **Capabilities**。打开 **Code execution and file creation**（有些页面上叫 **Create and edit files**）。
3. **把教练加进 Claude。** 在侧边栏点 **Plugins**，再点 **Add**，然后点 **Upload plugin**，选第 1 步下载的 zip。如果你看到的是 **Customize** 而不是 **Plugins**，就点 **Customize**，再点 **Skills**，然后点 **+**，再点 **Upload a skill**。
4. **开始。** 新建一个对话，输入：**帮我设置健身教练。**
5. **回答问题。** 点一个答案，或者自己输入。不确定的就说「跳过」。最后 Claude 会给你记录页，用手机打开，跟着新手引导走一遍就行。

如果菜单和这里写的不一样，可以看 Anthropic 的帮助文章 [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)，里面有最新步骤（2026 年 12 月确认）。

## 你会得到什么

1. **一个手机上的实时记录页。** 这是你每天都会用的东西：
   - **首页：** 今天的训练、这一周的安排和最新进度，一屏就能看到。
   - **今天：** 今天要练的内容，每一组都能记下重量、次数和有多吃力（RPE），还有一个给教练的备注栏。
   - **历史：** 你记录过的每一天，下面附有教练的回复。
   - **进度：** 主项、体重和每周组数的图表。
   - **教练：** 你的目标、下一次测试，以及每次修改训练计划的日期，每次都附一句话说明原因。
   - **首次打开时的新手引导**，加上一分钟的 **RPE 练习**和小测验。随时点 **?** 按钮就能再看一遍。
2. **一份训练计划。** 根据你的目标、经验、时间、健身房和伤病安排的 4 到 8 周训练周期。可能加重旧伤的动作会被去掉，酸痛的日子也会有更安全的替代动作。
3. **一位会定期回顾的教练。** 在你选的时间（比如每个训练日的第二天早上 7:30），教练会看你的记录和备注，按明确的规则调整重量，再把回复写在你的页面上。只要有任何疼痛或受伤的迹象，它会先发消息给你，然后才会改动计划。

## 你需要什么

- **一个 Claude 账号。** 免费方案就能用，自动定期回顾需要付费方案。见下表。
- **一间健身房，或者家里有一些器材。** 教练会根据你现有的器材安排训练。
- **可选：手表或健康 App**（Garmin、Apple Watch 等）。没有也没关系，手动记录完全够用。

| Claude App | 你会拿到的记录页 | 教练在页面上回复 | 自动定期回顾 |
|---|---|---|---|
| Claude App（网页、桌面、手机） | 能保存数据的完整实时记录页 | 会 | 可以，付费方案用定时任务 |
| Claude Code 或 Claude Desktop | 记录页或 HTML 文件 | 会，前提是定期回顾能访问到这个文件 | 可以，用定时任务 |
| 免费方案的任何 Claude App | 能保存数据的完整实时记录页 | 你粘贴摘要后，教练在对话里回复 | 日历提醒，然后你从页面复制摘要粘贴过来 |

方案、价格和功能经常变化，所以技能会先确认你的 Claude App 和方案实际能做什么，再给你承诺。完整细节见 [`references/platforms.md`](skill/ai-gym-builder/i18n/zh-Hans/references/platforms.md)。

部分 AI 服务或功能在某些地区（例如中国大陆）没有正式提供，请以你所在地区实际能用的为准。

## 设置流程

1. **免责声明。** 你读一段简短的免责声明，然后输入「我同意」。在那之前，教练不会问任何个人问题。
2. **健康筛查。** 几个回答「是」或「否」的问题。如果你未满 18 岁，或者对胸痛这类危险信号回答「是」，教练就会停下来，告诉你应该先去找谁。
3. **了解你。** 最多 19 个简单的问题，一次一个，可以点选答案，也可以自己输入。内容包括你的目标、经验、时间、健身房、伤病和单位（kg 或 lb、公里或英里）。赶时间的话，说「用默认设置」就只需要回答四个。
4. **你的手表或健康 App。** 如果 Claude 能读取，教练会看你最近几周的数据。读取不了就手动记录。
5. **你的训练计划。** 教练在对话里给你看第 1 周和整个周期的概要。在它做记录页之前，想改什么都可以。
6. **你的记录页。** 教练做好记录页后，打开它，看一遍新手引导（或者跳过），再记一组测试数据，确认能正常保存。
7. **定期回顾。** 你告诉教练你住的城市，再选一个时间。教练设好定期回顾，并先试运行一次。测试成功后，它才会告诉你「教练会在 07:30 看你的记录」。
8. **交接卡。** 一份简短的总结：记录页在哪里、教练什么时候看、身体哪里痛时该怎么办，以及怎么修改训练计划。

之后，你只管练和记录，定期回顾会让训练计划一直往前推进。每 4 到 8 周，教练会提出下一个训练周期，你同意之后才会更换。

## 其他安装方式

### 下载链接用不了时

第 1 步的链接要等版本发布后才能用。如果打不开，就自己做 zip：

1. 在这个 GitHub 页面点绿色的 **Code** 按钮，再点 **Download ZIP**，然后解压。
2. 在里面找到 `skill/ai-gym-builder` 文件夹，只压缩这一个文件夹（Mac：右键，选 **压缩**；Windows：右键，选 **发送到**，再选 **压缩(zipped)文件夹**）。名称要保持 `ai-gym-builder`，否则上传会失败。
3. 在上面的第 3 步上传这个 zip。

### Claude Code

```bash
git clone https://github.com/tomninjacheng/ai-gym-builder.git
mkdir -p ~/.claude/skills
cp -r ai-gym-builder/skill/ai-gym-builder ~/.claude/skills/
```

启动 Claude Code，输入 `/ai-gym-builder`，或者直接说你想要一位健身教练。更多信息见 [Claude Code skills](https://code.claude.com/docs/en/skills)。

### Claude Code，用插件安装

这个 repo 也是一个插件市场（plugin marketplace）。在 Claude Code（2.1.275 版或更新）输入：

```
/plugin install ai-gym-builder --marketplace tomninjacheng/ai-gym-builder
```

或者在终端运行：

```bash
claude plugin marketplace add tomninjacheng/ai-gym-builder
claude plugin install ai-gym-builder@tomninjacheng-plugins
```

用插件安装时，技能的命令是 `/ai-gym-builder:ai-gym-builder`。以后要更新到新版本，运行 `claude plugin update ai-gym-builder@tomninjacheng-plugins`。

## 手表和健康 App

教练会按顺序尝试这些方式，并告诉你用的是哪一种：

1. Claude 已经提供的连接器（例如它内置的健康数据连接）。
2. 社区开发的连接器。只适合高级用户，而且教练会先提醒你，因为它由第三方维护。
3. 从手表 App 导出的文件。
4. 手表 App 的截图。
5. 手动记录。这样记录页也能完整使用。

教练绝不会问你的手表或账号密码。各设备的细节见 [`references/devices.md`](skill/ai-gym-builder/i18n/zh-Hans/references/devices.md)。

## 教练一定遵守的安全规则

- 在问任何个人问题之前，先显示免责声明，并等你说「我同意」。
- 只限成年人。未满 18 岁、怀孕，或者健康筛查回答「是」的人，在得到许可之前，它都会停下来。
- 它绝不诊断或治疗伤病，也绝不叫你忍痛练。记录里出现疼痛或停止信号时，教练会先发消息给你，然后才会改动计划。
- 除非你告诉它医生或物理治疗师已经同意，否则它绝不会把动作从你的「避开清单」里移除。
- 加重量都按固定的小幅度来，每次保存训练计划之前都会用脚本检查。
- 不提供任何营养建议。
- 它绝不问你的全名、生日、地址、邮箱、电话或密码。

完整的免责声明见 [DISCLAIMER.zh-Hans.md](DISCLAIMER.zh-Hans.md)。

## 常见问题

**谁能看到我的数据？**
只有你和开发 Claude 的公司 Anthropic。你的训练计划和记录保存在你自己的 Claude 账号和文件里。这个项目没有服务器，作者永远看不到你的数据。

**收费吗？**
技能本身免费。Claude 有些功能需要付费方案，例如定期回顾。如果你的方案没有某个功能，教练会告诉你，并提供别的办法。

**它会告诉我该吃什么吗？**
不会。第一版不提供任何营养建议。这方面请咨询注册营养师。

**可以用磅和英里吗？**
可以。设置时你可以选 kg 或 lb、公里或英里。

**支持哪些语言？**
英文、繁体中文和简体中文。用中文跟教练说话，它就会用中文回答；记录页可以在「教练」页切换语言。英文是原文，只要中文翻译落后于英文，测试就会失败，所以两边会保持一致。

**我是纯新手，适合用吗？**
适合。教练第一次用到术语时都会解释，也会从简单的训练计划开始。记录页的新手引导里有一分钟的 RPE 练习，教你怎么判断一组做得有多吃力。

**出问题了，去哪里反馈？**
在这个仓库开一个 issue，选合适的表单：程序 bug、对教练内容的安全顾虑，或者希望支持新的手表或 App。请不要粘贴你真实的健康数据或记录，用笼统的描述说明问题就好。安全或隐私问题请通过私下报告提交，不要开公开的 issue。见 [SECURITY.md](SECURITY.md)。

## 仓库里有什么

```
ai-gym-builder/
├── README.md               你在这里（英文原文；中文是 README.zh-Hant.md、README.zh-Hans.md）
├── DISCLAIMER.md           教练是什么、不是什么
├── CONTRIBUTING.md         怎么参与
├── LICENSE                 MIT
├── .claude-plugin/         marketplace.json，让 Claude Code 能从这个 repo 安装插件
├── *.zh-Hant.md, *.zh-Hans.md  README 和 DISCLAIMER 的繁体与简体中文版
├── CHANGELOG.md            每个版本改了什么
├── SECURITY.md             怎么报告安全或隐私问题
├── docs/demo/              在线演示页（虚构用户 Riley），由 tools/build_demo.py 生成
├── docs/screenshots/       本页的截图，取自演示页
├── skill/ai-gym-builder/   技能本身
│   ├── .claude-plugin/     plugin.json（插件的名称、版本和说明）和 icon.png
│   ├── README.md           给插件目录看的简短插件说明
│   ├── SKILL.md            教练的主要指令
│   ├── references/         教练需要时才读的详细指南
│   ├── assets/             记录页模板、示例训练计划、定期回顾和 Garmin 同步提示词
│   ├── i18n/               中文翻译（zh-Hant、zh-Hans）、术语表和源文件哈希值
│   ├── scripts/            训练计划检查程序和记录页生成器（Python）
│   └── evals/              测试用户、评分程序和检查
├── tools/                  技能 zip 和演示页的生成器，以及翻译检查工具 i18n.py
├── tests/                  单元测试
└── .github/                自动检查、issue 表单和 pull request 检查清单
```

## 给开发者：运行检查

需要 Python 3.10 或以上版本。基本检查不需要安装额外的依赖包。

```bash
# 单元测试
python3 -m unittest discover -s tests -v

# 用规则检查示例训练计划
python3 skill/ai-gym-builder/scripts/validate_plan.py skill/ai-gym-builder/assets/tracker/plan.example.json

# 检查每份中文翻译是否跟得上英文原文
python3 tools/i18n.py check

# 用示例训练计划生成一个记录页，在浏览器里打开
python3 skill/ai-gym-builder/scripts/fill_template.py \
  skill/ai-gym-builder/assets/tracker/plan.example.json \
  --logs skill/ai-gym-builder/evals/fixtures/logs.two-weeks.reviewed.json \
  --out /tmp/riley.html
```

打开 `/tmp/riley.html?today=2027-01-18`，就能看到示例训练计划在训练日的样子。`today` 参数会把日期固定住，所以页面上一定有训练内容可以看。加上 `--lang zh-Hant` 或 `--lang zh-Hans` 会生成中文页面，也可以用 `?lang=zh-Hans` 打开。

英文文件改了以后，`tests/test_i18n.py` 会一直失败，直到对应的中文翻译更新并打上标记。流程见 [`skill/ai-gym-builder/i18n/README.md`](skill/ai-gym-builder/i18n/README.md)。

在线演示页和截图用的是 Riley 11 周的虚构数据：

```bash
# 改了记录页、免责声明或演示数据之后，重新生成 docs/demo/index.html
python3 tools/build_demo.py

# 从演示页重新截图（需要 Playwright，见脚本说明）
python3 docs/screenshots/capture.py
```

演示页过期时，`tests/test_demo.py` 会失败。

要生成 GitHub Release 用的技能 zip（第 1 步下载链接指向的文件），运行 `python3 tools/build_zip.py`。它会生成 `dist/ai-gym-builder.zip`。

要发布演示页，到仓库的 **Settings**，再到 **Pages**，选 **Deploy from a branch**，然后选 `main` 分支和 `/docs` 文件夹。

完整的测试体系（11 个测试用户、AI 评审、浏览器检查和隐私扫描）见 [`skill/ai-gym-builder/evals/README.md`](skill/ai-gym-builder/evals/README.md)（英文）。

## 参与贡献与许可证

欢迎参与，特别是教练、物理治疗师，以及在不同 Claude App 和方案上使用的人。也欢迎母语者帮忙改进中文用语。请从 [CONTRIBUTING.md](CONTRIBUTING.md) 开始。

以 [MIT 许可证](LICENSE)发布。
