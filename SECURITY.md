# Security policy

## What this project touches

channel-forge runs locally and has no server component. It makes outbound HTTPS requests to
exactly two kinds of place:

- the **YouTube Data API v3**, when `YOUTUBE_API_KEY` is set, for channel and video metadata;
- **`i.ytimg.com`**, to fetch public thumbnails;
- your own **OpenAI-compatible endpoint** (`LLM_BASE_URL`), when you configure one, for the
  `script` and `vision` stages.

Nothing is uploaded anywhere unless you set an endpoint yourself. There is no telemetry.

## Secrets

Keys live in `.env`, which is git-ignored, and are read from the environment. Never commit a
key, paste one into an issue, or hardcode one in a stage. If you think a key has leaked,
revoke it at the provider first — rotating the value in this repo does not help, because the
old one is still in your shell history and the provider's logs.

## Supported versions

Fixes land on `main` and in the latest tagged release. There are no maintenance branches.

| Version | Supported |
|---|---|
| 0.7.x (latest) | yes |
| older | no |

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Use GitHub's private reporting: **Security** tab → **Report a vulnerability**. If that is not
available, email the maintainer at the address on the GitHub profile.

Include the version (`channel-forge --version`), what an attacker could do, and the smallest
reproduction you have. You can expect an acknowledgement within a few days and a fix or a
clear decision within two weeks. Credit is given in the release notes unless you ask
otherwise.

## Out of scope

- Rate limits or quota costs on your own YouTube API key.
- Content policy decisions made by YouTube about what you publish.
- Anything that requires the tool to download videos — it does not, and will not.
