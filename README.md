# Veytrix Studio

**496 Veytrix commands for Antigravity** · [Browse all commands](COMMANDS.md) · [Source mapping](skills.tsv)

Make an OBS Short, synthesize a Hindi voiceover, add an instrumental beat or edit a local clip. The eight core commands run without a media subscription. Another 488 commands load selected third-party guides when used. A guide is a set of instructions, not an installed application.

## Windows quick start

Install Git and Python 3.12 x64. Open PowerShell in a short path and run:

```powershell
git clone https://github.com/VeytrixLabs/Veytrix-Studio.git
cd Veytrix-Studio
.\INSTALL.bat
```

Open the cloned **Veytrix-Studio** folder in Antigravity after the tests pass. Start a new chat and try:

> /veytrix-obs Meri latest OBS recording se 30 second ka Short banao. Hindi narration, gaming BGM aur SFX lagao.

Stop OBS recording first. The default input directory is `D:\OBS`. You can supply a different folder or file in your prompt. The editor samples eight frames and renders one continuous segment. Local processing preserves the original recording. Preview images and exports remain in `output`. Antigravity may send chat context or previews to its model provider.

## Core commands

| Command | Result |
| --- | --- |
| /veytrix-obs | Narrated OBS clip with music and effects |
| /veytrix-studio | Coordinate footage, narration and soundtrack |
| /veytrix-video | Trim, join, resize and mix local footage |
| /veytrix-voice | Synthetic Hindi or English narration |
| /veytrix-song | Electronic vocoder vocals with accompaniment |
| /veytrix-bgm | Instrumental relax, pop, gaming or lo-fi music |
| /veytrix-sfx | Ten synthesized effects including whoosh, coin and boom |
| /veytrix-library | Find a command by topic |

## What's changed

- All active commands use one prefix, `/veytrix-`. Try `/veytrix-motion-create`, `/veytrix-captions`, `/veytrix-skill-creator`, `/veytrix-roblox-luau` or `/veytrix-youtube-seo`.
- Removed the ElevenLabs and Higgsfield integrations, including Hypermotion. Local sound tools use eSpeak NG, NumPy and FFmpeg. They do not imitate hosted voice or video models.
- Replaced bulk submodule imports with a curated list. Excluded known paid or account-dependent workflows and many unverified entries. Some free skills may also be absent. The count is commands, not unique capabilities.
- The included guides target local, no-cost workflows for individual creators. No payment or API key is requested by setup. Antigravity usage limits and third-party licensing still apply.

## Upgrade an existing clone

In the repository root run `git pull --ff-only`, then run `INSTALL.bat` again. Restart the workspace. If Git reports local changes, keep them and use a fresh clone in another directory. The installer archives obsolete generated commands under `.veytrix/archive` as text. It leaves custom files and previous submodule downloads alone. Old source folders may remain on disk and are no longer registered by this installer. A fresh clone avoids those leftovers.

## Guides and downloads

Setup generates the workspace command files from [skills.tsv](skills.tsv). Use `py -3 setup.py --find roblox` to search them. On first use, `py -3 setup.py --guide veytrix-roblox-luau` fetches the selected guide directory from the pinned Git revision. Git stores its cache in `.veytrix`. This requires internet access. Check a guide's requirements before following it. Some need free local software such as Blender, Godot or Node.js. Do not use paid options or cloud accounts suggested by external documentation. If a guide triggers the billing keyword check, the loader stops. This check is precautionary and cannot certify every linked dependency or future pricing change.

| Source | Commands | Terms |
| --- | ---: | --- |
| Veytrix local tools and library | 8 | Local rendering and search |
| [Agentic Awesome Skills](https://github.com/sickn33/agentic-awesome-skills/tree/a01463c8bbe23bf7a91ae901ae70a11ca6c1a268) | 465 | Selected entries. Original writing CC BY 4.0, code MIT, individual contributions retain their own licenses. |
| [Anthropic Skills](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070) | 16 | Document, design and development instructions. Check the individual skill license. |
| [Remotion Skills](https://github.com/remotion-dev/skills/tree/82b4a2d87e24bab5384976b91a8aa2ed3da4162a) | 7 | Only use under the [free license](https://github.com/remotion-dev/skills/blob/82b4a2d87e24bab5384976b91a8aa2ed3da4162a/LICENSE.md) if eligible. Individuals qualify. Larger commercial teams should use local FFmpeg instead. |

Veytrix names are workspace aliases. Original authors retain credit. Source names in the mapping and licenses identify upstream material.

## Tests

Run `py -3 check.py` for registration and migration checks. Run `.\.venv\Scripts\python.exe studio.py test` for media smoke tests. These checks do not exercise all third-party guides or Antigravity itself.
