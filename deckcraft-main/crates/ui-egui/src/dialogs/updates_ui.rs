//! Automatic and on-demand release updater connected strictly to
//! `https://github.com/Shafaq-Teach/PPT-Editor-Uyghur`.
//!
//! Checks `https://api.github.com/repos/Shafaq-Teach/PPT-Editor-Uyghur/releases/latest` in a
//! background thread, notifies the user only when a strictly newer release is published (or on
//! manual check), downloads the signed `.exe` installer directly, and launches `--auto-update`.

use std::io::Read;
use std::process::{Command, Stdio};
use std::sync::mpsc::{self, Receiver};

use serde_json::Value;

use crate::SlideApp;
use crate::i18n::UiLanguage;
use crate::theme::{self, Tokens};

const CURRENT_VERSION: &str = env!("CARGO_PKG_VERSION");
pub const RELEASES_API_URL: &str = "https://api.github.com/repos/Shafaq-Teach/PPT-Editor-Uyghur/releases/latest";
pub const RELEASES_PAGE_URL: &str = "https://github.com/Shafaq-Teach/PPT-Editor-Uyghur/releases/latest";

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ReleaseInfo {
    pub tag: String,
    pub notes: String,
    pub html_url: String,
    pub exe_url: Option<String>,
    pub exe_name: Option<String>,
}

enum CheckMsg {
    UpToDate,
    Available(ReleaseInfo),
    Failed(String),
}

enum DownloadMsg {
    Ready(std::path::PathBuf),
    Failed(String),
}

enum Phase {
    Idle,
    Checking { manual: bool, rx: Receiver<CheckMsg> },
    UpToDateDialog,
    ErrorDialog(String),
    Available { release: ReleaseInfo, downloading: bool, rx: Option<Receiver<DownloadMsg>>, err: Option<String> },
}

pub(crate) struct Runtime {
    enabled: bool,
    startup_started: bool,
    phase: Phase,
}

impl Default for Runtime {
    fn default() -> Self {
        Self { enabled: false, startup_started: false, phase: Phase::Idle }
    }
}

pub(crate) fn enable(app: &mut SlideApp) {
    app.updates_rt.enabled = true;
}

/// File > About / Command Palette > Check for Updates…
pub(crate) fn request_check(app: &mut SlideApp) {
    if matches!(app.updates_rt.phase, Phase::Checking { .. }) {
        return;
    }
    start_check(app, true);
}

fn start_check(app: &mut SlideApp, manual: bool) {
    let (tx, rx) = mpsc::channel();
    app.updates_rt.phase = Phase::Checking { manual, rx };
    std::thread::spawn(move || {
        let msg = match fetch_latest_release() {
            Ok(Some(rel)) => {
                if is_newer(&rel.tag, CURRENT_VERSION) {
                    CheckMsg::Available(rel)
                } else {
                    CheckMsg::UpToDate
                }
            }
            Ok(None) => CheckMsg::UpToDate,
            Err(e) => CheckMsg::Failed(e),
        };
        let _ = tx.send(msg);
    });
}

pub(crate) fn tick(app: &mut SlideApp, ctx: &egui::Context) {
    if app.updates_rt.enabled && !app.updates_rt.startup_started && matches!(app.updates_rt.phase, Phase::Idle) {
        app.updates_rt.startup_started = true;
        start_check(app, false);
        ctx.request_repaint();
    }
    let rt = &mut app.updates_rt;

    let next_phase = match &mut rt.phase {
        Phase::Checking { manual, rx } => match rx.try_recv() {
            Ok(CheckMsg::Available(release)) => Some(Phase::Available { release, downloading: false, rx: None, err: None }),
            Ok(CheckMsg::UpToDate) => Some(if *manual { Phase::UpToDateDialog } else { Phase::Idle }),
            Ok(CheckMsg::Failed(err)) => Some(if *manual { Phase::ErrorDialog(err) } else { Phase::Idle }),
            Err(mpsc::TryRecvError::Disconnected) => Some(if *manual {
                Phase::ErrorDialog("check interrupted".into())
            } else {
                Phase::Idle
            }),
            Err(mpsc::TryRecvError::Empty) => {
                ctx.request_repaint_after(std::time::Duration::from_millis(200));
                None
            }
        },
        Phase::Available { downloading, rx, err, .. } if *downloading => {
            let msg = rx.as_ref().map(|r| r.try_recv());
            match msg {
                Some(Ok(DownloadMsg::Ready(installer_path))) => {
                    *downloading = false;
                    *rx = None;
                    match launch_installer(&installer_path) {
                        Ok(()) => {
                            ctx.send_viewport_cmd(egui::ViewportCommand::Close);
                            None
                        }
                        Err(e) => {
                            *err = Some(e);
                            None
                        }
                    }
                }
                Some(Ok(DownloadMsg::Failed(e))) => {
                    *downloading = false;
                    *rx = None;
                    *err = Some(e);
                    None
                }
                Some(Err(mpsc::TryRecvError::Disconnected)) => {
                    *downloading = false;
                    *rx = None;
                    *err = Some("download interrupted".into());
                    None
                }
                Some(Err(mpsc::TryRecvError::Empty)) | None => {
                    ctx.request_repaint_after(std::time::Duration::from_millis(150));
                    None
                }
            }
        }
        _ => None,
    };

    if let Some(p) = next_phase {
        rt.phase = p;
        ctx.request_repaint();
    }
}

