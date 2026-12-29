"""Command line entry point for channel-forge.

  plan      channel brief -> episode beat sheet
  research  channel link / @handle -> channel.json + channel-report.md
  analyze   subtitle file -> transcript analysis
  outline   topic -> episode outline with a prompt per beat
  script    outline -> written script (needs LLM_BASE_URL / LLM_MODEL / LLM_API_KEY)
  captions  script text file -> timed .srt
  brand     name + tagline -> icon, banner, thumbnail, channel description
  kit       all of the above in one run
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from . import state as state_mod
from .analyze import channel_report, hook_text, transcript_report
from .assemble import AssembleError
from .assemble import render as render_assembly
from .assemble import run as run_assembly
from .assets import make_brand_kit
from .brief import BriefError, load_brief
from .captions import caption_file
from .feasibility import assess, guess_minutes
from .feasibility import render_report as render_feasibility
from .ingest import IngestError, ingest, probe, render_result
from .inspect import InspectError, model_reads, read_video
from .inspect import render as render_video
from .interview import build_questions, render_json, render_questions
from .plan import build_plan, render_plan
from .research import ResearchError, fetch_channel, fetch_video, save_channel
from .transcript import TranscriptError, load_transcript
from .vision import (
    IMAGE_SUFFIXES,
    Shot,
    contact_sheet,
    fetch_thumbnail,
    local_metrics,
    render_prompts,
    render_report,
    vision_prompt,
)
from .writer import (
    LLMError,
    build_outline,
    complete_with_image,
    llm_configured,
    render_outline,
    vision_configured,
    write_script,
)


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _plan(args: argparse.Namespace) -> int:
    try:
        brief = load_brief(args.channel)
    except BriefError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    output = render_plan(brief, build_plan(brief))
    if args.out:
        print(f"wrote {_write(Path(args.out), output)}")
    else:
        print(output)
    return 0


def _research(args: argparse.Namespace) -> int:
    try:
        channel = fetch_channel(args.channel, limit=args.limit)
    except ResearchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    outdir = Path(args.out)
    print(f"wrote {save_channel(channel, outdir / 'channel.json')}")
    print(f"wrote {_write(outdir / 'channel-report.md', channel_report(channel))}")
    return 0


def _analyze(args: argparse.Namespace) -> int:
    try:
        cues = load_transcript(args.transcript)
    except TranscriptError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    title = args.title or Path(args.transcript).stem
    report = transcript_report(cues, title=title)
    if args.out:
        print(f"wrote {_write(Path(args.out), report)}")
    else:
        print(report)
    return 0


def _outline(args: argparse.Namespace) -> int:
    outline = build_outline(args.topic, target_minutes=args.minutes, audience=args.audience)
    text = render_outline(outline)
    if args.out:
        print(f"wrote {_write(Path(args.out), text)}")
    else:
        print(text)
    return 0


def _script(args: argparse.Namespace) -> int:
    outline = build_outline(args.topic, target_minutes=args.minutes, audience=args.audience)
    if not llm_configured():
        print(
            "error: no model configured. Set LLM_BASE_URL, LLM_MODEL and LLM_API_KEY, "
            "or run `outline` and use the per-beat prompts yourself.",
            file=sys.stderr,
        )
        return 2
    try:
        text = write_script(outline)
    except LLMError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.out:
        print(f"wrote {_write(Path(args.out), text)}")
    else:
        print(text)
    return 0


def _captions(args: argparse.Namespace) -> int:
    try:
        print(f"wrote {caption_file(args.script, args.out, words_per_minute=args.wpm)}")
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


def _brand(args: argparse.Namespace) -> int:
    made = make_brand_kit(
        args.out,
        name=args.name,
        tagline=args.tagline,
        headline=args.headline,
        kicker=args.kicker,
        keywords=[item.strip() for item in (args.keywords or "").split(",") if item.strip()],
    )
    for path in made:
        print(f"wrote {path}")
    return 0


def _kit(args: argparse.Namespace) -> int:
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    try:
        channel = fetch_channel(args.channel, limit=args.limit)
    except ResearchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    made: list[Path] = [
        save_channel(channel, outdir / "channel.json"),
        _write(outdir / "channel-report.md", channel_report(channel)),
    ]

    notes = []
    if channel.videos:
        top = max(channel.videos, key=lambda video: video.views)
        notes.append(f"Top video: {top.title} ({top.views:,} views, {top.minutes} min)")
        notes.append(f"Channel average length: {channel.average_minutes} min - stay near it")

    cues = None
    if args.transcript:
        try:
            cues = load_transcript(args.transcript)
        except TranscriptError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        made.append(
            _write(
                outdir / "transcript-analysis.md",
                transcript_report(cues, title=Path(args.transcript).stem, channel=channel),
            )
        )
        notes.append(f"Reference hook: {hook_text(cues)[:140]}")

    topic = args.topic or f"{channel.title}: our take"
    outline = build_outline(
        topic, target_minutes=args.minutes, audience=args.audience, research_notes=notes
    )
    made.append(_write(outdir / "episode-outline.md", render_outline(outline)))

    if cues is not None:
        reference = " ".join(cue.text for cue in cues)
        made.append(_write(outdir / "reference-transcript.txt", reference + "\n"))

    vision_shots: list[Shot] = []
    for video in sorted(channel.videos, key=lambda item: item.views, reverse=True)[: args.thumbnails]:
        path = fetch_thumbnail(video.id, outdir / "thumbnails")
        if path is None:
            continue
        vision_shots.append(Shot(label=video.title, path=path, metrics=local_metrics(path)))
    if vision_shots:
        used_model = _read_shots(vision_shots, "thumbnail")
        made.append(
            contact_sheet(
                [shot.path for shot in vision_shots],
                outdir / "contact-sheet.jpg",
                [str(index) for index in range(1, len(vision_shots) + 1)],
            )
        )
        made.append(
            _write(
                outdir / "vision-report.md",
                render_report(
                    vision_shots, kind="thumbnail", channel_title=channel.title, model_used=used_model
                ),
            )
        )
        made.append(_write(outdir / "vision-prompts.md", render_prompts(vision_shots)))

    made += make_brand_kit(
        outdir / "brand",
        name=channel.title,
        tagline=args.tagline or (channel.description.split(".")[0] if channel.description else ""),
        headline=topic,
        kicker=args.kicker or "explained",
        keywords=channel.keywords,
    )

    manifest = ["# Kit — what is in this folder", ""]
    manifest += [f"- `{path.relative_to(outdir)}`" for path in made]
    manifest += ["", f"Generated by channel-forge {__version__} from {channel.source}.", ""]
    _write(outdir / "MANIFEST.md", "\n".join(manifest))

    for path in made:
        print(f"wrote {path}")
    print(f"\n{len(made)} files in {outdir}")
    return 0


def _ingest(args: argparse.Namespace) -> int:
    try:
        if args.probe:
            info = probe(args.url)
            print(json.dumps(info, indent=2, ensure_ascii=False))
            return 0
        result = ingest(args.url, args.out, rights=args.rights, note=args.note, want_subs=not args.no_subs)
    except IngestError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(render_result(result))
    return 0


def _inspect(args: argparse.Namespace) -> int:
    try:
        read = read_video(args.video, args.out, every=args.every, width=args.width, limit=args.limit)
    except InspectError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    used = False if args.no_model else model_reads(read)
    report = render_video(read, model_used=used)
    target = _write(Path(args.out) / "video-read.md", report)
    print(report)
    print(f"wrote {target}", file=sys.stderr)
    return 0


def _state_init(args: argparse.Namespace) -> int:
    project = state_mod.new_project(
        channel_link=args.channel or "",
        video_link=args.video or "",
        topic=args.topic or "",
        language=args.language,
        minutes=args.minutes,
        on_camera=args.on_camera or "",
        footage=args.footage or "",
    )
    for key in [item.strip() for item in (args.have or "").split(",") if item.strip()]:
        project.mark(key, "have")
    print(f"wrote {state_mod.save(project, args.file)}")
    print(state_mod.next_step(project))
    return 0


def _state_show(args: argparse.Namespace) -> int:
    try:
        project = state_mod.load(args.file)
    except state_mod.StateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(state_mod.render(project))
    return 0


def _state_mark(args: argparse.Namespace) -> int:
    try:
        project = state_mod.load(args.file)
        project.mark(args.item, args.status)
    except state_mod.StateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"wrote {state_mod.save(project, args.file)}")
    print(state_mod.next_step(project))
    return 0


def _state_next(args: argparse.Namespace) -> int:
    try:
        project = state_mod.load(args.file)
    except state_mod.StateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(state_mod.next_step(project))
    return 0


def _assemble(args: argparse.Namespace) -> int:
    try:
        command, target = render_assembly(
            args.images,
            args.out,
            audio=args.audio,
            subtitles=args.srt,
            audio_seconds=args.audio_seconds,
        )
    except AssembleError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    print(" ".join(command))
    if args.run:
        try:
            run_assembly(command, cwd=target.parent)
        except AssembleError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"wrote {target}")
    return 0


def _interview(args: argparse.Namespace) -> int:
    questions = build_questions(
        topic=args.topic,
        audience=args.audience,
        minutes=args.minutes,
        language=args.language,
        on_camera=args.on_camera,
        footage=args.footage,
        transcript=args.transcript,
        cadence=args.cadence,
    )
    text = render_json(questions, link=args.link or "") if args.json else render_questions(
        questions, link=args.link or "", channel=args.channel or ""
    )
    if args.out:
        print(f"wrote {_write(Path(args.out), text)}")
    else:
        print(text)
    return 0


def _feasibility(args: argparse.Namespace) -> int:
    cues = None
    if args.transcript:
        try:
            cues = load_transcript(args.transcript)
        except TranscriptError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

    link = args.video or args.channel or ""
    try:
        if args.video:
            video = fetch_video(args.video)
            channel = None
            subject = video.title
        else:
            channel = fetch_channel(args.channel, limit=args.limit)
            top = max(channel.videos, key=lambda item: item.views) if channel.videos else None
            video = top
            subject = f"{channel.title} — {top.title}" if top else channel.title
    except ResearchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    assessment = assess(
        subject, guess_minutes(cues, video), cues=cues, channel=channel, video=video
    )
    report = render_feasibility(assessment, link=link)
    target = Path(args.out) / "feasibility-report.md"
    _write(target, report)
    print(report)
    print(f"wrote {target}", file=sys.stderr)
    return 0


def _collect_shots(args: argparse.Namespace) -> tuple[list[Shot], str, str]:
    """Thumbnails from a channel, or frames from a folder. Returns shots, kind, channel title."""
    if args.frames:
        folder = Path(args.frames)
        if not folder.is_dir():
            raise ResearchError(f"frames folder not found: {folder}")
        files = sorted(p for p in folder.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)
        if not files:
            raise ResearchError(f"no images in {folder}")
        shots = [
            Shot(label=f"frame {index} — {path.name}", path=path, metrics=local_metrics(path))
            for index, path in enumerate(files, start=1)
        ]
        return shots, "frame", ""

    channel = fetch_channel(args.channel, limit=args.limit)
    videos = sorted(channel.videos, key=lambda video: video.views, reverse=True)[: args.limit]
    if not videos:
        raise ResearchError("this channel snapshot has no videos to look at")
    shots: list[Shot] = []
    for video in videos:
        path = fetch_thumbnail(video.id, Path(args.out) / "thumbnails")
        if path is None:
            print(f"skipped: no thumbnail for {video.title}", file=sys.stderr)
            continue
        shots.append(Shot(label=video.title, path=path, metrics=local_metrics(path)))
    if not shots:
        raise ResearchError("no thumbnails could be fetched")
    return shots, "thumbnail", channel.title


def _read_shots(shots: list[Shot], kind: str) -> bool:
    """Fill in the model's reading for each image, when a vision model is configured."""
    if not vision_configured():
        return False
    for shot in shots:
        try:
            shot.read = complete_with_image(vision_prompt(kind), shot.path)
        except LLMError as exc:
            print(f"warning: {exc}", file=sys.stderr)
            return False
    return True


