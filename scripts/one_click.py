#!/usr/bin/env python3
"""Generate an eight-beat hand-drawn story project from a topic."""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
from pathlib import Path

import requests


BEATS = [
    ("建立問題", "在日常地點建立一個具體的小困難，主角和受影響者同時出現。"),
    ("展示反應", "展示受影響者的反應，讓障礙透過環境和道具變得清楚。"),
    ("出現線索", "用一個道具特寫或小動作出現有用線索。"),
    ("決定幫助", "主角看見問題並做出幫助的決定，動作和表情要可見。"),
    ("幫助發生", "展示幫助正在被使用，環境或物體狀態隨之發生變化。"),
    ("善意延續", "主角回來、繼續行動或把得到的幫助傳給別人。"),
    ("善意擴散", "至少加入一位回應者，讓善意擴散成為畫面中的行動。"),
    ("具體結果", "用寬景展示事情已經變好，結尾留下一個克制的情緒結果。"),
]


def fail(message: str) -> None:
    raise SystemExit(f"one-click failed: {message}")


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"config not found: {path}")
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {path}: {exc}")
    raise AssertionError


def endpoint(base_url: str, path: str) -> str:
    return f"{base_url.rstrip('/')}/{path.lstrip('/')}"


def api_key(config: dict) -> str:
    env_name = str(config.get("api_key_env", "IMAGE_API_KEY"))
    value = os.environ.get(env_name, "")
    if not value:
        fail(f"environment variable {env_name} is not set")
    return value


def strip_json_fence(text: str) -> str:
    fence = chr(96) * 3
    lines = text.strip().splitlines()
    if lines and lines[0].strip().startswith(fence):
        lines = lines[1:]
    if lines and lines[-1].strip().startswith(fence):
        lines = lines[:-1]
    return "\n".join(lines).strip()


def fallback_scenes(topic: str) -> list[dict]:
    subject = topic.strip() or "一個普通的善意瞬間"
    captions = [
        f"關於{subject}，一件小事開始了。",
        "有人遇到了一個沒人注意的困難。",
        "一個不起眼的細節給出了線索。",
        "主角決定伸手幫一把。",
        "幫助終於真正發生了。",
        "溫暖沒有停在一個人身上。",
        "旁邊的人也加入了進來。",
        "一件小事，讓這裡變得不一樣。",
    ]
    return [
        {
            "id": f"scene-{index:02d}",
            "duration": 5,
            "caption_lines": [caption],
            "visual_prompt": f"{beat} 故事主題是「{subject}」。{action}",
        }
        for index, ((beat, action), caption) in enumerate(zip(BEATS, captions), 1)
    ]


def generate_story(topic: str, story_config: dict, style_prompt: str) -> list[dict]:
    base_url = str(story_config.get("base_url", "")).strip()
    model = str(story_config.get("model", "")).strip()
    if not base_url or not model:
        return fallback_scenes(topic)

    key = api_key(story_config)
    prompt = (
        "請為一個直式手繪暖心短影片生成嚴格 JSON，不要 Markdown。"
        f"主題：{topic}。需要 8 幕，每幕包含 id、duration、caption_lines、visual_prompt。"
        "duration 必須都是 5；caption_lines 是 0-3 條、每條不超過 18 個中文字元；"
        "visual_prompt 要寫清人物、地點、動作、道具、景別和兩個以內背景錨點。"
        "劇情必須有具體因果，至少三幕出現多人或環境變化，結尾要展示可見結果。"
        "每幕都必須是不同構圖。只輸出 {\"scenes\":[...]}。"
        f"固定畫風要求：{style_prompt}"
    )
    response = requests.post(
        endpoint(base_url, "/chat/completions"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
        },
        timeout=180,
    )
    response.raise_for_status()
    payload = response.json()
    content = payload["choices"][0]["message"]["content"]
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    parsed = json.loads(strip_json_fence(str(content)))
    scenes = parsed.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != 8:
        fail("story model must return exactly 8 scenes")
    return scenes


