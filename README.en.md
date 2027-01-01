<div align="center">

# ShotSpeak · 镜译

**Turn a rough idea into a scene an actor and camera operator can follow.**

One director and eight specialist skills for AI short films.

[Install](INSTALL.md) · [Single-file edition](ShotSpeak.md) · [Individual skills](skills) · [Sources](docs/reference.md) · [中文](README.md)

</div>

## Water Margin

<p><a href="https://www.douyin.com/video/7724646028121087066"><picture><source media="(max-width: 640px)" srcset="https://raw.githubusercontent.com/zyb0618/FarmerCue/main/assets/water-margin/yan-qing-mobile.webp" /><img alt="Watch Yan Qing on Douyin. He faces Ren Yuan in the ring, then straightens the flower in his hair." src="assets/water-margin/yan-qing.webp" width="100%" /></picture></a></p>

<p><a href="https://www.douyin.com/video/7725318778208722633"><picture><source media="(max-width: 640px)" srcset="https://raw.githubusercontent.com/zyb0618/FarmerCue/main/assets/water-margin/zhang-shun-mobile.webp" /><img alt="Watch Zhang Shun on Douyin. He holds Li Kui at bay with a pole, then dodges a punch underwater." src="assets/water-margin/zhang-shun.webp" width="100%" /></picture></a></p>

