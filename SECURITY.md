# Security and privacy

## Not for medical emergencies

If you are hurt, have chest pain, feel faint or think something is seriously wrong, stop training and call your local emergency number or see a doctor. This page and the issue tracker are not watched around the clock, and the people who run this project cannot give medical help.

## Report a problem privately

Please do not open a public issue for a security or privacy problem. Use GitHub's private vulnerability reporting instead:

1. Go to the **Security** tab of this repo.
2. Click **Report a vulnerability**.
3. Describe what you found and how to see it happen.

Only the maintainers can read the report. We aim to reply within 7 days and will tell you what we plan to do. If you would like credit in the changelog when it is fixed, say so in the report.

Please do not put your own real health details, logs, passwords or API keys in the report. Made-up example data is enough.

## What counts

Report it privately if you find any of these:

- A secret in the repo or its history: an API key, token, password or private key.
- Real personal data in the repo: a real person's name, email, health details or training logs.
- A way for the tracker page to run code it should not, for example script injection through a plan or log file.
- A way for the tracker page or a script to send a user's data anywhere other than their own AI account or browser.
- A skill instruction that makes the coach ask for passwords, full names, dates of birth or other identity details, or that leaks them.
- A script in this repo that could change or delete files outside the folders it is meant to work in.

## What does not count

These are welcome, but as normal public issues:

- Coaching advice you think is wrong or unsafe. Use the **Safety concern** issue form.
- Bugs in the tracker that do not expose data. Use the **Bug report** form.
- Problems with your AI provider, watch maker or a third-party connector. Report those to that company.

## Supported versions

Only the latest release on the `main` branch gets fixes.

## How we keep secrets out

Every pull request runs `skill/ai-gym-builder/evals/privacy_scan.py`. It looks for personal data and for common API key and token formats, and the check fails if it finds any. You can run it yourself before you push:

```bash
python3 skill/ai-gym-builder/evals/privacy_scan.py
```

Add `--history` to also scan every past commit.
