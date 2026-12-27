// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

//! Hand-written analytic-AA circle/pill rasterizer (release path).
//! Output is PREMULTIPLIED RGBA_8888 packed as u32 LE words
//! (R in low byte). Fill is opaque BG (0xFF2D2D2D), so premult = fill*cov.
pub const BG_COLOR: u32 = 0xFF2D2D2D;
pub const NUM_COLOR: u32 = 0xFFF5F5F5;

pub struct Image {
    pub w: u32,
    pub h: u32,
    pub px: Vec<u32>,
}

fn cov_from_sd(sd: f32) -> f32 {
    (0.5 - sd).clamp(0.0, 1.0)
}

fn premul(fill: u32, cov: f32) -> u32 {
    let ch = |v: u32| ((v as f32) * cov).round() as u32;
    let r = ch(fill & 0xFF);
    let g = ch((fill >> 8) & 0xFF);
    let b = ch((fill >> 16) & 0xFF);
    let a = ch((fill >> 24) & 0xFF);
    r | (g << 8) | (b << 16) | (a << 24)
}

/// Circle inscribed in the buffer (diameter = min(w,h)).
pub fn render_circle(w: u32, h: u32) -> Image {
    let (cx, cy) = ((w as f32 - 1.0) / 2.0, (h as f32 - 1.0) / 2.0);
    let r = (w.min(h) as f32) / 2.0;
    let mut px = vec![0u32; (w * h) as usize];
    for y in 0..h {
        for x in 0..w {
            let dx = x as f32 - cx;
            let dy = y as f32 - cy;
            let sd = (dx * dx + dy * dy).sqrt() - r;
            px[(y * w + x) as usize] = premul(BG_COLOR, cov_from_sd(sd));
        }
    }
    Image { w, h, px }
}

/// Pill: full-buffer rounded rect, corner radius = h/2.
pub fn render_pill(w: u32, h: u32) -> Image {
    let (hw, hh) = (w as f32 / 2.0, h as f32 / 2.0);
    let rad = hh;
    let mut px = vec![0u32; (w * h) as usize];
    for y in 0..h {
        for x in 0..w {
            let qx = (x as f32 + 0.5 - hw).abs() - (hw - rad);
            let qy = (y as f32 + 0.5 - hh).abs() - (hh - rad);
            let ax = qx.max(0.0);
            let ay = qy.max(0.0);
            let sd = (ax * ax + ay * ay).sqrt() + qx.max(qy).min(0.0) - rad;
            px[(y * w + x) as usize] = premul(BG_COLOR, cov_from_sd(sd));
        }
    }
    Image { w, h, px }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn circle_corners_transparent_center_opaque() {
        let im = render_circle(125, 125);
        assert_eq!(im.px[0], 0, "corner must be transparent");
        let c = im.px[(62 * 125 + 62) as usize];
        assert_eq!(c, BG_COLOR, "center must be exact fill");
    }

    #[test]
    fn pill_corners_transparent_center_opaque() {
        let im = render_pill(500, 125);
        assert_eq!(im.px[0], 0);
        assert_eq!(im.px[499], 0, "top-right corner transparent");
        let c = im.px[(62 * 500 + 250) as usize];
        assert_eq!(c, BG_COLOR);
        // left-middle edge inside
        let l = im.px[(62 * 500 + 2) as usize];
        assert_eq!(l, BG_COLOR, "pill left edge fully covered at mid-height");
    }

    #[test]
    fn premultiplied_alpha_scales_rgb() {
        // Half coverage: channels halve (premultiplied), alpha halves too.
        let v = premul(0xFF2D2D2D, 0.5);
        assert_eq!(v & 0xFF, 23); // round(45*0.5)=23 (banker's? f32 round = half away -> 23)
        assert_eq!((v >> 24) & 0xFF, 128);
    }
}

// ---- text (fontdue) (M1d completion) ----

pub const LABEL_COLOR: u32 = 0xFF707070;
/// logicalDensityDpi 356 / 160 (matches Java DisplayInfo on this device).
pub const DENSITY: f32 = 2.225;

pub fn cell_size(density: f32) -> u32 {
    (56.0 * density).round() as u32
}
pub fn num_px(density: f32) -> f32 {
    (17.0 * density).round()
}
pub fn label_px(density: f32) -> f32 {
    (8.0 * density).round()
}
pub fn slop_px(density: f32) -> f32 {
    (8.0 * density).round()
}