pub(crate) fn show(app: &mut SlideApp, ctx: &egui::Context) {
    let lang = crate::i18n::current_lang();
    let t = Tokens::get(ctx);
    let mut clear = false;
    let mut start_download_info: Option<(String, String)> = None;
    let mut open_page_url: Option<String> = None;

    match &mut app.updates_rt.phase {
        Phase::Idle => {}
        Phase::Checking { manual: false, .. } => {}
        Phase::Checking { manual: true, .. } => {
            let title = match lang {
                UiLanguage::Uyghur => "يېڭىلانمىنى تەكشۈرۈش",
                UiLanguage::Arabic => "التحقق من التحديثات",
                UiLanguage::English => "Check for Updates",
            };
            let msg = match lang {
                UiLanguage::Uyghur => "يېڭى نەشرى تەكشۈرۈلۈۋاتىدۇ، سەل ساقلاڭ…",
                UiLanguage::Arabic => "جارٍ التحقق من وجود إصدار جديد…",
                UiLanguage::English => "Checking for updates…",
            };
            egui::Window::new(title)
                .id(egui::Id::new("ppt_update_checking_dlg"))
                .collapsible(false)
                .resizable(false)
                .anchor(egui::Align2::CENTER_CENTER, egui::vec2(0.0, 0.0))
                .show(ctx, |ui| {
                    ui.set_min_width(340.0);
                    ui.horizontal(|ui| {
                        ui.spinner();
                        ui.label(msg);
                    });
                    ui.add_space(10.0);
                    if ui.button(crate::i18n::tr("Cancel")).clicked() {
                        clear = true;
                    }
                });
        }
        Phase::UpToDateDialog => {
            let title = match lang {
                UiLanguage::Uyghur => "يېڭىلانما ئەھۋالى",
                UiLanguage::Arabic => "حالة التحديث",
                UiLanguage::English => "Up to Date",
            };
            let msg = match lang {
                UiLanguage::Uyghur => format!("سىزدە ئەڭ يېڭى نەشرى ({CURRENT_VERSION}) قاچىلانغان."),
                UiLanguage::Arabic => format!("أنت تستخدم أحدث إصدار ({CURRENT_VERSION})."),
                UiLanguage::English => format!("PPT Editor {CURRENT_VERSION} is up to date."),
            };
            egui::Window::new(title)
                .id(egui::Id::new("ppt_update_uptodate_dlg"))
                .collapsible(false)
                .resizable(false)
                .anchor(egui::Align2::CENTER_CENTER, egui::vec2(0.0, 0.0))
                .show(ctx, |ui| {
                    ui.set_min_width(340.0);
                    ui.label(msg);
                    ui.add_space(10.0);
                    if ui.button(crate::i18n::tr("OK")).clicked() {
                        clear = true;
                    }
                });
        }
        Phase::ErrorDialog(err) => {
            let title = match lang {
                UiLanguage::Uyghur => "يېڭىلاش خاتالىقى",
                UiLanguage::Arabic => "خطأ في التحديث",
                UiLanguage::English => "Update Check Failed",
            };
            let head = match lang {
                UiLanguage::Uyghur => "يېڭىلانما مۇلازىمىتىرىغا ئۇلىنالمىدى:",
                UiLanguage::Arabic => "تعذّر الاتصال بخادم التحديثات:",
                UiLanguage::English => "Could not check for updates:",
            };
            egui::Window::new(title)
                .id(egui::Id::new("ppt_update_err_dlg"))
                .collapsible(false)
                .resizable(false)
                .anchor(egui::Align2::CENTER_CENTER, egui::vec2(0.0, 0.0))
                .show(ctx, |ui| {
                    ui.set_min_width(360.0);
                    ui.label(head);
                    ui.label(egui::RichText::new(err.as_str()).size(11.5).color(t.text_dim));
                    ui.add_space(10.0);
                    if ui.button(crate::i18n::tr("OK")).clicked() {
                        clear = true;
                    }
                });
        }
        Phase::Available { release, downloading, err, .. } => {
            let title = match lang {
                UiLanguage::Uyghur => "يېڭى نەشىر بايقالدى!",
                UiLanguage::Arabic => "يتوفر إصدار جديد!",
                UiLanguage::English => "Update Available",
            };
            let lead = match lang {
                UiLanguage::Uyghur => format!("PPT Editor نىڭ يېڭى نەشرى ({}) تارقىتىلدى (ھازىرقى نەشرى: {CURRENT_VERSION}).", release.tag),
                UiLanguage::Arabic => format!("يتوفر إصدار جديد من PPT Editor ({}) (الإصدار الحالي: {CURRENT_VERSION}).", release.tag),
                UiLanguage::English => format!("A new version of PPT Editor ({}) is available (current: {CURRENT_VERSION}).", release.tag),
            };
            egui::Window::new(title)
                .id(egui::Id::new("ppt_update_avail_dlg"))
                .collapsible(false)
                .resizable(false)
                .anchor(egui::Align2::CENTER_CENTER, egui::vec2(0.0, 0.0))
                .show(ctx, |ui| {
                    ui.set_min_width(440.0);
                    ui.label(egui::RichText::new(lead).font(theme::bold(14.0)));
                    if !release.notes.trim().is_empty() {
                        ui.add_space(6.0);
                        egui::ScrollArea::vertical().max_height(150.0).show(ui, |ui| {
                            ui.label(egui::RichText::new(release.notes.trim()).size(12.5).color(t.text_dim));
                        });
                    }
                    if *downloading {
                        ui.add_space(10.0);
                        ui.horizontal(|ui| {
                            ui.spinner();
                            let dl_msg = match lang {
                                UiLanguage::Uyghur => "يېڭى قاچىلاش بولىقى چۈشۈرۈلۈۋاتىدۇ، سەل ساقلاڭ…",
                                UiLanguage::Arabic => "جارٍ تنزيل التحديث…",
                                UiLanguage::English => "Downloading installer…",
                            };
                            ui.label(dl_msg);
                        });
                    }
                    if let Some(e) = err {
                        ui.add_space(6.0);
                        ui.label(egui::RichText::new(e.as_str()).size(11.5).color(egui::Color32::from_rgb(239, 68, 68)));
                    }
                    ui.add_space(12.0);
                    ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                        if !*downloading {
                            let update_lbl = match lang {
                                UiLanguage::Uyghur => "ھازىر يېڭىلاش",
                                UiLanguage::Arabic => "التحديث الآن",
                                UiLanguage::English => "Update Now",
                            };
                            let btn = ui.add(
                                egui::Button::new(egui::RichText::new(update_lbl).color(t.accent_text).font(theme::bold(13.0)))
                                    .fill(t.accent)
                                    .min_size(egui::vec2(110.0, 28.0)),
                            );
                            if btn.clicked() {
                                if let (Some(url), Some(name)) = (&release.exe_url, &release.exe_name) {
                                    start_download_info = Some((url.clone(), name.clone()));
                                } else {
                                    open_page_url = Some(release.html_url.clone());
                                    clear = true;
                                }
                            }
                            let web_lbl = match lang {
                                UiLanguage::Uyghur => "چۈشۈرۈش بېتى",
                                UiLanguage::Arabic => "صفحة التنزيل",
                                UiLanguage::English => "Release Page",
                            };
                            if ui.button(web_lbl).clicked() {
                                open_page_url = Some(release.html_url.clone());
                            }
                        }
                        let later_lbl = match lang {
                            UiLanguage::Uyghur => "كېيىنرەك",
                            UiLanguage::Arabic => "لاحقاً",
                            UiLanguage::English => "Later",
                        };
                        if ui.button(later_lbl).clicked() {
                            clear = true;
                        }
                    });
                });
        }
    }

    if clear {
        app.updates_rt.phase = Phase::Idle;
    } else if let Some((url, name)) = start_download_info {
        let (tx, rx) = mpsc::channel();
        if let Phase::Available { downloading, rx: rx_slot, err, .. } = &mut app.updates_rt.phase {
            *downloading = true;
            *rx_slot = Some(rx);
            *err = None;
        }
        std::thread::spawn(move || {
            let msg = match download_installer(&url, &name) {
                Ok(path) => DownloadMsg::Ready(path),
                Err(e) => DownloadMsg::Failed(e),
            };
            let _ = tx.send(msg);
        });
    }
    if let Some(url) = open_page_url {
        ctx.open_url(egui::OpenUrl::new_tab(url));
    }
}

