"""Launch milestones with offsets calculated from the launch date."""

from datetime import date

SIZE = (520, 348)
ALT = {
    "zh": "2026 年发布日程以 12 月 17 日为 T-0。12 月 2 日用正式资料跑全流程彩排；12 月 4 日 10:00 开放预约；"
          "12 月 7 日在 Discord 私信里彩排 Donna 的订座；12 月 9 日 X 公司号开始发帖；"
          "12 月 17 日新加坡时间 10:00–11:00 YouTube 首映。",
    "en": "The 2026 launch calendar uses December 17 as T-0. December 2 ran the full-flow rehearsal with the formal "
          "material; booking opened at 10:00 on December 4; December 7 rehearsed Donna's booking in Discord direct "
          "messages; the company X account started posting on December 9; "
          "December 17 carries the 10:00–11:00 SGT broadcast as a YouTube Premiere.",
}

# December milestones up to the launch day.
MILESTONE_DATES = (
    date(2026, 12, 2), date(2026, 12, 4), date(2026, 12, 7), date(2026, 12, 9), date(2026, 12, 17),
)


def draw(fig):
    t = fig.t
    launch = date(2026, 12, 17)
    dates = list(MILESTONE_DATES)
    offsets = [(day - launch).days for day in dates]
    assert offsets == [-15, -13, -10, -8, 0]

    labels = [
        t("全流程彩排 · 正式资料", "Full rehearsal · formal material"),
        t("开放预约 · 10:00", "Booking opens · 10:00"),
        t("Discord 私信彩排", "Discord DM rehearsal"),
        t("X 公司号开始发帖", "Company X account live"),
        t("YouTube 首映 · 10:00–11:00", "YouTube Premiere · 10:00–11:00"),
    ]
    fig.text(18, 31, t("2026 年 12 月", "December 2026"), size=18, weight=600)
    fig.text(502, 31, t("新加坡时间", "Singapore time"), size=17, color="dim", anchor="end")
    first_y, pitch = 71, 59
    fig.line(26, first_y, 26, first_y + (len(dates) - 1) * pitch, "edge", 2)
    for index, (day, offset, label) in enumerate(zip(dates, offsets, labels)):
        y = first_y + index * pitch
        color = "now" if offset == 0 else "cyan"
        if offset == 0:
            fig.rect(10, y - 28, 500, 60, color="now", fill="now", fill_opacity=0.10, rx=5)
        fig.dot(26, y, 5.5, color, ring="bg")
        date_label = f"{day.month} 月 {day.day:02d} 日"
        en_date_label = f"Dec {day.day:02d}" if day.month == 12 else f"Nov {day.day:02d}"
        delta = "T-0" if offset == 0 else f"T{offset:+d}d"
        fig.text(44, y - 10, t(date_label, en_date_label),
                 size=17, weight=600, color=color, middle=True)
        fig.text(44, y + 15, delta, size=17, color="dim", middle=True, mono=True)
        fig.text(180, y, label, size=17, weight=600 if offset == 0 else 400, middle=True)