def _vision(args: argparse.Namespace) -> int:
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    try:
        shots, kind, channel_title = _collect_shots(args)
    except ResearchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    used_model = False if args.no_model else _read_shots(shots, kind)
    sheet = contact_sheet(
        [shot.path for shot in shots],
        outdir / "contact-sheet.jpg",
        [str(index) for index in range(1, len(shots) + 1)],
    )
    report = _write(
        outdir / "vision-report.md",
        render_report(shots, kind=kind, channel_title=channel_title, model_used=used_model),
    )
    prompts = _write(outdir / "vision-prompts.md", render_prompts(shots, kind=kind))
    print(f"wrote {sheet}")
    print(f"wrote {report}")
    print(f"wrote {prompts}")
    print(f"{len(shots)} images · vision model: {'yes' if used_model else 'not configured'}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="channel-forge", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", action="version", version=f"channel-forge {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    plan = sub.add_parser("plan", help="brief -> episode beat sheet")
    plan.add_argument("--channel", required=True, help="path to a channel brief YAML")
    plan.add_argument("--out", help="write the plan here instead of stdout")
    plan.set_defaults(func=_plan)

    research = sub.add_parser("research", help="channel link -> channel.json + report")
    research.add_argument("--channel", required=True, help="URL, @handle, UC... id or fixture path")
    research.add_argument("--out", default="outputs/research", help="output folder")
    research.add_argument("--limit", type=int, default=20, help="videos to fetch")
    research.set_defaults(func=_research)

    analyze = sub.add_parser("analyze", help="subtitle file -> analysis")
    analyze.add_argument("--transcript", required=True, help=".srt, .vtt or .json")
    analyze.add_argument("--title", help="episode title for the report")
    analyze.add_argument("--out", help="write the report here instead of stdout")
    analyze.set_defaults(func=_analyze)

    outline = sub.add_parser("outline", help="topic -> episode outline + prompts")
    outline.add_argument("--topic", required=True)
    outline.add_argument("--minutes", type=int, default=8)
    outline.add_argument("--audience", default="curious adults")
    outline.add_argument("--out")
    outline.set_defaults(func=_outline)

    script = sub.add_parser("script", help="write the script through the model endpoint")
    script.add_argument("--topic", required=True)
    script.add_argument("--minutes", type=int, default=8)
    script.add_argument("--audience", default="curious adults")
    script.add_argument("--out")
    script.set_defaults(func=_script)

    captions = sub.add_parser("captions", help="script text -> timed .srt")
    captions.add_argument("--script", required=True, help="plain text script")
    captions.add_argument("--out", required=True, help="where to write the .srt")
    captions.add_argument("--wpm", type=int, default=150, help="speaking rate")
    captions.set_defaults(func=_captions)

    brand = sub.add_parser("brand", help="icon, banner, thumbnail, description")
    brand.add_argument("--name", required=True)
    brand.add_argument("--tagline", default="")
    brand.add_argument("--headline", default="", help="thumbnail headline")
    brand.add_argument("--kicker", default="", help="small label on the thumbnail")
    brand.add_argument("--keywords", default="", help="comma separated topics")
    brand.add_argument("--out", default="outputs/brand", help="output folder")
    brand.set_defaults(func=_brand)

    kit = sub.add_parser("kit", help="research + analysis + outline + brand in one run")
    kit.add_argument("--channel", required=True, help="URL, @handle, UC... id or fixture path")
    kit.add_argument("--transcript", help="reference episode .srt/.vtt/.json")
    kit.add_argument("--topic", help="episode topic (defaults to the channel name)")
    kit.add_argument("--minutes", type=int, default=8)
    kit.add_argument("--audience", default="curious adults")
    kit.add_argument("--tagline", default="")
    kit.add_argument("--kicker", default="")
    kit.add_argument("--limit", type=int, default=20)
    kit.add_argument("--thumbnails", type=int, default=6, help="thumbnails to read")
    kit.add_argument("--out", default="outputs/kit")
    kit.set_defaults(func=_kit)

    ingest = sub.add_parser("ingest", help="bring one video in, with a rights record")
    ingest.add_argument("--url", required=True)
    ingest.add_argument("--rights", required=True,
                        choices=("own", "licensed", "creative-commons", "public-domain", "permission"))
    ingest.add_argument("--note", default="", help="where the permission comes from")
    ingest.add_argument("--out", default="media")
    ingest.add_argument("--no-subs", action="store_true")
    ingest.add_argument("--probe", action="store_true", help="metadata only, download nothing")
    ingest.set_defaults(func=_ingest)

    inspect = sub.add_parser("inspect", help="read a local video: frames, colour, vision")
    inspect.add_argument("--video", required=True)
    inspect.add_argument("--out", default="outputs/inspect")
    inspect.add_argument("--every", type=float, default=5.0, help="seconds between frames")
    inspect.add_argument("--width", type=int, default=1280)
    inspect.add_argument("--limit", type=int, default=60)
    inspect.add_argument("--no-model", action="store_true")
    inspect.set_defaults(func=_inspect)

    state = sub.add_parser("state", help="track what exists so nothing is remade")
    state_sub = state.add_subparsers(dest="state_command", required=True)

    state_init = state_sub.add_parser("init", help="start a project file")
    state_init.add_argument("--file", default="project/state.json")
    state_init.add_argument("--channel")
    state_init.add_argument("--video")
    state_init.add_argument("--topic")
    state_init.add_argument("--language", default="en-IN")
    state_init.add_argument("--minutes", type=int, default=8)
    state_init.add_argument("--on-camera", dest="on_camera")
    state_init.add_argument("--footage")
    state_init.add_argument("--have", help="comma separated items the user already has")
    state_init.set_defaults(func=_state_init)

    state_show = state_sub.add_parser("show", help="print the checklist")
    state_show.add_argument("--file", default="project/state.json")
    state_show.set_defaults(func=_state_show)

    state_mark = state_sub.add_parser("mark", help="record that something exists")
    state_mark.add_argument("--file", default="project/state.json")
    state_mark.add_argument("--item", required=True)
    state_mark.add_argument("--status", default="have", choices=state_mod.STATUSES)
    state_mark.set_defaults(func=_state_mark)

    state_next = state_sub.add_parser("next", help="the one thing to do next")
    state_next.add_argument("--file", default="project/state.json")
    state_next.set_defaults(func=_state_next)

    assemble = sub.add_parser("assemble", help="build the ffmpeg edit from stills + voiceover")
    assemble.add_argument("--images", required=True, help="folder of stills, in order")
    assemble.add_argument("--out", required=True, help="output .mp4")
    assemble.add_argument("--audio", help="voiceover file")
    assemble.add_argument("--srt", help="captions to burn in")
    assemble.add_argument("--audio-seconds", dest="audio_seconds", type=float,
                          help="voiceover length, when ffprobe is not available")
    assemble.add_argument("--run", action="store_true", help="run it now (needs ffmpeg)")
    assemble.set_defaults(func=_assemble)

    interview = sub.add_parser("interview", help="the questions to ask before building")
    interview.add_argument("--link", help="the channel or video link being analysed")
    interview.add_argument("--channel", help="channel name, for the header")
    interview.add_argument("--topic")
    interview.add_argument("--audience")
    interview.add_argument("--minutes", type=int)
    interview.add_argument("--language")
    interview.add_argument("--on-camera", dest="on_camera")
    interview.add_argument("--footage")
    interview.add_argument("--transcript")
    interview.add_argument("--cadence")
    interview.add_argument("--json", action="store_true", help="machine-readable output")
    interview.add_argument("--out")
    interview.set_defaults(func=_interview)

    feasibility = sub.add_parser(
        "feasibility", help="can this video be made with AI, and how much of it"
    )
    source = feasibility.add_mutually_exclusive_group(required=True)
    source.add_argument("--video", help="video URL or id")
    source.add_argument("--channel", help="channel URL, @handle, id or fixture path")
    feasibility.add_argument("--transcript", help="its subtitle file, for a real read")
    feasibility.add_argument("--limit", type=int, default=20)
    feasibility.add_argument("--out", default="outputs/feasibility")
    feasibility.set_defaults(func=_feasibility)

    vision = sub.add_parser("vision", help="read thumbnails or frames with a vision model")
    vision.add_argument("--channel", help="channel URL, @handle, id or fixture path")
    vision.add_argument("--frames", help="folder of frames you own, instead of a channel")
    vision.add_argument("--limit", type=int, default=6, help="how many videos to look at")
    vision.add_argument("--out", default="outputs/vision")
    vision.add_argument("--no-model", action="store_true", help="metrics only, no vision model")
    vision.set_defaults(func=_vision)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