pub fn parse_semver(raw: &str) -> Option<(u64, u64, u64)> {
    let trimmed = raw.trim().trim_start_matches(['v', 'V']);
    let core = trimmed.split(['-', '+']).next()?;
    let mut parts = core.split('.');
    let maj = parts.next()?.parse::<u64>().ok()?;
    let min = parts.next().unwrap_or("0").parse::<u64>().ok()?;
    let pat = parts.next().unwrap_or("0").parse::<u64>().ok()?;
    Some((maj, min, pat))
}

pub fn is_newer(remote_tag: &str, current: &str) -> bool {
    match (parse_semver(remote_tag), parse_semver(current)) {
        (Some(r), Some(c)) => r > c,
        _ => false,
    }
}

fn is_allowed_github_url(url: &str) -> bool {
    url.starts_with("https://github.com/Shafaq-Teach/PPT-Editor-Uyghur/")
        || url.starts_with("https://objects.githubusercontent.com/")
        || url.starts_with("https://release-assets.githubusercontent.com/")
}

pub fn parse_release_json(json_str: &str) -> Result<Option<ReleaseInfo>, String> {
    let v: Value = serde_json::from_str(json_str).map_err(|e| format!("invalid response: {e}"))?;
    let Some(tag) = v.get("tag_name").and_then(Value::as_str).map(str::trim).filter(|s| !s.is_empty()) else {
        return Ok(None);
    };
    let notes = v.get("body").and_then(Value::as_str).unwrap_or("").to_string();
    let html_url = v
        .get("html_url")
        .and_then(Value::as_str)
        .filter(|u| is_allowed_github_url(u))
        .unwrap_or(RELEASES_PAGE_URL)
        .to_string();

    let mut exe_url = None;
    let mut exe_name = None;
    if let Some(assets) = v.get("assets").and_then(Value::as_array) {
        for a in assets {
            let name = a.get("name").and_then(Value::as_str).unwrap_or("");
            let url = a.get("browser_download_url").and_then(Value::as_str).unwrap_or("");
            if name.to_ascii_lowercase().ends_with(".exe") && is_allowed_github_url(url) {
                exe_name = Some(name.to_string());
                exe_url = Some(url.to_string());
                break;
            }
        }
    }

    Ok(Some(ReleaseInfo { tag: tag.to_string(), notes, html_url, exe_url, exe_name }))
}