pub struct TextRenderer {
    font: fontdue::Font,
    source: String,
    /// Glyph rasterization cache keyed by (char, px bits). Renderer is used
    /// from the main thread only, so RefCell interior mutability is sound.
    cache: std::cell::RefCell<std::collections::HashMap<(char, u32), (fontdue::Metrics, Vec<u8>)>>,
}

impl TextRenderer {
    /// Same search order as Java OverlayMain.loadTypeface.
    pub fn load_default() -> Option<Self> {
        for path in [
            "/system/fonts/Roboto-Regular.ttf",
            "/system/fonts/RobotoStatic-Regular.ttf",
            "/system/fonts/DroidSans.ttf",
        ] {
            if let Ok(bytes) = std::fs::read(path) {
                if let Ok(font) = fontdue::Font::from_bytes(bytes, fontdue::FontSettings::default()) {
                    return Some(TextRenderer {
                        font,
                        source: path.to_string(),
                        cache: std::cell::RefCell::new(std::collections::HashMap::new()),
                    });
                }
            }
        }
        None
    }
    pub fn source(&self) -> &str { &self.source }

    /// Cached rasterization: returns (metrics, coverage) for (ch, px),
    /// rasterizing only on first use.
    fn glyph(&self, ch: char, px: f32) -> (fontdue::Metrics, Vec<u8>) {
        let key = (ch, px.to_bits());
        if let Some(hit) = self.cache.borrow().get(&key) {
            return hit.clone();
        }
        let got = self.font.rasterize(ch, px);
        self.cache.borrow_mut().insert(key, got.clone());
        got
    }

    /// Ink height like Java Paint.getTextBounds(ch).height().
    pub fn glyph_height(&self, ch: char, px: f32) -> f32 {
        self.glyph(ch, px).0.height as f32
    }

    fn blend(img: &mut Image, x: i32, y: i32, color: u32, cov_u8: u8) {
        if x < 0 || y < 0 || x >= img.w as i32 || y >= img.h as i32 || cov_u8 == 0 {
            return;
        }
        let cov = cov_u8 as f32 / 255.0;
        let idx = (y as u32 * img.w + x as u32) as usize;
        let dst = img.px[idx];
        let mix = |d: u32, s: u32| -> u32 {
            ((s as f32) * cov + (d as f32) * (1.0 - cov)).round() as u32
        };
        let r = mix(dst & 0xFF, color & 0xFF);
        let g = mix((dst >> 8) & 0xFF, (color >> 8) & 0xFF);
        let b = mix((dst >> 16) & 0xFF, (color >> 16) & 0xFF);
        let a = mix((dst >> 24) & 0xFF, (color >> 24) & 0xFF);
        img.px[idx] = r | (g << 8) | (b << 16) | (a << 24);
    }

    /// Centered text (Java Paint.Align.CENTER) with explicit baseline (px from image top).
    pub fn draw_text(&self, img: &mut Image, text: &str, cx: f32, baseline: f32, px: f32, color: u32) {
        let mut total = 0f32;
        let mut glyphs = Vec::new();
        for ch in text.chars() {
            let (m, cov) = self.glyph(ch, px);
            total += m.advance_width;
            glyphs.push((m, cov));
        }
        let mut pen = cx - total / 2.0;
        for (m, cov) in glyphs {
            let gx = pen.round() as i32 + m.xmin;
            let gy_top = baseline.round() as i32 - (m.ymin + m.height as i32);
            for row in 0..m.height {
                for col in 0..m.width {
                    let c = cov[row * m.width + col];
                    Self::blend(img, gx + col as i32, gy_top + row as i32, color, c);
                }
            }
            pen += m.advance_width;
        }
    }

    /// Java drawCell: number baseline size*0.50+height("0")/2,
    /// label baseline size*0.807+height("H")/2, center x=(index+0.5)*size.
    pub fn draw_cell(&self, img: &mut Image, index: u32, num: &str, color: u32, label: Option<&str>, density: f32) {
        let size = cell_size(density) as f32;
        let cx = (index as f32 + 0.5) * size;
        let npx = num_px(density);
        let num_base = size * 0.50 + self.glyph_height('0', npx) / 2.0;
        self.draw_text(img, num, cx, num_base, npx, color);
        if let Some(lab) = label {
            let lpx = label_px(density);
            let lab_base = size * 0.807 + self.glyph_height('H', lpx) / 2.0;
            self.draw_text(img, lab, cx, lab_base, lpx, LABEL_COLOR);
        }
    }
}
