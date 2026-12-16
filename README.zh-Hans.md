# AI 健身教练搭建（AI gym builder）

[English](README.md) | [繁體中文](README.zh-Hant.md) | 简体中文

把 Claude 变成私人健身教练，再加上**一个手机上的实时记录页**。

所有事情都在这个页面上发生。你在上面记录每一组，看进步图表慢慢长高，也通过它和教练沟通：在任何一天或任何动作留一句备注（「左膝有点紧」「这组很轻松」），教练会在下一次定期回顾时读到、调整你的训练计划，并直接在页面上回复你。

设置只需要一次对话，大约 20 到 30 分钟。教练问一些快问题，大部分点一下就能回答，接着帮你排训练计划，再做好你的记录页。第一次打开记录页时，会有简短导览教你怎么用，也教你怎么评估自己的强度（RPE）。

**你在页面上练和记录，教练看了再调整。**

<p align="center">
  <img src="docs/screenshots/home.png" width="190" alt="首页：今天的课、本周的课程列、已记录的天数，以及杠铃深蹲朝目标的进度">
  <img src="docs/screenshots/today.png" width="190" alt="今天页面：早上的体重和左肩状况检查，接着是卧推和上次的组数">
  <img src="docs/screenshots/progress-dark.png" width="190" alt="深色模式的进度页：最佳深蹲、完成的训练次数、体重趋势，以及附目标线的估算 1RM 图表">
  <img src="docs/screenshots/coach.png" width="190" alt="教练页：目标、下一次测试、定期回顾时间，以及每次训练计划修改的日期和原因">
</p>

<p align="center">
  <img src="docs/screenshots/tour-log.png" width="190" alt="第一次打开的导览，「记录一组」这一步：示例组数是重量 60、次数 8、RPE 8 和绿色勾勾，并说明怎么记录">
  <img src="docs/screenshots/tour-rpe.png" width="190" alt="导览里的 RPE 练习：从 RPE 10（一下都不剩）到 5-6（还能做 4 下以上）的表格，7 和 8 标成平常的目标">
</p>

<p align="center"><sub>截图是虚构用户 Riley 练了 11 周的样子，Riley 不是真人。最后两张是第一次打开的导览和 RPE 练习。截图是英文界面；记录页可以在「教练」页切换成繁体或简体中文。</sub></p>

<p align="center"><b><a href="https://tomninjacheng.github.io/ai-gym-builder/demo/">试用在线示范</a></b><br><sub>在浏览器里看 Riley 的记录页，不用安装任何东西。这个 repo 打开 GitHub Pages 后链接才会生效。你在那里记录的东西只会留在你自己的浏览器里。</sub></p>