fn hidden_command(program: &str) -> Command {
    let mut cmd = Command::new(program);
    #[cfg(target_os = "windows")]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        cmd.creation_flags(CREATE_NO_WINDOW);
    }
    cmd
}

fn fetch_latest_release() -> Result<Option<ReleaseInfo>, String> {
    #[cfg(target_os = "windows")]
    let out = {
        let script = format!(
            "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; \
             [Console]::OutputEncoding = [System.Text.Encoding]::UTF8; \
             $h = @{{ 'User-Agent' = 'PPT-Editor-Uyghur/{CURRENT_VERSION}'; 'Accept' = 'application/vnd.github+json' }}; \
             $r = Invoke-RestMethod -Uri '{RELEASES_API_URL}' -Headers $h -TimeoutSec 12; \
             $r | ConvertTo-Json -Depth 6 -Compress"
        );
        hidden_command("powershell")
            .args(["-NoProfile", "-NonInteractive", "-Command", &script])
            .stdin(Stdio::null())
            .output()
            .map_err(|e| format!("failed to query updates: {e}"))?
    };

    #[cfg(not(target_os = "windows"))]
    let out = hidden_command("curl")
        .args(["-fsSL", "--max-time", "12", "-H", &format!("User-Agent: PPT-Editor-Uyghur/{CURRENT_VERSION}"), RELEASES_API_URL])
        .stdin(Stdio::null())
        .output()
        .map_err(|e| format!("failed to query updates: {e}"))?;

    if !out.status.success() {
        let err = String::from_utf8_lossy(&out.stderr);
        if err.contains("404") || err.contains("Not Found") {
            return Ok(None);
        }
        return Err(err.trim().chars().take(160).collect());
    }

    let body = String::from_utf8_lossy(&out.stdout);
    parse_release_json(&body)
}

