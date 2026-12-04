use vstd::prelude::*;

verus! {

fn widescreen_aperture() -> (rect: (u16, u16, u16, u16))
    ensures
        rect.0 == 0, rect.1 == 62, rect.2 == 1920, rect.3 == 818,
        rect.0 as int + rect.2 as int == 1920,
        rect.1 as int + rect.3 as int == 880,
        rect.1 as int + rect.3 as int <= 1080,
        1080 - (rect.1 as int + rect.3 as int) == 200,
        1080 - (rect.1 as int + rect.3 as int) >= 120,
        rect.2 as int > 2 * rect.3 as int,
{
    (0, 62, 1920, 818)
}

}

// Exercise the aperture, export, and screening room literals against live sources.
#[verifier::external]
fn main() {
    let (x, y, width, height) = widescreen_aperture();
    assert_eq!((x, y, width, height), (0, 62, 1920, 818));
    let cases: &[(&str, &str, &[&str])] = &[
        ("books/launch-keynote/films/virtual-launch-2026/scenes.js",
            include_str!("../../books/launch-keynote/films/virtual-launch-2026/scenes.js"),
            &["const aperture = { x: 0, y: 62, w: W, h: 818 };",
              "plate(cut[1], aperture, { zoomTo: 1, vignette: 0 });"]),
        ("books/launch-keynote/films/virtual-launch-2026/clips.json",
            include_str!("../../books/launch-keynote/films/virtual-launch-2026/clips.json"),
            &["\"x\": 0", "\"y\": 62", "\"w\": 1920", "\"h\": 818"]),
        ("books/launch-keynote/films/virtual-launch-2026/film.json",
            include_str!("../../books/launch-keynote/films/virtual-launch-2026/film.json"),
            &["\"master_resolution\": \"1920x818@30\""]),
        ("static/cinema/index.html",
            include_str!("../../static/cinema/index.html"),
            &["aspect-ratio: 1920/818", "v0.4.0-rc.3"]),
    ];
    for &(path, compiled, expected) in cases {
        assert_eq!(std::fs::read(path).expect(path), compiled.as_bytes(), "{path} changed since compilation");
        for &literal in expected {
            assert!(compiled.contains(literal), "{path} missing {literal}");
        }
    }
    println!("Widescreen aperture is 1920×818 with a 200 px subtitle band. Four source bindings checked.");
}