> **安全第一。** 这是 AI 工具，不是医生、物理治疗师或有证照的教练。只限成年人使用，也不提供任何营养建议。开始之前请先读[免责声明](DISCLAIMER.zh-Hans.md)。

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
- [repo 里有什么](#repo-里有什么)
- [给开发者：运行检查](#给开发者运行检查)
- [参与贡献与授权](#参与贡献与授权)

## 5 个步骤完成设置

不用写程序。这个教练**只能在 Claude 上用**，因为它会帮你做一个会存数据的实时记录页，其他 AI 助手目前做不出这种页面。中文翻译已经包含在技能里，你用中文跟教练说话，它就用中文回答，记录页也会显示中文。

你需要一个 Claude 账号。定期回顾需要付费方案，其他功能免费方案就能用。

1. **下载教练。** 点这个链接：[ai-gym-builder.zip](https://github.com/tomninjacheng/ai-gym-builder/releases/latest/download/ai-gym-builder.zip)。浏览器会存下一个文件，不要解压缩。
2. **打开文件功能。** 打开 [claude.ai](https://claude.ai)，点你的名字或头像，再点 **Settings**，然后点 **Capabilities**。打开 **Code execution and file creation**（有些页面叫 **Create and edit files**）。
3. **把教练加进 Claude。** 在侧边栏点 **Plugins**，再点 **Add**，然后点 **Upload plugin**，选第 1 步下载的 zip。如果你看到的是 **Customize** 而不是 **Plugins**：点 **Customize**，再点 **Skills**，然后点 **+**，再点 **Upload a skill**。
4. **开始。** 开一个新对话，输入：**帮我设置健身教练。**
5. **回答问题。** 点击答案，或自己打字。不确定的就说「跳过」。最后 Claude 会给你记录页。用手机打开，跟着简短导览走一遍。

如果菜单长得不一样，Anthropic 的说明文章 [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) 有最新步骤（2026 年 12 月确认）。

## 你会得到什么

1. **一个手机上的实时记录页。** 这是你每天主要使用的东西：
   - **首页：** 一眼看到今天的课、这一周和最新进度。
   - **今天：** 你的课，可以记录每一组的重量、次数和有多吃力（RPE），还有一个给教练的备注栏。
   - **历史：** 你记录过的每一天，下面附上教练的回复。
   - **进度：** 主项、体重和每周组数的图表。
   - **教练：** 你的目标、下一次测试，以及每次训练计划修改的日期和一句话原因。
   - **第一次打开的导览**，加上一分钟的 **RPE 练习**和小测验。随时按 **?** 按钮就能再看。
2. **一份训练计划。** 依照你的目标、经验、时间、健身房和伤病排出的 4 到 8 周训练周期。可能会伤到旧伤的动作会拿掉，酸痛的日子也会有比较安全的替代动作。
3. **一位会定期回顾的教练。** 定时的定期回顾（例如每个训练日隔天早上 7:30）会读你的记录和备注，依照清楚的规则调整重量，把回复写在你的页面上；只要有任何像是疼痛或受伤的迹象，会先传消息给你。

## 你需要什么

- **一个 Claude 账号。** 免费方案就能用，自动定期回顾需要付费方案。见下表。
- **一间健身房，或家里有一些器材。** 教练会依你有的器材排课。
- **可选：手表或健康 App**（Garmin、Apple Watch 等）。不是必要的，手动记录就很够用。

| Claude App | 你会拿到的记录页 | 教练在页面上回复 | 自动定期回顾 |
|---|---|---|---|
| Claude App（网页、桌面、手机） | 会存数据的完整实时记录页 | 会 | 可以，付费方案用定时任务 |
| Claude Code 或 Claude Desktop | 记录页或 HTML 文件 | 会，只要定期回顾碰得到那个文件 | 可以，用定时任务 |
| 免费方案的任何 Claude App | 会存数据的完整实时记录页 | 你粘贴摘要后，教练在对话里回复 | 日历提醒，然后你从页面拷贝摘要粘贴 |

方案、价格和功能经常变动。技能会先确认你的 Claude App 和方案实际能做什么，才承诺任何事。完整细节见 [`references/platforms.md`](skill/ai-gym-builder/i18n/zh-Hans/references/platforms.md)。

部分 AI 服务或功能在某些地区（例如中国大陆）没有正式提供，请以你所在地区实际能用的为准。

## 设置流程

1. **免责声明。** 你读一段简短的免责声明，然后输入「我同意」。在那之前不会问任何个人问题。
2. **健康筛查。** 几个是非题。未满 18 岁，或对胸痛这类警讯回答「是」，教练就会停下来，告诉你该找谁。
3. **认识你。** 大约 15 个快问题，一次一题，每题都有可以点击的答案（也可以自己打字）：你的目标、经验、时间、健身房、伤病和单位（kg 或 lb、公里或英里）。说「用默认」就只回答四题。
4. **你的手表或健康 App。** 如果 Claude 读得到，教练会看你最近几周的数据。读不到就手动记录。
5. **你的训练计划。** 教练在对话里给你看第 1 周和整个周期的概要。做记录页之前，想改什么都可以。
6. **你的记录页。** 它做好记录页。打开它，看简短导览（或跳过），再记一组测试，确定能保存。
7. **定期回顾。** 你选一个时间。教练排好定期回顾，并先跑一次测试。只有测试成功后，它才会说「教练会在 07:30 看你的记录」。
8. **交接卡片。** 一张简短的摘要：记录页在哪里、教练什么时候看、哪里痛的时候怎么做，以及怎么改训练计划。

之后，你练、你记录，定期回顾会让训练计划持续前进。每 4 到 8 周，教练会提出下一个训练周期，你同意后才会换。

## 其他安装方式

### 下载链接不能用时

第 1 步的链接需要已发布的版本。如果打不开，就自己做 zip：

1. 在这个 GitHub 页面点绿色的 **Code** 按钮，再点 **Download ZIP**，然后解压缩。
2. 在里面找到 `skill/ai-gym-builder` 文件夹，只压缩这一个文件夹（Mac：按右键，选 **压缩**；Windows：按右键，选 **发送到**，再选 **压缩的 (zipped) 文件夹**）。名称要保持 `ai-gym-builder`，否则上传会失败。
3. 在上面的第 3 步上传这个 zip。

### Claude Code

```bash
git clone https://github.com/tomninjacheng/ai-gym-builder.git
mkdir -p ~/.claude/skills
cp -r ai-gym-builder/skill/ai-gym-builder ~/.claude/skills/
```

启动 Claude Code，输入 `/ai-gym-builder`，或直接说你想要一位健身教练。更多信息见 [Claude Code skills](https://code.claude.com/docs/en/skills)。

## 手表和健康 App

教练会依序尝试这些方式，并告诉你选了哪一个：

1. Claude 已经提供的连接器（例如它内置的健康链接）。
2. 社群制作的连接器。只给高端用户，而且会附上警告，因为它由第三方经营。
3. 从手表 App 导出的文件。
4. 手表 App 的截图。
5. 手动记录。记录页这样也能完整使用。

教练绝不会问你的手表或账号密码。各设备的细节见 [`references/devices.md`](skill/ai-gym-builder/i18n/zh-Hans/references/devices.md)。

## 教练一定遵守的安全规则

- 在问任何个人问题之前，先显示免责声明并等你说「我同意」。
- 只限成年人。未满 18 岁、怀孕，或健康筛查回答「是」的人，在取得许可前它都会停下来。
- 它绝不诊断或治疗伤病，也绝不叫你忍痛练。记录里出现疼痛或停止信号，教练会先传消息给你，才会改任何东西。
- 除非你告诉它医生或物理治疗师已经同意，否则它绝不把动作从你的「避开清单」移除。
- 加重都依固定的小幅度，每次存训练计划之前都会用脚本检查。
- 不提供任何营养建议。
- 它绝不问你的全名、生日、地址、email、电话或密码。

完整的免责声明见 [DISCLAIMER.zh-Hans.md](DISCLAIMER.zh-Hans.md)。

## 常见问题

**谁看得到我的数据？**
只有你和经营 Claude 的公司 Anthropic。你的训练计划和记录存在你自己的 Claude 账号和文件里。这个项目没有服务器，作者永远看不到你的数据。

**要钱吗？**
技能是免费的。Claude 有些功能需要付费方案，例如定时定期回顾。如果你的方案没有某个功能，教练会告诉你，并提供其他做法。

**它会告诉我该吃什么吗？**
不会。第一版不提供任何营养建议。这方面请找注册营养师。

**可以用磅和英里吗？**
可以。设置时你可以选 kg 或 lb、公里或英里。

**有哪些语言？**
英文、繁体中文和简体中文。用中文跟教练说话，它就会用中文回答；记录页可以在「教练」页切换语言。英文是原文，中文翻译如果比英文旧，测试会失败，所以两者会保持一致。

**我是完全的新手，适合吗？**
适合。教练第一次用到术语时都会解释，也会从简单的训练计划开始。记录页的导览里有一分钟的 RPE 练习，教你怎么评估一组做起来有多吃力。

**出问题了，要去哪里回报？**
在这个 repo 开一个 issue，选适合的表单：程序错误、教练内容的安全疑虑，或新的手表或 App。请不要粘贴你真实的健康数据或记录，用一般性的描述说明问题就好。安全或隐私问题请用私下回报，不要开公开的 issue。见 [SECURITY.md](SECURITY.md)。

## repo 里有什么

```
ai-gym-builder/
├── README.md               你在这里（英文原文；中文是 README.zh-Hans.md、README.zh-Hans.md）
├── DISCLAIMER.md           教练是什么、不是什么
├── CONTRIBUTING.md         怎么帮忙
├── LICENSE                 MIT
├── *.zh-Hans.md, *.zh-Hans.md  README 和 DISCLAIMER 的繁体与简体中文版
├── CHANGELOG.md            每个版本改了什么
├── SECURITY.md             怎么回报安全或隐私问题
├── docs/demo/              在线示范页（虚构用户 Riley），由 tools/build_demo.py 产生
├── docs/screenshots/       本页的截图，取自示范页
├── skill/ai-gym-builder/   技能本身
│   ├── SKILL.md            教练的主要指示
│   ├── references/         教练需要时才读的详细指南
│   ├── assets/             记录页模板、示例训练计划、定期回顾和 Garmin 同步提示词
│   ├── i18n/               中文翻译（zh-Hans、zh-Hans）、用语表和来源哈希值
│   ├── scripts/            训练计划检查程序和记录页产生器（Python）
│   └── evals/              测试用户、评分程序和检查
├── tools/                  技能 zip 和示范页的产生器，以及翻译检查工具 i18n.py
├── tests/                  单元测试
└── .github/                自动检查、issue 表单和 pull request 检查清单
```

## 给开发者：运行检查

需要 Python 3.10 以上。基本检查不需要安装额外套件。

```bash
# 单元测试
python3 -m unittest discover -s tests -v

# 用规则检查示例训练计划
python3 skill/ai-gym-builder/scripts/validate_plan.py skill/ai-gym-builder/assets/tracker/plan.example.json

# 检查每份中文翻译是否跟得上英文原文
python3 tools/i18n.py check

# 用示例训练计划做一个记录页，在浏览器打开
python3 skill/ai-gym-builder/scripts/fill_template.py \
  skill/ai-gym-builder/assets/tracker/plan.example.json \
  --logs skill/ai-gym-builder/evals/fixtures/logs.two-weeks.reviewed.json \
  --out /tmp/riley.html
```

打开 `/tmp/riley.html?today=2027-01-18`，就能看到示例训练计划在训练日的样子。`today` 设置会固定日期，所以示例训练计划一定有课可以看。加上 `--lang zh-Hans` 或 `--lang zh-Hans` 会做出中文页面，也可以用 `?lang=zh-Hans` 打开。

英文文件改了以后，`tests/test_i18n.py` 会失败，直到对应的中文翻译更新并记录下来。流程见 [`skill/ai-gym-builder/i18n/README.md`](skill/ai-gym-builder/i18n/README.md)。

在线示范页和截图用的是 Riley 11 周的虚构数据：

```bash
# 改了记录页、免责声明或示范数据之后，重新产生 docs/demo/index.html
python3 tools/build_demo.py

# 从示范页重拍截图（需要 Playwright，见脚本说明）
python3 docs/screenshots/capture.py
```

示范页过期时，`tests/test_demo.py` 会失败。

要做 GitHub 发布版用的技能 zip（第 1 步下载链接指向的文件），运行 `python3 tools/build_zip.py`。它会写出 `dist/ai-gym-builder.zip`。

要发布示范页，到 repo 的 **Settings**，再到 **Pages**，选 **Deploy from a branch**，然后选 `main` 分支和 `/docs` 文件夹。

完整的测试架构（11 个测试用户、AI 评审、浏览器检查和隐私扫描）见 [`skill/ai-gym-builder/evals/README.md`](skill/ai-gym-builder/evals/README.md)（英文）。

## 参与贡献与授权

欢迎帮忙，特别是教练、物理治疗师，以及在不同 Claude App 和方案上使用的人。也欢迎母语者帮忙改进中文用语。请从 [CONTRIBUTING.md](CONTRIBUTING.md) 开始。

以 [MIT 许可证](LICENSE)发布。