**Watch on Douyin**　[Yan Qing in the Ring ↗](https://www.douyin.com/video/7724646028121087066) · [Zhang Shun Takes Li Kui Underwater ↗](https://www.douyin.com/video/7725318778208722633)

<details>
<summary>Shot notes · A flower and a raised eyebrow</summary>

**Yan Qing.** Stay wide enough to see both wrestlers’ feet. After the throw, all we need is a close-up of the hand that just toppled Ren Yuan. Try this ending in ShotSpeak.

> Give Yan Qing five seconds after the throw. As Ren Yuan hits the boards, Yan Qing steadies himself. Wait for the boards to settle before cutting in. Yan Qing straightens the flower in his hair. A petal trembles as his fingers fall away. Keep the crowd cheering offscreen.

**Zhang Shun.** A raised eyebrow gives away who expects to win, even before the fight moves into the river. Try carrying the action across the waterline.

> Plan three shots. On deck, Li Kui closes in from screen left. On the right, Zhang Shun meets his gaze and raises an eyebrow. Follow them into the river at water level until spray fills the frame. Cut underwater. A fist still coming from the left skims Zhang Shun’s face, trailing bubbles. Muffle the shouts from the bank the instant we go under.

These exercises draw on the finished shorts. ShotSpeak plans the shots and writes prompts for a separate video generator.

</details>

[Third-party methods, pinned sources and licenses](SOURCES.md)

[Find a freeze at 0:05 in a six-second clip](examples/review/README.md) · Offline shot review with Python and FFmpeg. No API key required.

**v0.13.0** · [On-location sound by default and delivery checks for Chinese prompts](docs/delivery.md) · [Kling 4.5 storyboard-first workflow](docs/models.md) · [Directing lessons from three shorts](docs/directing.md) · [Short video and creator feedback](docs/audience.md) · [Positive phrasing](docs/positive.md) · [Personal Harness²](docs/harness.md) · [Story and staging checks](docs/logic.md) · [One frame, three styles](docs/exploration.md) · [Project handoff](docs/handoff.md) · [Templates](templates) · [Conversation checks](docs/field-test.md)

### Send one link to your AI

~~~text
Install and verify ShotSpeak in this project using https://github.com/zyb0618/FarmerCue/blob/main/INSTALL.md
~~~

The repository is public. If your assistant cannot open the link, point it to `INSTALL.md` at the root of your local clone. Keep tokens and keys out of chat.

A project agent with file access can install all nine skills and check their contents. A chat assistant can use the manual in the current conversation. [Installation instructions](INSTALL.md) · [Installer source](install.py)

![A woman in a red jacket chasing a bus in the rain](assets/rain.webp)

> She runs for the bus. It pulls away. She smiles.

Stay with her instead of following the bus. Let her raised hand hang in the air for half a beat. She uses it to brush wet hair off her forehead and smiles. As the engine recedes, we hear the rain hitting the shelter again.

That small gesture is the point of ShotSpeak. A direction like “make it a little awkward” becomes something visible, with room for the audience to interpret it.

## Start in a chat

Ask an assistant with repository access to read [ShotSpeak.md](ShotSpeak.md) directly. You can also attach the file from your local clone or paste its contents in a chat approved for this material. The instructions and cases are in Chinese. Ask for an answer in your preferred language.

~~~text
Use the attached ShotSpeak guide. Reply in English.
An old bookshop closes for good tomorrow. As the owner leaves tonight,
he turns the sign to OPEN. Don't explain why. No other characters.
Give me a 15-second vertical shot list and one copy-ready video prompt.
~~~

If you attach an image, say whether it is a literal first frame, a character reference, or a style reference. When a decision is open, use the chat’s tappable choices if available. Select one input mode or combine compatible styles. Free text also works, including “B + C” in text-only chats. Ask for a deep interview or say “draft directly” to skip it. Full plans include staging and pacing diagrams as static SVG files or source. Research needs a host with access to the relevant sources. Use your preferred video tool to generate footage. Timing is an editing target, subject to that tool’s controls.

### Before spending credits

Once the dramatic choice is clear, the director asks which video model you use, what each reference controls and whether you want to explore the look first. “Undecided, no assets, one final render” is a useful answer. Compare three treatments of the same frame on paper. If your look is already approved, keep it.

For a difficult shot, ask what the audience would miss if it were removed. Compare two camera positions and agree on a visible success condition. With one render left, save it for the final. If a test is affordable, isolate just the risky action.

### Check every draft

Trace each decision back to what the character could know at that moment. Then walk the route and check the view from each camera position. An overhead shot can show the audience a lost glove while the child behind a solid bench still cannot see it. [See the sightlines and the four revised shots](docs/logic.md).

Repeat both checks after a rewrite, a tighter word limit or a change of camera. Recheck the affected shots against the original constraints. Storyboards and reviews include brief findings. Prompt-only replies keep them out of the text. A script check cannot establish what happened in unseen footage.

### Learn from each revision

Personal Harness² v1.1 is built into the nine skills and the single-file edition. Quick rewrites stay brief. For revisions, keep a known good draft, test one change, and check what got worse. If the same mistake returns, change the review method too. Try the new check against an old failure and a successful scene before adopting it.

Keep project decisions separate from untested ideas. Reuse a method across projects only when the evidence supports it and the author has confirmed its scope. See the [worked example](docs/harness.md) and [review log](templates/LESSONS.md). With permission, the assistant can maintain LESSONS.md in the film’s own folder. Otherwise, take the handoff card with you. This process does not train the model.

### Continue in a new chat

Ask for a handoff card and bring it, the relevant assets and ShotSpeak.md to the new chat. For larger projects, copy the [five blank templates](templates) into a private folder. They cover the creative brief, visual bible, director’s decisions, continuity and test results. The chat edition also works without these files. It does not automatically remember other conversations.

## Install in a project

Use a local project or an authorized private project. Keep these files out of public commits.

The [installer](install.py) uses Python 3.9+ and a local copy of this repository. From the target project, run the following commands. Choose the host ID from the [directory table](INSTALL.md). Supported IDs include codex, claude-code, antigravity, cursor and opencode.

~~~sh
python3 "/path/to/FarmerCue/install.py" --agent codex
python3 "/path/to/FarmerCue/install.py" --agent codex --check
~~~

The installer skips matching copies and stops before writing on a conflict. The second command checks files without writing. Check the host’s skill list separately and reopen the project if needed.

| Skill | Use it for |
| --- | --- |
| [shotspeak](skills/shotspeak/SKILL.md) | Choose the relevant methods and deliver one coherent plan |
| [shotspeak-research](skills/shotspeak-research/SKILL.md) | Compare source materials, public prompts and failure cases |
| [shotspeak-adapt](skills/shotspeak-adapt/SKILL.md) | Rewrite a shot for a specific model, version and reference mode |
| [shotspeak-translate](skills/shotspeak-translate/SKILL.md) | Translate casual notes into observable action, framing and sound |
| [shotspeak-story](skills/shotspeak-story/SKILL.md) | Find a choice that changes the meaning of the scene |
| [shotspeak-visual](skills/shotspeak-visual/SKILL.md) | Separate reference roles and design reachable keyframes |
| [shotspeak-motion](skills/shotspeak-motion/SKILL.md) | Choreograph movement, camera paths and sound cues |
| [shotspeak-continuity](skills/shotspeak-continuity/SKILL.md) | Match screen direction, gaze and prop ownership across cuts |
| [shotspeak-review](skills/shotspeak-review/SKILL.md) | Preserve what worked and test a targeted revision |

The director works on its own. Loading other skills depends on the host. The single-file edition contains every method. No API keys, code execution or dedicated model are required by these files.

## Let the creator judge

For standalone 45-second originals, ShotSpeak considers short-form distribution by default. A specific brief, art direction or format takes priority. For originals under three minutes, choose vivid moments and let viewers imagine the gaps. At three minutes or longer, consider a complete story if it suits the brief. Use the runtime of the finished piece even when generating it in short parts. When you ask to judge the work, you get unlabeled alternatives with neutral IDs. Keep your verdict separate from observed audience behavior. [See the example and nine research projects](docs/audience.md).

For a scored review, request the [short-film rubric](docs/audience.md). It gives visual tension 25 points, aesthetic distinctiveness 20, potential to stop, replay and share 40, pacing and duration 10, and emotional payoff 5. Production risk is a separate note. Ask for a blind read to keep AI scores and rankings apart from your own ballot.

## Revising a shot

“Ease off the sail a little. Keep the boat fast.” Write the change where it belongs. “The sail holds a shallow curve, its edge fluttering. The camera races alongside the boat at water level as ripples streak past.” Combine repeated notes within each prompt. Preserve verbatim dialogue and the details needed to generate each clip independently. [See worked examples and sources](docs/positive.md).

## What sets it apart

ShotSpeak focuses on short scenes and small repairs. It starts from the last usable frame of the actual clip, tracks who holds each prop, and separates observed defects from proposed fixes. For broader screenplay development see [screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills). For episodic adaptation see [drama-skills](https://github.com/zenstory-ai/drama-skills).

Explore [a 15-second scene](docs/handbook.md), [a 45-second story in three parts](docs/field-notes.md), [the interview and SVG plans](docs/preproduction.md), [model-specific rewrites](docs/models.md), [eight lessons from revisions](docs/lessons.md), or [sixty-one practice prompts](docs/checks.md). These examples are written in Chinese.

Yibo · ShotSpeak 0.13.0 · AI-generated Water Margin shorts and bus stop illustration
