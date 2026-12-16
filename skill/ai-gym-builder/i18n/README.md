# Translations

The coach runs in English, Traditional Chinese (`zh-Hant`, Taiwan and Hong Kong usage) and Simplified Chinese (`zh-Hans`, mainland usage). English is the source. The Chinese files are translations of it and must not drift from it.

## What is translated, and where

| English source | zh-Hant | zh-Hans |
|---|---|---|
| `SKILL.md`, `references/*.md`, `assets/checkin-prompt.md`, `assets/garmin-sync-prompt.md` | `i18n/zh-Hant/` (same paths) | `i18n/zh-Hans/` (same paths) |
| `README.md`, `DISCLAIMER.md` (repo root) | `README.zh-Hant.md`, `DISCLAIMER.zh-Hant.md` | `README.zh-Hans.md`, `DISCLAIMER.zh-Hans.md` |
| Tracker UI text | the `STR` and `STR_RE` tables in `assets/tracker/index.html` | same table, second column |

The translations live inside the skill folder so they install with it. The English `SKILL.md` tells the coach to switch to `i18n/<lang>/SKILL.md` when the user writes in Chinese or `profile.language` is `zh-Hant` or `zh-Hans`. Files that are the same in every language (the tracker template, `scripts/`) are not copied: the Chinese `SKILL.md` says to use the root copies.

What stays in English everywhere: JSON keys, exercise ids (`bench_press`), session ids, enum values (`sore`, `rpe_based`), file names and code. Exercise `name` fields are written in the user's language; `references/programming.md` in each language lists the suggested Chinese name for every id.

## The rule that keeps them in step

`i18n/sources.json` lists every translation, its English source, and the git blob hash of that source when it was last translated. `tests/test_i18n.py` runs `python3 tools/i18n.py check`, which fails when:

- an English source changed since its translation was stamped (`stale`),
- a translation or its source is missing,
- a Chinese file exists that `sources.json` does not list.

So an English edit, from any thread or contributor, turns CI red until the translations catch up. The same test also checks that each zh-Hant and zh-Hans file has the same headings, tables and code blocks as its English source, that the safety texts (disclaimer, emergency message, short reminder, `我同意`) appear word for word where the skill needs them, that the tracker's Chinese disclaimer matches `i18n/<lang>/references/disclaimer.md`, and that every tracker string has both Chinese forms.

## Workflow when the check fails

```bash
python3 tools/i18n.py status                     # which translations are behind
python3 tools/i18n.py diff skill/ai-gym-builder/i18n/zh-Hant/references/platforms.md
#   shows what changed in the English source since the last stamp
# 1. edit the zh-Hant file to match
python3 tools/i18n.py hans skill/ai-gym-builder/i18n/zh-Hant/references/platforms.md
#   2. rebuilds the zh-Hans file from zh-Hant (needs: pip install opencc-python-reimplemented)
# 3. read the zh-Hans diff and fix anything that reads wrong
python3 tools/i18n.py stamp skill/ai-gym-builder/i18n/zh-Hant/references/platforms.md \
                            skill/ai-gym-builder/i18n/zh-Hans/references/platforms.md
```

`hans` runs OpenCC (`tw2sp`, Taiwan phrases to mainland phrases) and then the `HANS_TERMS` list in `tools/i18n.py`, which swaps gym and everyday words that OpenCC leaves in Taiwan form (硬舉 to 硬拉, 課表 to 训练计划, 伏地挺身 to 俯卧撑, 使用者 to 用户). Code, URLs and file paths are protected. It is a starting point, not a finished translation: always read the result. If you fix a word by hand in zh-Hans that OpenCC will get wrong again, add it to `HANS_TERMS` too.

For the tracker: add the English text and its zh-Hant translation to `STR` (or a pattern to `STR_RE`) in `assets/tracker/index.html`, with the zh-Hans form as the second column. `evals/tracker_checks.py` (`chinese_ui`) opens every tab of the demo in both variants and fails if English UI text is left on screen.

## Words

Use the gym words people say on the gym floor, not dictionary translations. `glossary.md` is the list both variants follow (組 / 组, 次, keep `RPE` and `1RM` in Latin letters, 臥推 / 卧推, 硬舉 / 硬拉, 定期回顧 / 定期回顾). Units stay as symbols (`kg`, `lb`, `km`).

## Safety texts

The disclaimer, the short reminder and the emergency message are translated once, in `i18n/<lang>/references/disclaimer.md` and `safety-screen.md`, and copied word for word everywhere else. The emergency message names the local numbers (Taiwan 119, Hong Kong 999, mainland China 120). The English versions remain the reference: if they change, the stale check fails and the Chinese must be redone before release.

## Help wanted

Native speakers are welcome to improve the wording, especially for mainland gym usage in zh-Hans. Keep the meaning of the safety texts exactly.
