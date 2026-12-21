# AI 健身教練建置（AI gym builder）

[English](README.md) | 繁體中文 | [简体中文](README.zh-Hans.md)

這是一個 Claude 技能（skill），能把 Claude 變成你的私人健身教練，還會給你一個在健身房用的手機即時紀錄頁。

在聊天頁面使用這個技能後，Claude 會問你一些問題，帶你完成設定：你的目標、可以練的時間、健身房的設備和舊傷。接著它會幫你排一份 4 到 8 週的肌力課表，並做好你的紀錄頁。整個過程大約 20 到 30 分鐘，大部分問題點一下就能回答。

之後，所有事情都在這個即時紀錄頁上進行。它是 Claude 裡的 artifact，也就是 Claude 幫你做好、存在你帳號裡的網頁，用手機就能打開。到了健身房，看今天要練什麼，每做完一組就記下來，進度圖表也會跟著你的紀錄慢慢累積。覺得哪裡怪怪的，就在那一天或那個動作留句話，像是「左膝有點緊」或「這組太輕鬆」。教練每次定期回顧時讀的也是同一個頁面，所以你記下的每一組和每則備註它都看得到。接著它會調整課表，並直接在頁面上回覆你。

剛接觸重訓嗎？第一次打開頁面時，會有簡短導覽帶你認識每個地方，也教你怎麼評估一組做起來有多吃力（這叫 RPE）。

**你負責練和記錄，教練看了再幫你調整。**

<p align="center">
  <img src="docs/screenshots/home.png" width="190" alt="首頁：今天的課、本週的課程列、已記錄的天數，以及背蹲舉朝目標的進度">
  <img src="docs/screenshots/today.png" width="190" alt="今天頁面：早上的體重和左肩狀況檢查，接著是臥推和上次的組數">
  <img src="docs/screenshots/progress-dark.png" width="190" alt="深色模式的進度頁：最佳深蹲、完成的訓練次數、體重趨勢，以及附目標線的估算 1RM 圖表">
  <img src="docs/screenshots/coach.png" width="190" alt="教練頁：目標、下一次測試、定期回顧時間，以及每次課表修改的日期和原因">
</p>

<p align="center">
  <img src="docs/screenshots/tour-log.png" width="190" alt="第一次打開的導覽，「記錄一組」這一步：範例組數是重量 60、次數 8、RPE 8 和綠色勾勾，並說明怎麼記錄">
  <img src="docs/screenshots/tour-rpe.png" width="190" alt="導覽裡的 RPE 練習：從 RPE 10（一下都不剩）到 5-6（還能做 4 下以上）的表格，7 和 8 標成平常的目標">
</p>

<p align="center"><sub>截圖裡的 Riley 是虛構的使用者，已經練了 11 週。最後兩張是第一次打開時的導覽和 RPE 練習。截圖是英文介面，紀錄頁可以在「教練」頁切換成繁體或簡體中文。</sub></p>

<p align="center"><b><a href="https://tomninjacheng.github.io/ai-gym-builder/demo/">試用線上示範</a></b><br><sub>直接在瀏覽器裡看 Riley 的紀錄頁，不用安裝任何東西。這個 repo 開啟 GitHub Pages 後，連結才會生效。你在那裡記錄的東西只會留在你自己的瀏覽器裡。</sub></p>

> **安全第一。** 這是 AI 工具，不是醫師、物理治療師或有證照的教練。只限成年人使用，也不提供任何營養建議。開始之前請先讀[免責聲明](DISCLAIMER.zh-Hant.md)。

---

## 目錄

