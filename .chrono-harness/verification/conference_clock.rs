use vstd::prelude::*;

verus! {

// The current launch is in Singapore (UTC+08), on the same UTC date.
// Domain excludes the previous-day carry at local hours 00 through 07.
fn sgt_to_utc_hour(local: u8) -> (utc: u8)
    requires 8 <= local <= 23,
    ensures utc as int + 8 == local as int, utc <= 15,
{
    local - 8
}

fn morning_premiere() -> (hours: (u8, u8))
    ensures hours.0 == 2, hours.1 == 3,
            hours.1 as int - hours.0 as int == 1,
{
    (sgt_to_utc_hour(10), sgt_to_utc_hour(11))
}

}

// Source-backed integration checks of the changed presentation literals.
// The surrounding Python and JavaScript renderer algorithms are NOT claimed
// to be proved by this clock arithmetic. The existing browser and figure
// tests remain responsible for their behavior.
#[verifier::external]
fn main() {
    let (start, end) = morning_premiere();
    assert_eq!((start, end), (2, 3));
    let cases: &[(&str, &str, &[&str])] = &[
        ("books/ai-employee-operations/figures/ch05-event-countdown-milestones.py",
            include_str!("../../books/ai-employee-operations/figures/ch05-event-countdown-milestones.py"),
            &["10:00–11:00 SGT broadcast", "10:00–11:00 YouTube 首映"]),
        ("books/ai-employee-operations/viz/ai-team-work-ledger/main.js",
            include_str!("../../books/ai-employee-operations/viz/ai-team-work-ledger/main.js"),
            &["at: Date.UTC(2026, 11, 17, 2), day: '12-17 10:00 SGT'",
              "at: Date.UTC(2026, 11, 18, 2)", "Dec 17, 10:00 SGT"]),
        ("books/ai-employee-operations/viz/tests/ai-team-work-ledger.test.mjs",
            include_str!("../../books/ai-employee-operations/viz/tests/ai-team-work-ledger.test.mjs"),
            &["st.date.text === '12-17 10:00 SGT'", "20 * 24 + 10", "13 * 24)",
              "msAt('12-18 10:00 SGT')"]),
        ("books/launch-keynote/figures/ch04-street-corner-flow.py",
            include_str!("../../books/launch-keynote/figures/ch04-street-corner-flow.py"),
            &["10:00 SGT", "10:00 新加坡时间"]),
        ("books/launch-keynote/films/build-for-what-comes-next/scenes.js",
            include_str!("../../books/launch-keynote/films/build-for-what-comes-next/scenes.js"),
            &["December 17, 2026   /   10:00 SGT", "December 17, 2026  /  10:00 SGT"]),
        ("books/launch-keynote/viz/launch-arena/main.js",
            include_str!("../../books/launch-keynote/viz/launch-arena/main.js"),
            &["T−0 = 10:00 SGT", "T${MINUS}0 = 10:00 SGT", "T−0, 10:00 SGT"]),
    ];
    for &(path, compiled, expected) in cases {
        assert_eq!(std::fs::read(path).expect(path), compiled.as_bytes(), "{path} changed since compilation");
        for &literal in expected {
            assert!(compiled.contains(literal), "{path} missing {literal}");
        }
    }
    println!("Conference clock: SGT 10:00–11:00 = UTC 02:00–03:00; six source bindings checked.");
}
