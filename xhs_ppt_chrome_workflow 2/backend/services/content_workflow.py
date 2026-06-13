from __future__ import annotations

import json
import re
import textwrap
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont


CARD_SIZE = (1080, 1440)
MARGIN = 92
ACCENT = (235, 52, 72)
INK = (26, 28, 34)
MUTED = (92, 96, 108)
PAPER = (250, 250, 247)
LINE = (226, 226, 221)


@dataclass
class WorkflowRequest:
    topic: str
    audience: str
    post_format: str = "carousel"
    goal: str = "提高收藏率并引导关注"


def find_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size, index=1 if bold else 0)
        except Exception:
            continue
    return ImageFont.load_default()


def wrap_cjk(text: str, chars: int) -> list[str]:
    lines: list[str] = []
    for raw in text.split("\n"):
        if not raw.strip():
            lines.append("")
            continue
        lines.extend(textwrap.wrap(raw.strip(), width=chars, break_long_words=True))
    return lines


def draw_multiline(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    lines: Iterable[str],
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int],
    spacing: int,
) -> int:
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        bbox = draw.textbbox((x, y), line or " ", font=font)
        y += bbox[3] - bbox[1] + spacing
    return y


def draw_slide_mockup(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int) -> None:
    draw.rounded_rectangle((x, y, x + w, y + h), radius=28, fill=(255, 255, 255), outline=LINE, width=3)
    draw.rectangle((x + 36, y + 42, x + w - 36, y + 70), fill=ACCENT)
    draw.rectangle((x + 36, y + 108, x + 420, y + 132), fill=(42, 45, 55))
    draw.rectangle((x + 36, y + 158, x + w - 160, y + 174), fill=(174, 178, 187))
    draw.rectangle((x + 36, y + 194, x + w - 250, y + 210), fill=(202, 205, 211))
    draw.rounded_rectangle((x + w - 250, y + 130, x + w - 50, y + h - 54), radius=20, fill=(244, 245, 247))
    draw.ellipse((x + w - 214, y + 168, x + w - 92, y + 290), fill=(229, 234, 242))


def draw_card(path: Path, kicker: str, title: str, body: list[str], index: int, total: int) -> None:
    image = Image.new("RGB", CARD_SIZE, PAPER)
    draw = ImageDraw.Draw(image)
    title_font = find_font(78, bold=True)
    body_font = find_font(42)
    small_font = find_font(30)
    label_font = find_font(34, bold=True)

    draw.rounded_rectangle((44, 44, 1036, 1396), radius=44, fill=(255, 255, 255), outline=LINE, width=2)
    draw.rounded_rectangle((MARGIN, MARGIN, MARGIN + 230, MARGIN + 56), radius=28, fill=ACCENT)
    draw.text((MARGIN + 30, MARGIN + 10), kicker, font=label_font, fill=(255, 255, 255))
    draw.text((902, 104), f"{index:02d}/{total:02d}", font=small_font, fill=MUTED)

    y = 210
    y = draw_multiline(draw, (MARGIN, y), wrap_cjk(title, 10), title_font, INK, 18)
    y += 34
    draw.line((MARGIN, y, 988, y), fill=LINE, width=3)
    y += 56
    draw_multiline(draw, (MARGIN, y), body, body_font, MUTED, 18)

    draw_slide_mockup(draw, MARGIN, 925, 896, 320)
    draw.text((MARGIN, 1298), "PPT审美急救 | 保存后直接套", font=small_font, fill=MUTED)
    image.save(path, "PNG", optimize=True)


def sanitize_slug(value: str) -> str:
    value = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", value.strip())
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "xhs-ppt-post"


def build_caption(topic: str, audience: str) -> tuple[str, str, list[str], list[dict[str, object]]]:
    title = f"{topic}，新手别再乱做了"
    hashtags = [
        "#PPT",
        "#PPT制作",
        "#PPT设计",
        "#职场汇报",
        "#汇报技巧",
        "#审美提升",
        "#办公技巧",
        "#打工人",
        "#PPT模板",
        "#小红书学习",
    ]
    caption = f"""很多 PPT 不是内容不行，而是页面一眼看过去太散。

如果你是{audience}，做「{topic}」时先按这 3 步来：

1. 先写一句话结论
页面不是资料堆叠，而是帮别人更快理解你的观点。

2. 只突出一个重点
标题、数字、关键词选一个做视觉中心，别让每个元素都抢戏。

3. 用统一的留白和颜色
字体少一点，颜色少一点，页面反而更贵。

这套方法适合汇报页、总结页、方案页。建议收藏，下次做 PPT 之前先看一眼。

后面会继续更新 PPT 改造案例，想看具体页面拆解可以关注。

{" ".join(hashtags)}"""
    cards = [
        {"kicker": "封面", "title": topic, "body": ["别再做成普通模板感", "3 步做出更清爽的高级感"]},
        {"kicker": "痛点", "title": "为什么页面显得乱？", "body": ["重点不突出", "留白太少", "层级太平"]},
        {"kicker": "方法 1", "title": "先定一句话结论", "body": ["让老板 3 秒看懂", "先写观点，再放材料"]},
        {"kicker": "方法 2", "title": "建立视觉层级", "body": ["大标题 + 小标签", "数字、关键词只强调一个"]},
        {"kicker": "方法 3", "title": "减少颜色数量", "body": ["只保留 1 个强调色", "字体和间距统一"]},
        {"kicker": "收尾", "title": "保存这套公式", "body": ["汇报页、总结页、方案页", "下次做 PPT 直接套"]},
    ]
    return title, caption, hashtags, cards


def create_workflow(request: WorkflowRequest, out_dir: Path) -> dict[str, object]:
    slug = sanitize_slug(request.topic)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    post_dir = out_dir / f"{stamp}-{slug}"
    images_dir = post_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    title, caption, hashtags, cards = build_caption(request.topic, request.audience)
    image_paths: list[str] = []
    image_urls: list[str] = []
    for index, card in enumerate(cards, 1):
        path = images_dir / f"card-{index:02d}.png"
        draw_card(
            path=path,
            kicker=str(card["kicker"]),
            title=str(card["title"]),
            body=[str(item) for item in card["body"]],
            index=index,
            total=len(cards),
        )
        image_paths.append(str(path))
        image_urls.append(f"/generated/{post_dir.name}/images/{path.name}")

    payload = {
        "platform": "xiaohongshu",
        "title": title,
        "caption": caption,
        "hashtags": hashtags,
        "images": image_paths,
        "topic": request.topic,
        "audience": request.audience,
        "goal": request.goal,
        "final_publish_requires_confirmation": True,
    }

    (post_dir / "title.txt").write_text(title, encoding="utf-8")
    (post_dir / "caption.txt").write_text(caption, encoding="utf-8")
    (post_dir / "hashtags.txt").write_text(" ".join(hashtags), encoding="utf-8")
    (post_dir / "publish_payload.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (post_dir / "publish_guide.md").write_text(
        f"""# 发布说明

1. 在插件里点「打开小红书发布页」。
2. 上传 `images/` 里的 6 张 PNG，按文件名顺序排列。
3. 标题填入 `title.txt`。
4. 正文填入 `caption.txt`。
5. 发布前检查图片中文字、标题和标签。
6. 最终点击发布前，需要用户确认。

建议标题：{title}
""",
        encoding="utf-8",
    )

    return {
        "post_dir": str(post_dir),
        "payload_path": str(post_dir / "publish_payload.json"),
        "title": title,
        "caption": caption,
        "hashtags": hashtags,
        "image_paths": image_paths,
        "image_urls": image_urls,
    }