- [5 個步驟完成設定](#5-個步驟完成設定)
- [你會得到什麼](#你會得到什麼)
- [你需要什麼](#你需要什麼)
- [設定流程](#設定流程)
- [其他安裝方式](#其他安裝方式)
- [手錶和健康 App](#手錶和健康-app)
- [教練一定遵守的安全規則](#教練一定遵守的安全規則)
- [常見問題](#常見問題)
- [repo 裡有什麼](#repo-裡有什麼)
- [給開發者：執行檢查](#給開發者執行檢查)
- [參與貢獻與授權](#參與貢獻與授權)

## 5 個步驟完成設定

完全不用寫程式。這個教練**只能在 Claude 上用**，因為它要幫你做一個能存資料的即時紀錄頁，其他 AI 助理目前還做不到。中文翻譯已經包含在技能裡，你用中文跟教練說話，它就用中文回答，紀錄頁也會顯示中文。

你需要一個 Claude 帳號。除了定期回顧需要付費方案，其他功能用免費方案就可以。

1. **下載教練。** 點這個連結：[ai-gym-builder.zip](https://github.com/tomninjacheng/ai-gym-builder/releases/latest/download/ai-gym-builder.zip)。瀏覽器會下載一個檔案，不用解壓縮。
2. **打開檔案功能。** 打開 [claude.ai](https://claude.ai)，點你的名字或頭像，再點 **Settings**，然後點 **Capabilities**。打開 **Code execution and file creation**（有些畫面叫 **Create and edit files**）。
3. **把教練加進 Claude。** 在側邊欄點 **Plugins**，再點 **Add**，然後點 **Upload plugin**，選第 1 步下載的 zip。如果你看到的是 **Customize** 而不是 **Plugins**，就點 **Customize**，再點 **Skills**，然後點 **+**，再點 **Upload a skill**。
4. **開始。** 開一個新對話，輸入：**幫我設定健身教練。**
5. **回答問題。** 點一個答案，或自己打字。不確定的就說「跳過」。最後 Claude 會給你紀錄頁，用手機打開，跟著簡短導覽走一遍就好。

如果選單跟這裡寫的不一樣，可以看 Anthropic 的說明文章 [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)，裡面有最新步驟（2026 年 12 月確認）。

## 你會得到什麼

1. **一個手機上的即時紀錄頁。** 這是你每天都會用的東西：
   - **首頁：** 今天的課、這一週的安排和最新進度，一個畫面就看得到。
   - **今天：** 今天要練的內容，每一組都能記下重量、次數和有多吃力（RPE），還有一個給教練的備註欄。
   - **歷史：** 你記錄過的每一天，下面附上教練的回覆。
   - **進度：** 主項、體重和每週組數的圖表。
   - **教練：** 你的目標、下一次測試，以及每次課表修改的日期，每一次都附一句話說明原因。
   - **第一次打開的導覽**，加上一分鐘的 **RPE 練習**和小測驗。隨時按 **?** 按鈕就能再看一次。
2. **一份課表。** 依照你的目標、經驗、時間、健身房和傷病排出的 4 到 8 週訓練週期。可能讓舊傷惡化的動作會被拿掉，痠痛的日子也會有比較安全的替代動作。
3. **一位會定期回顧的教練。** 在你選的時間（例如每個訓練日隔天早上 7:30），教練會看你的紀錄和備註，照清楚的規則調整重量，再把回覆寫在你的頁面上。只要有任何像是疼痛或受傷的跡象，它會先傳訊息給你，才會改任何東西。

## 你需要什麼

- **一個 Claude 帳號。** 免費方案就能用，自動定期回顧需要付費方案。見下表。
- **一間健身房，或家裡有一些器材。** 教練會依你手邊的器材排課。
- **可選：手錶或健康 App**（Garmin、Apple Watch 等）。沒有也沒關係，手動記錄就很夠用。

| Claude App | 你會拿到的紀錄頁 | 教練在頁面上回覆 | 自動定期回顧 |
|---|---|---|---|
| Claude App（網頁、桌面、手機） | 會存資料的完整即時紀錄頁 | 會 | 可以，付費方案用排程任務 |
| Claude Code 或 Claude Desktop | 紀錄頁或 HTML 檔 | 會，只要定期回顧讀得到那個檔案 | 可以，用排程任務 |
| 免費方案的任何 Claude App | 會存資料的完整即時紀錄頁 | 你貼上摘要後，教練在對話裡回覆 | 行事曆提醒，然後你從頁面複製摘要貼上 |

方案、價格和功能經常變動，所以技能會先確認你的 Claude App 和方案實際能做什麼，才跟你承諾。完整細節見 [`references/platforms.md`](skill/ai-gym-builder/i18n/zh-Hant/references/platforms.md)。

部分 AI 服務或功能在某些地區（例如中國大陸）沒有正式提供，請以你所在地區實際能用的為準。

## 設定流程

1. **免責聲明。** 你讀一段簡短的免責聲明，然後輸入「我同意」。在那之前，教練不會問任何個人問題。
2. **健康篩檢。** 幾個是非題。如果你未滿 18 歲，或對胸痛這類警訊回答「是」，教練就會停下來，告訴你該先去找誰。
3. **認識你。** 最多 19 個簡單的問題，一次一題，可以點選答案，也可以自己打字。內容包括你的目標、經驗、時間、健身房、傷病和單位（kg 或 lb、公里或英里）。趕時間的話，說「用預設」就只要回答四題。
4. **你的手錶或健康 App。** 如果 Claude 讀得到，教練會看你最近幾週的資料。讀不到就手動記錄。
5. **你的課表。** 教練在對話裡給你看第 1 週和整個週期的概要。在它做紀錄頁之前，想改什麼都可以。
6. **你的紀錄頁。** 教練做好紀錄頁後，打開它，看簡短導覽（或跳過），再記一組測試，確定能存檔。
7. **定期回顧。** 你告訴教練你住的城市，再選一個時間。教練排好定期回顧，並先跑一次測試。測試成功後，它才會跟你說「教練會在 07:30 看你的紀錄」。
8. **交接卡片。** 一張簡短的摘要：紀錄頁在哪裡、教練什麼時候看、哪裡痛的時候該怎麼做，以及怎麼改課表。

之後，你只要練和記錄，定期回顧會讓課表一直往前推。每 4 到 8 週，教練會提出下一個訓練週期，你同意之後才會換。

## 其他安裝方式

### 下載連結不能用時

第 1 步的連結要等版本發布後才能用。如果打不開，就自己做 zip：

1. 在這個 GitHub 頁面點綠色的 **Code** 按鈕，再點 **Download ZIP**，然後解壓縮。
2. 在裡面找到 `skill/ai-gym-builder` 資料夾，只壓縮這一個資料夾（Mac：按右鍵，選 **壓縮**；Windows：按右鍵，選 **傳送到**，再選 **壓縮的 (zipped) 資料夾**）。名稱要保持 `ai-gym-builder`，否則上傳會失敗。
3. 在上面的第 3 步上傳這個 zip。

### Claude Code

```bash
git clone https://github.com/tomninjacheng/ai-gym-builder.git
mkdir -p ~/.claude/skills
cp -r ai-gym-builder/skill/ai-gym-builder ~/.claude/skills/
```

啟動 Claude Code，輸入 `/ai-gym-builder`，或直接說你想要一位健身教練。更多資訊見 [Claude Code skills](https://code.claude.com/docs/en/skills)。

### Claude Code，用外掛安裝

這個 repo 也是一個外掛市集（plugin marketplace）。在 Claude Code（2.1.275 版或更新）輸入：

```
/plugin install ai-gym-builder --marketplace tomninjacheng/ai-gym-builder
```

或在終端機執行：

```bash
claude plugin marketplace add tomninjacheng/ai-gym-builder
claude plugin install ai-gym-builder@tomninjacheng-plugins
```

用外掛安裝時，技能的指令是 `/ai-gym-builder:ai-gym-builder`。之後要更新到新版本，執行 `claude plugin update ai-gym-builder@tomninjacheng-plugins`。

## 手錶和健康 App

教練會依序嘗試這些方式，並告訴你選了哪一個：

1. Claude 已經提供的連接器（例如它內建的健康連結）。
2. 社群製作的連接器。只適合進階使用者，而且教練會先提醒你，因為它由第三方維護。
3. 從手錶 App 匯出的檔案。
4. 手錶 App 的截圖。
5. 手動記錄。紀錄頁這樣也能完整使用。

教練絕不會問你的手錶或帳號密碼。各裝置的細節見 [`references/devices.md`](skill/ai-gym-builder/i18n/zh-Hant/references/devices.md)。

## 教練一定遵守的安全規則

- 在問任何個人問題之前，先顯示免責聲明並等你說「我同意」。
- 只限成年人。未滿 18 歲、懷孕，或健康篩檢回答「是」的人，在取得許可之前，它都會停下來。
- 它絕不診斷或治療傷病，也絕不叫你忍痛練。紀錄裡出現疼痛或停止訊號時，教練會先傳訊息給你，才會改任何東西。
- 除非你告訴它醫師或物理治療師已經同意，否則它絕不把動作從你的「避開清單」移除。
- 加重都照固定的小幅度，每次存課表之前都會用腳本檢查。
- 不提供任何營養建議。
- 它絕不問你的全名、生日、地址、email、電話或密碼。

完整的免責聲明見 [DISCLAIMER.zh-Hant.md](DISCLAIMER.zh-Hant.md)。

## 常見問題

**誰看得到我的資料？**
只有你和開發 Claude 的公司 Anthropic。你的課表和紀錄存在你自己的 Claude 帳號和檔案裡。這個專案沒有伺服器，作者永遠看不到你的資料。

**要錢嗎？**
技能本身免費。Claude 有些功能需要付費方案，例如排程的定期回顧。如果你的方案沒有某個功能，教練會告訴你，並提供其他做法。

**它會告訴我該吃什麼嗎？**
不會。第一版不提供任何營養建議。這方面請找營養師。

**可以用磅和英里嗎？**
可以。設定時你可以選 kg 或 lb、公里或英里。

**有哪些語言？**
英文、繁體中文和簡體中文。用中文跟教練說話，它就會用中文回答；紀錄頁可以在「教練」頁切換語言。英文是原文，只要中文翻譯落後英文，測試就會失敗，所以兩邊會保持一致。

**我是完全的新手，適合嗎？**
適合。教練第一次用到術語時都會解釋，也會從簡單的課表開始。紀錄頁的導覽裡有一分鐘的 RPE 練習，教你怎麼評估一組做起來有多吃力。

**出問題了，要去哪裡回報？**
在這個 repo 開一個 issue，選適合的表單：程式錯誤、教練內容的安全疑慮，或想支援新的手錶或 App。請不要貼上你真實的健康資料或紀錄，用一般的描述說明問題就好。安全或隱私問題請用私下回報，不要開公開的 issue。見 [SECURITY.md](SECURITY.md)。

## repo 裡有什麼

```
ai-gym-builder/
├── README.md               你在這裡（英文原文；中文是 README.zh-Hant.md、README.zh-Hans.md）
├── DISCLAIMER.md           教練是什麼、不是什麼
├── CONTRIBUTING.md         怎麼幫忙
├── LICENSE                 MIT
├── .claude-plugin/         marketplace.json，讓 Claude Code 能從這個 repo 安裝外掛
├── *.zh-Hant.md, *.zh-Hans.md  README 和 DISCLAIMER 的繁體與簡體中文版
├── CHANGELOG.md            每個版本改了什麼
├── SECURITY.md             怎麼回報安全或隱私問題
├── docs/demo/              線上示範頁（虛構使用者 Riley），由 tools/build_demo.py 產生
├── docs/screenshots/       本頁的截圖，取自示範頁
├── skill/ai-gym-builder/   技能本身
│   ├── .claude-plugin/     plugin.json（外掛的名稱、版本和說明）和 icon.png
│   ├── README.md           給外掛目錄看的簡短外掛說明
│   ├── SKILL.md            教練的主要指示
│   ├── references/         教練需要時才讀的詳細指南
│   ├── assets/             紀錄頁範本、範例課表、定期回顧和 Garmin 同步提示詞
│   ├── i18n/               中文翻譯（zh-Hant、zh-Hans）、用語表和來源雜湊值
│   ├── scripts/            課表檢查程式和紀錄頁產生器（Python）
│   └── evals/              測試使用者、評分程式和檢查
├── tools/                  技能 zip 和示範頁的產生器，以及翻譯檢查工具 i18n.py
├── tests/                  單元測試
└── .github/                自動檢查、issue 表單和 pull request 檢查清單
```

## 給開發者：執行檢查

需要 Python 3.10 以上。基本檢查不需要安裝額外套件。

```bash
# 單元測試
python3 -m unittest discover -s tests -v

# 用規則檢查範例課表
python3 skill/ai-gym-builder/scripts/validate_plan.py skill/ai-gym-builder/assets/tracker/plan.example.json

# 檢查每份中文翻譯是否跟得上英文原文
python3 tools/i18n.py check

# 用範例課表做一個紀錄頁，在瀏覽器打開
python3 skill/ai-gym-builder/scripts/fill_template.py \
  skill/ai-gym-builder/assets/tracker/plan.example.json \
  --logs skill/ai-gym-builder/evals/fixtures/logs.two-weeks.reviewed.json \
  --out /tmp/riley.html
```

打開 `/tmp/riley.html?today=2027-01-18`，就能看到範例課表在訓練日的樣子。`today` 設定會把日期固定住，所以頁面上一定有課可以看。加上 `--lang zh-Hant` 或 `--lang zh-Hans` 會做出中文頁面，也可以用 `?lang=zh-Hant` 打開。

英文檔案改了以後，`tests/test_i18n.py` 會失敗，直到對應的中文翻譯更新並記錄下來。流程見 [`skill/ai-gym-builder/i18n/README.md`](skill/ai-gym-builder/i18n/README.md)。

線上示範頁和截圖用的是 Riley 11 週的虛構資料：

```bash
# 改了紀錄頁、免責聲明或示範資料之後，重新產生 docs/demo/index.html
python3 tools/build_demo.py

# 從示範頁重拍截圖（需要 Playwright，見腳本說明）
python3 docs/screenshots/capture.py
```

示範頁過期時，`tests/test_demo.py` 會失敗。

要做 GitHub 發布版用的技能 zip（第 1 步下載連結指向的檔案），執行 `python3 tools/build_zip.py`。它會產生 `dist/ai-gym-builder.zip`。

要發布示範頁，到 repo 的 **Settings**，再到 **Pages**，選 **Deploy from a branch**，然後選 `main` 分支和 `/docs` 資料夾。

完整的測試架構（11 個測試使用者、AI 評審、瀏覽器檢查和隱私掃描）見 [`skill/ai-gym-builder/evals/README.md`](skill/ai-gym-builder/evals/README.md)（英文）。

## 參與貢獻與授權

歡迎幫忙，特別是教練、物理治療師，以及在不同 Claude App 和方案上使用的人。請從 [CONTRIBUTING.md](CONTRIBUTING.md) 開始。

以 [MIT 授權](LICENSE)釋出。
