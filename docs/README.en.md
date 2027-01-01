# ShotSpeak creator’s guide

[Home](../README.en.md)　·　[Plan a scene](#plan-a-scene)　·　[Revise a shot](#revise-a-shot)　·　[Install](#install-in-a-project)　·　[中文](README.md)

Start with the [five-second exercise](../README.en.md#start-in-a-chat). If you already have a first frame or a rough cut, share it with an assistant that can view it and tell it what you want to keep. The full manual and most linked examples are in Chinese. You can ask for the response in English.

## A flower and a raised eyebrow

These two *Water Margin* shorts reveal character at opposite ends of a fight. Yan Qing gets his moment **after the throw**. Zhang Shun gets his **before the first punch**. Try these exercises based on the finished films.

### [Yan Qing in the Ring ↗](https://www.douyin.com/video/7724646028121087066)

Stay wide enough to see both wrestlers’ feet during the throw. Once the match is over, a hand and a flower can carry the scene.

> Give Yan Qing five seconds after the throw. As Ren Yuan hits the boards, Yan Qing steadies himself. Wait for the boards to settle before cutting in. Yan Qing straightens the flower in his hair. A petal trembles as his fingers fall away. Keep the crowd cheering offscreen.

Try cutting away to the crowd half a second earlier. Which version leaves a stronger impression of Yan Qing?

### [Zhang Shun Takes Li Kui Underwater ↗](https://www.douyin.com/video/7725318778208722633)

Watch for the raised eyebrow before the plunge. Follow the direction of Li Kui’s punch to keep the action clear across the waterline.

> Plan three shots. On deck, Li Kui closes in from screen left. On the right, Zhang Shun meets his gaze and raises an eyebrow. Follow them into the river at water level until spray fills the frame. Cut underwater. A fist still coming from the left skims Zhang Shun’s face, trailing bubbles. Muffle the shouts from the bank the instant we go under.

Pause on the first clear frame underwater. Can you tell who’s throwing the punch and who’s slipping past it?

## Plan a scene

![AI concept art of a girl in a red jacket chasing a bus in the rain](../assets/rain.webp)

> She runs for the bus. It pulls away. She smiles.

Keep the camera at the stop. Watch what happens to the hand she raised to flag down the bus.

- **0–4 seconds.** Track right as she runs and raises her hand. Her shoes slap the wet pavement.
- **4–9 seconds.** The bus leaves the frame. She slows to a stop, hand still in the air. The engine fades and we hear rain on the shelter roof.
- **9–15 seconds.** Cut to her profile. She brushes her wet hair back with that same hand. Still out of breath, she looks down and smiles.

[Another version](handbook.md) adds a boy in yellow boots. Follow [where they stand](blocking.svg) and [the rhythm of three splashes](tension.svg) before deciding whether to keep him.

### Before you shoot

- **You only have one scene in mind.** [Talk through the choices](preproduction.md) or [compare three treatments of the same frame](exploration.md).
- **You have a reference image.** Say whether it must be the first frame or just a guide to color and texture. [Compare prompts for different tools](models.md).
- **You need to choose what to linger on.** Look at [timing in three shorts](directing.md). To compare drafts, [read them blind before seeing a score](audience.md).
- **You’re generating several clips.** See [a 45-second story in three parts](field-notes.md#试拍最后一球) and [how to keep the look and movement consistent](lessons.md).

## Revise a shot

Name what to keep first. “Keep the boat fast and the camera at water level. Ease off the sail a little.”

> The camera races alongside the boat at water level as ripples streak past. The sail holds a shallow curve, its edge fluttering.

- **The staging feels off.** Check [when the child can see the glove](logic.md) or [four shots that needed another take](field-notes.md).
- **One fix broke something else.** [Separate the sail, boat speed and camera movement](positive.md). See [why a bigger splash made the boy’s gesture harder to read](harness.md).
- **You’re ready to deliver.** [Check the prompt text](delivery.md) or [find a black frame and freeze in a six-second clip](../examples/review/README.md). The offline example uses Python and FFmpeg. You decide which frames to keep.
- **You’re switching chats.** Save a [handoff card](handoff.md), the approved images and your latest shot list. Longer projects can use [project templates](../templates) and a [revision log](../templates/LESSONS.md).

## Install in a project

For a single conversation, attach [ShotSpeak.md](../ShotSpeak.md). To reuse the skills in Codex, Claude Code, Cursor, Antigravity or OpenCode, open the target project and send your assistant this request.

```text
Install and verify ShotSpeak in this project.
https://github.com/zyb0618/FarmerCue/blob/main/INSTALL.md
```

The installer writes only to the selected project. A result of `9/9` confirms the files are present. Check your tool’s skill list to confirm it loaded them. If the link won’t open, point your assistant to a local copy of [INSTALL.md](../INSTALL.md). Keep access tokens out of chat.

<details>
<summary>Manual installation and verification</summary>

Use Python 3.9 or later. For Codex, run these commands from the target project, replacing the example path with the location of your local copy. The installer skips identical files and stops on conflicts. The second command only checks the files.

```sh
python3 "/path/to/FarmerCue/install.py" --agent codex
python3 "/path/to/FarmerCue/install.py" --agent codex --check
```

[Installer source](../install.py) · [Directories for other tools](../INSTALL.md)

</details>

<details>
<summary>Choose a skill for a specific task</summary>

Start with the [director](../skills/shotspeak/SKILL.md) if you’re unsure. The single-file guide includes all nine methods. You can also pick a [specialist](../skills) for a narrower task.

| Skill | Try asking |
| --- | --- |
| [Research](../skills/shotspeak-research/SKILL.md) | Compare three similar scenes. Where does the action tend to break down? |
| [Story](../skills/shotspeak-story/SKILL.md) | They make up too easily. Can we delay it a beat? |
| [Direction](../skills/shotspeak-translate/SKILL.md) | Make him intimidating without raising his voice. |
| [Visuals](../skills/shotspeak-visual/SKILL.md) | Use the first image for character design and the second for color. |
| [Motion](../skills/shotspeak-motion/SKILL.md) | Give the bird’s takeoff a sense of weight. |
| [Continuity](../skills/shotspeak-continuity/SKILL.md) | Who catches the ball after the cut? |
| [Model adaptation](../skills/shotspeak-adapt/SKILL.md) | Adapt this prompt for a tool that takes only a first frame. |
| [Review](../skills/shotspeak-review/SKILL.md) | Fix the sudden fade at the end. Keep the movement. |

</details>

---

[Practice prompts](checks.md) · [Conversation tests](field-test.md) · [References](reference.md) · [Credits and licenses](../SOURCES.md)
