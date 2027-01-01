# Veytrix Studio

Five version-pinned collections for Antigravity. Discover commands with `/studio-library`. Local aliases use the `/veytrix-` prefix. This is an independent integration by VeytrixLabs. Original skill files, support scripts, authorship and licensing remain upstream.

## Install on Windows

Install Git and Python 3.10 or later. Run these commands in PowerShell from a short parent path to reduce Windows path length issues.

```powershell
git clone https://github.com/VeytrixLabs/Veytrix-Studio.git
cd Veytrix-Studio
py -3 setup.py
```

Alternatively, after cloning, double-click INSTALL.bat. Use a Git clone, since the installer reads Git submodule references. Open the **Veytrix-Studio** root in local Antigravity after setup. Start a new chat. Reload the workspace after adding more commands. The local installer downloads code and registers instructions, without running provider installers or using API credits.

### Smaller installation

The Awesome collection contains thousands of entries. For limited RAM or a faster startup, use this instead of the full setup in a fresh clone.

```powershell
py -3 setup.py --only remotion anthropic elevenlabs higgsfield
```

Run setup without flags later to add the full collection. Already installed providers stay registered. To find a command locally run `py -3 setup.py --find captions`. The generated catalog.json lists command names and original paths. Duplicate or long names receive a stable suffix. If an agent cannot list all aliases, use /studio-library to select one by topic.

## Try it

| Task | Prompt |
| --- | --- |
| Product ad | `/veytrix-hypermotion Plan a 15-second vertical headphone reveal. Draft the prompt only.` |
| Video | `/veytrix-remotion-create Create a 9:16 intro using my local clips.` |
| Subtitles | `/veytrix-remotion-captions Add timed captions to my video.` |
| New skill | `/veytrix-anthropic-skill-creator Design a reusable editing checklist.` |
| Music | `/veytrix-elevenlabs-music Draft a brief for a soft instrumental loop.` |
| Discovery | `/studio-library Find the best skills for a YouTube intro and thumbnail.` |

## Sources and terms

- [remotion-dev/skills](https://github.com/remotion-dev/skills/tree/82b4a2d87e24bab5384976b91a8aa2ed3da4162a) — Remotion video skills. Review the Remotion License for your usage.
- [anthropics/skills](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070) — Anthropic skills. Check the license inside each skill.
- [elevenlabs/skills](https://github.com/elevenlabs/skills/tree/0b96c4747da23706eb3dcd1a305f3424417d3c10) — ElevenLabs toolkit. MIT for the code. Voice, music and other hosted features need an API key and may require payment.
- [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills/tree/a01463c8bbe23bf7a91ae901ae70a11ca6c1a268) — Agentic Awesome Skills. Original code MIT, original writing CC BY 4.0. Imported skills retain their own terms.
- [seancrowe01/higgsfield-claude-toolkit](https://github.com/seancrowe01/higgsfield-claude-toolkit/tree/22988c987d65786d9319b1fc931021631d116ed2) — Sean Crowe’s community toolkit, MIT. Only the Higgsfield hypermotion-video skill is registered from this source. Live rendering requires authenticated Higgsfield access and may consume credits.

The four main collections are scanned for SKILL.md files in their skill directories. The complete repositories are Git submodules. New names are local aliases only. The installer prints actual counts. Counts are not a promise of unique workflows or compatibility. Some tools require Node.js, an MCP server, a vendor account or a particular agent. The library does not provide a subscription or a standalone local video model.

## Troubleshooting and privacy

Do not put keys in prompts or commit .env files. Review the selected source and any command before allowing execution, uploads or payments. Use a separate workspace for untrusted code. Never auto-run the whole catalog. For a failed fetch, check GitHub access, then run setup again. If a pin differs, use a clean clone instead of overwriting local changes. A downloaded ZIP omits the upstream repositories.