fn download_installer(url: &str, name: &str) -> Result<std::path::PathBuf, String> {
    if !is_allowed_github_url(url) {
        return Err("untrusted download URL".into());
    }
    let clean_name: String = name.chars().filter(|c| c.is_ascii_alphanumeric() || matches!(c, '.' | '-' | '_')).collect();
    let filename = if clean_name.is_empty() { "PPT-Editor-Setup-Update.exe".to_string() } else { clean_name };
    let dest = std::env::temp_dir().join(filename);
    let dest_str = dest.to_string_lossy().replace('\'', "''");
    let url_safe = url.replace('\'', "''");

    #[cfg(target_os = "windows")]
    {
        let script = format!(
            "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; \
             $h = @{{ 'User-Agent' = 'PPT-Editor-Uyghur/{CURRENT_VERSION}' }}; \
             Invoke-WebRequest -Uri '{url_safe}' -Headers $h -OutFile '{dest_str}' -TimeoutSec 120"
        );
        let out = hidden_command("powershell")
            .args(["-NoProfile", "-NonInteractive", "-Command", &script])
            .stdin(Stdio::null())
            .output()
            .map_err(|e| format!("download failed: {e}"))?;
        if !out.status.success() {
            return Err(String::from_utf8_lossy(&out.stderr).trim().chars().take(160).collect());
        }
    }

    #[cfg(not(target_os = "windows"))]
    {
        let out = hidden_command("curl")
            .args(["-fsSL", "--max-time", "120", "-o", &dest_str, url])
            .stdin(Stdio::null())
            .output()
            .map_err(|e| format!("download failed: {e}"))?;
        if !out.status.success() {
            return Err(String::from_utf8_lossy(&out.stderr).trim().chars().take(160).collect());
        }
    }

    let mut f = std::fs::File::open(&dest).map_err(|e| format!("installer read error: {e}"))?;
    let meta = f.metadata().map_err(|e| format!("installer stat error: {e}"))?;
    if meta.len() < 1024 * 100 {
        return Err("downloaded file is too small".into());
    }
    let mut magic = [0u8; 2];
    f.read_exact(&mut magic).map_err(|e| format!("installer header error: {e}"))?;
    if &magic != b"MZ" {
        return Err("downloaded file is not a valid Windows executable".into());
    }
    Ok(dest)
}

fn launch_installer(path: &std::path::Path) -> Result<(), String> {
    Command::new(path)
        .arg("--auto-update")
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .map(|_| ())
        .map_err(|e| format!("failed to start installer: {e}"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn semver_comparison_works() {
        assert!(is_newer("v1.0.1", "1.0.0"));
        assert!(is_newer("1.1.0", "1.0.9"));
        assert!(is_newer("v2.0.0", "1.99.99"));
        assert!(!is_newer("v1.0.0", "1.0.0"));
        assert!(!is_newer("v0.16.0", "1.0.0"));
        assert!(!is_newer("invalid", "1.0.0"));
    }

    #[test]
    fn parses_valid_release_with_exe_asset() {
        let json = r#"{
            "tag_name": "v1.1.0",
            "body": "يېڭى ئىقتىدارلار قوشۇلدى",
            "html_url": "https://github.com/Shafaq-Teach/PPT-Editor-Uyghur/releases/tag/v1.1.0",
            "assets": [
                {
                    "name": "PPT-Editor-Setup-v1.1.0.exe",
                    "browser_download_url": "https://github.com/Shafaq-Teach/PPT-Editor-Uyghur/releases/download/v1.1.0/PPT-Editor-Setup-v1.1.0.exe"
                }
            ]
        }"#;
        let rel = parse_release_json(json).ok().flatten();
        assert!(rel.is_some());
        if let Some(r) = rel {
            assert_eq!(r.tag, "v1.1.0");
            assert_eq!(r.exe_name.as_deref(), Some("PPT-Editor-Setup-v1.1.0.exe"));
            assert!(r.exe_url.is_some());
        }
    }

    #[test]
    fn rejects_untrusted_download_host() {
        let json = r#"{
            "tag_name": "v1.1.0",
            "html_url": "https://evil.example.com/release",
            "assets": [
                {
                    "name": "evil.exe",
                    "browser_download_url": "https://evil.example.com/evil.exe"
                }
            ]
        }"#;
        let rel = parse_release_json(json).ok().flatten();
        assert!(rel.is_some());
        if let Some(r) = rel {
            assert_eq!(r.html_url, RELEASES_PAGE_URL);
            assert!(r.exe_url.is_none());
        }
    }
}