def image_request(image_config: dict, prompt: str, output_path: Path) -> None:
    base_url = str(image_config.get("base_url", "")).strip()
    if not base_url:
        fail("image.base_url is empty")
    key = api_key(image_config)
    model = str(image_config.get("model", "")).strip()
    size = str(image_config.get("size", "1024x1024"))
    references = [Path(item) for item in image_config.get("reference_images", [])]
    headers = {"Authorization": f"Bearer {key}"}

    if references:
        files = []
        for path in references:
            if not path.is_file():
                fail(f"reference image not found: {path}")
            files.append(("image", (path.name, path.open("rb"), "image/png")))
        try:
            response = requests.post(
                endpoint(base_url, "/images/edits"),
                headers=headers,
                data={"model": model, "prompt": prompt, "size": size},
                files=files,
                timeout=300,
            )
        finally:
            for _, (_, handle, _) in files:
                handle.close()
    else:
        response = requests.post(
            endpoint(base_url, "/images/generations"),
            headers={**headers, "Content-Type": "application/json"},
            json={"model": model, "prompt": prompt, "size": size, "n": 1},
            timeout=300,
        )
    response.raise_for_status()
    data = response.json().get("data", [])
    if not data:
        fail("image provider returned no image data")
    item = data[0]
    if item.get("b64_json"):
        output_path.write_bytes(base64.b64decode(item["b64_json"]))
        return
    if item.get("url"):
        image_response = requests.get(item["url"], timeout=300)
        image_response.raise_for_status()
        output_path.write_bytes(image_response.content)
        return
    fail("image response has neither b64_json nor url")


def normalize_scene(scene: dict, index: int, topic: str) -> dict:
    caption_lines = scene.get("caption_lines", [])
    if not isinstance(caption_lines, list):
        caption_lines = [str(caption_lines)]
    caption_lines = [str(line)[:18] for line in caption_lines[:3]]
    visual_prompt = str(scene.get("visual_prompt", f"圍繞{topic}展開第{index}幕善意故事。"))
    return {
        "id": f"scene-{index:02d}",
        "duration": 5,
        "caption_lines": caption_lines,
        "line_image": f"assets/images/scene-{index:02d}-line.png",
        "color_image": f"assets/images/scene-{index:02d}-color.png",
        "visual_prompt": visual_prompt,
        "crop": {"scale": 1, "x": 0, "y": 0},
    }


def write_story(path: Path, scenes: list[dict], bgm: str) -> None:
    path.write_text(
        json.dumps(
            {
                "composition_id": "good-deed-story",
                "title": "手繪暖心故事",
                "width": 720,
                "height": 960,
                "fps": 30,
                "duration": 40,
                "captions_enabled": True,
                "caption_font_size": 30,
                "bgm": bgm,
                "bgm_volume": 0.38,
                "scenes": scenes,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", required=True, help="故事主題")
    parser.add_argument("--config", type=Path, required=True, help="本機模型設定 JSON")
    parser.add_argument("--output", type=Path, default=Path("runs/story"), help="輸出目錄")
    parser.add_argument("--dry-run", action="store_true", help="只生成故事設定和提示詞，不呼叫模型")
    parser.add_argument("--render", action="store_true", help="完成後呼叫 HyperFrames 渲染 MP4")
    args = parser.parse_args()

    config = load_json(args.config)
    output = args.output.resolve()
    image_config = config.get("image", {})
    story_config = config.get("story", {})
    style_path = Path(config.get("style_prompt_file", "templates/style-prompt.txt"))
    style_prompt = style_path.read_text(encoding="utf-8")
    raw_scenes = generate_story(args.topic, story_config, style_prompt)
    scenes = [normalize_scene(scene, index, args.topic) for index, scene in enumerate(raw_scenes, 1)]
    hyperframes = output / "hyperframes"
    hyperframes.mkdir(parents=True, exist_ok=True)
    write_story(output / "story.json", scenes, str(config.get("bgm", "")))

    for scene in scenes:
        prompt = style_prompt + "\n\n" + scene["visual_prompt"]
        prompt_path = output / f"{scene['id']}-prompt.txt"
        prompt_path.parent.mkdir(parents=True, exist_ok=True)
        prompt_path.write_text(prompt, encoding="utf-8")
        color_path = hyperframes / scene["color_image"]
        line_path = hyperframes / scene["line_image"]
        color_path.parent.mkdir(parents=True, exist_ok=True)
        if not args.dry_run:
            image_request(image_config, prompt, color_path)
            subprocess.run(
                [sys.executable, str(Path(__file__).with_name("make_lineart.py")), str(color_path), str(line_path)],
                check=True,
            )

    builder = Path(__file__).with_name("build_story.py")
    subprocess.run([sys.executable, str(builder), str(output / "story.json"), str(hyperframes / "index.html")], check=True)
    print(f"created {output}")
    if args.render:
        subprocess.run(
            [
                "npx",
                "hyperframes",
                "render",
                str(hyperframes / "index.html"),
                "--output",
                str(output / "story.mp4"),
                "--workers",
                "1",
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
