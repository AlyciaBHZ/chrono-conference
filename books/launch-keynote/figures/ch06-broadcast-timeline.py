from datetime import datetime, timedelta

SIZE = (520, 360)
ALT = {
    "zh": "2026 年 12 月 17 日新加坡时间 10:00 至 11:00 的 60 分钟 YouTube 首映结构。第 0–35 分钟为研究线 trureturing，第 35–38 分钟为会场揭晓，第 38–52 分钟为产品（NyxID 与 NyxBot、Ornn，heca 标 Coming soon），第 52–60 分钟为参与路径与结尾。",
    "en": "The 60-minute YouTube Premiere on December 17, 2026 runs from 10:00 to 11:00 SGT. Minutes 00–35 cover the trureturing research line, 35–38 the venue reveal, 38–52 the products (NyxID and NyxBot, Ornn, with heca marked Coming soon), and 52–60 the ways to take part and the close.",
}

START = datetime(2026, 12, 17, 10, 0)
DURATIONS = (35, 3, 14, 8)


def draw(fig):
    total = sum(DURATIONS)
    assert total == 60 and START + timedelta(minutes=total) == datetime(2026, 12, 17, 11, 0)

    events = (
        (fig.t("研究线 · trureturing", "Research line · trureturing"),
         fig.t("结果可逐条点回出处", "Every result links to its source"), "blue"),
        (fig.t("会场揭晓", "Venue reveal"),
         fig.t("chrono-metaverse · street-corner", "chrono-metaverse · street-corner"), "violet"),
        (fig.t("产品", "Products"),
         fig.t("NyxID · NyxBot · Ornn · heca（Coming soon）", "NyxID · NyxBot · Ornn · heca (Coming soon)"), "cyan"),
        (fig.t("参与路径与结尾", "Ways to take part · close"), None, "magenta"),
    )
    fig.text(16, 28, fig.t("12 月 17 日 · YouTube 首映", "December 17 · YouTube Premiere"), size=19, weight=700)
    fig.text(504, 28, "10:00–11:00", size=19, anchor="end", weight=700)

    fig.text(16, 96, fig.t("片内分钟", "Minutes into the film"), size=18, color="dim")
    elapsed, y = 0, 135
    for duration, (label, note, role) in zip(DURATIONS, events):
        end = elapsed + duration
        x = 16 + 488 * elapsed / total
        width = 488 * duration / total
        fig.rect(x, 40, width - 3, 25, color=role, fill=role, fill_opacity=0.23, rx=3)
        fig.rect(17, y - 10, 5, 13, color=None, fill=role, rx=2)
        fig.text(31, y, f"{elapsed:02d}–{end:02d}", size=18, mono=True, color=role, weight=650)
        fig.text(108, y, label, size=18, weight=650)
        if note:
            fig.text(108, y + 30, note, size=18, color="dim")
        y += 66 if note else 34
        elapsed = end
