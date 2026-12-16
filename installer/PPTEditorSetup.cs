using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using Microsoft.Win32;

[assembly: AssemblyTitle("PPT Editor Setup")]
[assembly: AssemblyProduct("PPT Editor")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]

namespace PPTEditorSetup
{
    internal static class Program
    {
        [STAThread]
        static void Main(string[] args)
        {
            if (args.Length > 0 && string.Equals(args[0], "--uninstall", StringComparison.OrdinalIgnoreCase))
            {
                RunUninstall();
                return;
            }

            string verifyDir = null;
            bool autoUpdate = false;
            if (args.Length >= 2 && string.Equals(args[0], "--verify-ui", StringComparison.OrdinalIgnoreCase))
            {
                verifyDir = args[1];
            }
            else if (args.Length > 0 && string.Equals(args[0], "--auto-update", StringComparison.OrdinalIgnoreCase))
            {
                autoUpdate = true;
            }

            var app = new Application();
            app.Run(new SetupWindow(verifyDir, autoUpdate));
        }

        private static void RunUninstall()
        {
            var res = System.Windows.Forms.MessageBox.Show(
                "\u200FPPT Editor نى كومپيۇتېرىڭىزدىن پۈتۈنلەي ئۆچۈرۈشنى خالامسىز؟",
                "\u200FPPT Editor نى ئۆچۈرۈش",
                System.Windows.Forms.MessageBoxButtons.YesNo,
                System.Windows.Forms.MessageBoxIcon.Question,
                System.Windows.Forms.MessageBoxDefaultButton.Button2,
                System.Windows.Forms.MessageBoxOptions.RtlReading | System.Windows.Forms.MessageBoxOptions.RightAlign
            );
            if (res != System.Windows.Forms.DialogResult.Yes) return;

            try
            {
                string installDir = "";
                using (var key = Registry.CurrentUser.OpenSubKey(@"Software\PPTEditorUyghur"))
                {
                    if (key != null) installDir = key.GetValue("InstallDir") as string ?? "";
                }

                string desktopLnk = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "PPT Editor.lnk");
                if (File.Exists(desktopLnk)) File.Delete(desktopLnk);

                string startMenuDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "PPT Editor");
                if (Directory.Exists(startMenuDir)) Directory.Delete(startMenuDir, true);

                Registry.CurrentUser.DeleteSubKeyTree(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\PPTEditorUyghur", false);
                Registry.CurrentUser.DeleteSubKeyTree(@"Software\PPTEditorUyghur", false);
                Registry.CurrentUser.DeleteSubKeyTree(@"Software\Classes\Applications\PPT Editor.exe", false);

                System.Windows.Forms.MessageBox.Show(
                    "\u200FPPT Editor مۇۋەپپەقىيەتلىك ئۆچۈرۈلدى.",
                    "PPT Editor",
                    System.Windows.Forms.MessageBoxButtons.OK,
                    System.Windows.Forms.MessageBoxIcon.Information,
                    System.Windows.Forms.MessageBoxDefaultButton.Button1,
                    System.Windows.Forms.MessageBoxOptions.RtlReading | System.Windows.Forms.MessageBoxOptions.RightAlign
                );

                if (!string.IsNullOrEmpty(installDir) && Directory.Exists(installDir))
                {
                    string cmd = "/c ping 127.0.0.1 -n 3 >nul & rmdir /s /q \"" + installDir + "\"";
                    Process.Start(new ProcessStartInfo("cmd.exe", cmd)
                    {
                        CreateNoWindow = true,
                        UseShellExecute = false,
                        WindowStyle = ProcessWindowStyle.Hidden
                    });
                }
            }
            catch (Exception ex)
            {
                System.Windows.Forms.MessageBox.Show(
                    "\u200Fئۆچۈرۈش جەريانىدا خاتالىق كۆرۈلدى:\n" + ex.Message,
                    "خاتالىق",
                    System.Windows.Forms.MessageBoxButtons.OK,
                    System.Windows.Forms.MessageBoxIcon.Error,
                    System.Windows.Forms.MessageBoxDefaultButton.Button1,
                    System.Windows.Forms.MessageBoxOptions.RtlReading | System.Windows.Forms.MessageBoxOptions.RightAlign
                );
            }
        }
    }

    internal sealed class SetupWindow : Window
    {
        // Exact 4 steps matching UI badge (1/4 .. 4/4):
        // 0 = Welcome & Language
        // 1 = Path & Options
        // 2 = Installing Progress
        // 3 = Finish
        private int step = 0;
        private bool isInstalling = false;
        private string selectedInstallPath = DefaultInstallPath();

        // Dark Slate Palette matching reference design
        private readonly Color HeaderFooterBg = Color.FromRgb(30, 34, 42);      // #1E222A
        private readonly Color BodyBg = Color.FromRgb(24, 27, 34);              // #181B22
        private readonly Color ControlBg = Color.FromRgb(28, 32, 40);           // #1C2028
        private readonly Color SecondaryBtnBg = Color.FromRgb(45, 51, 63);      // #2D333F
        private readonly Color SecondaryBtnHover = Color.FromRgb(58, 66, 80);   // #3A4250
        private readonly Color PrimaryBlue = Color.FromRgb(37, 99, 235);        // #2563EB
        private readonly Color PrimaryBlueHover = Color.FromRgb(29, 78, 216);   // #1D4ED8
        private readonly Color BorderDark = Color.FromRgb(54, 62, 76);          // #363E4C
        private readonly Color TextPrimary = Colors.White;
        private readonly Color TextMuted = Color.FromRgb(180, 188, 200);        // #B4BCC8
        private readonly Color TextCreditMuted = Color.FromRgb(150, 158, 172);  // #969EAC
        private readonly Color GoldCredit = Color.FromRgb(245, 180, 50);        // #F5B432
        private readonly Color SuccessGreen = Color.FromRgb(34, 197, 94);       // #22C55E

        private readonly FontFamily MainFont = LoadUyghurFontFamily();

        private static FontFamily LoadUyghurFontFamily()
        {
            try
            {
                string fontDir = Path.Combine(Path.GetTempPath(), "PPTEditorSetupFonts");
                Directory.CreateDirectory(fontDir);
                var asm = Assembly.GetExecutingAssembly();
                ExtractFontIfNeeded(asm, "UKIJ_EKRAN.ttf", Path.Combine(fontDir, "UKIJEkran.ttf"));
                ExtractFontIfNeeded(asm, "UKIJ_EKRAN_BOLD.ttf", Path.Combine(fontDir, "UKIJEkran-Bold.ttf"));
                return new FontFamily(new Uri(fontDir + Path.DirectorySeparatorChar), "./#UKIJ Ekran");
            }
            catch
            {
                return new FontFamily("UKIJ Ekran, Segoe UI, Tahoma");
            }
        }

        private static void ExtractFontIfNeeded(Assembly asm, string resName, string outPath)
        {
            if (File.Exists(outPath) && new FileInfo(outPath).Length > 10000) return;
            using (var s = asm.GetManifestResourceStream(resName))
            {
                if (s == null) return;
                using (var fs = new FileStream(outPath, FileMode.Create, FileAccess.Write, FileShare.Read))
                {
                    s.CopyTo(fs);
                }
            }
        }

        private TextBlock stepBadgeText;
        private Border contentHost;
        private TextBlock footerCreditText;

        private Button btnNext;
        private Button btnBack;
        private Button btnCancel;

        // Step 0 (Welcome + Language)
        private ComboBox cmbLanguage;

        // Step 1 (Path + Options)
        private TextBox txtPath;
        private TextBlock txtSpaceInfo;
        private CheckBox chkDesktop;
        private CheckBox chkStartMenu;
        private CheckBox chkFileAssoc;

        // Step 2 (Progress)
        private ProgressBar progressBar;
        private TextBlock txtProgressStatus;
        private TextBlock txtProgressPct;

        // Step 3 (Finish)
        private CheckBox chkLaunchNow;

        private readonly string verifyOutDir;
        private readonly bool autoUpdateMode;

        private static string DefaultInstallPath()
        {
            return Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "Programs",
                "PPT Editor"
            );
        }

        private static string ExistingOrDefaultInstallPath()
        {
            try
            {
                using (var k = Registry.CurrentUser.OpenSubKey(@"Software\PPTEditorUyghur"))
                {
                    string saved = k != null ? k.GetValue("InstallDir") as string : null;
                    if (!string.IsNullOrWhiteSpace(saved)) return saved;
                }
            }
            catch { }
            return DefaultInstallPath();
        }

        public SetupWindow(string verifyDir = null, bool autoUpdate = false)
        {
            verifyOutDir = verifyDir;
            autoUpdateMode = autoUpdate;
            if (autoUpdateMode)
            {
                selectedInstallPath = ExistingOrDefaultInstallPath();
            }
            Title = "\u200FPPT Editor قاچىلاش ئۇستىسى";
            Width = 700;
            Height = 500;
            ResizeMode = ResizeMode.NoResize;
            WindowStartupLocation = WindowStartupLocation.CenterScreen;
            FlowDirection = FlowDirection.LeftToRight; // Keep OS window chrome unmirrored
            Background = new SolidColorBrush(BodyBg);
            FontFamily = MainFont;

            TextOptions.SetTextFormattingMode(this, TextFormattingMode.Ideal);
            TextOptions.SetTextRenderingMode(this, TextRenderingMode.ClearType);

            TrySetWindowIcon();
            BuildLayout();
            if (autoUpdateMode)
            {
                step = 2; // Jump straight to installing progress
            }
            RenderStep();

            if (!string.IsNullOrEmpty(verifyOutDir))
            {
                Loaded += async (s, e) => await RunVerifyCaptureAsync();
            }
        }

        private void TrySetWindowIcon()
        {
            try
            {
                var asm = Assembly.GetExecutingAssembly();
                using (var s = asm.GetManifestResourceStream("PPT_EDITOR_ICON.ico"))
                {
                    if (s != null)
                    {
                        Icon = BitmapFrame.Create(s);
                    }
                }
            }
            catch { }
        }

        private BitmapImage LoadEmbeddedBitmap(string resourceName)
        {
            var asm = Assembly.GetExecutingAssembly();
            using (var s = asm.GetManifestResourceStream(resourceName))
            {
                if (s == null) return null;
                var bmp = new BitmapImage();
                bmp.BeginInit();
                bmp.CacheOption = BitmapCacheOption.OnLoad;
                bmp.StreamSource = s;
                bmp.EndInit();
                bmp.Freeze();
                return bmp;
            }
        }

        private void BuildLayout()
        {
            var root = new DockPanel
            {
                FlowDirection = FlowDirection.RightToLeft, // Standard RTL inside window
                LastChildFill = true,
                Background = new SolidColorBrush(BodyBg)
            };

            // 1. TOP HEADER (Dark Slate)
            var headerBorder = new Border
            {
                Background = new SolidColorBrush(HeaderFooterBg),
                BorderBrush = new SolidColorBrush(BorderDark),
                BorderThickness = new Thickness(0, 0, 0, 1),
                Padding = new Thickness(22, 16, 22, 16)
            };
            DockPanel.SetDock(headerBorder, Dock.Top);

            var headerGrid = new Grid();
            headerGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto }); // App Icon (right)
            headerGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) }); // Title
            headerGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto }); // Step Badge (left)

            var appIcon = new Image
            {
                Source = LoadEmbeddedBitmap("PPT_EDITOR_LOGO.png"),
                Width = 64,
                Height = 64,
                Margin = new Thickness(0, 0, 16, 0),
                VerticalAlignment = VerticalAlignment.Center
            };
            RenderOptions.SetBitmapScalingMode(appIcon, BitmapScalingMode.HighQuality);
            Grid.SetColumn(appIcon, 0);

            var titleStack = new StackPanel { VerticalAlignment = VerticalAlignment.Center };
            titleStack.Children.Add(new TextBlock
            {
                Text = "PPT Editor",
                FontSize = 21,
                FontWeight = FontWeights.Bold,
                Foreground = new SolidColorBrush(TextPrimary),
                FlowDirection = FlowDirection.LeftToRight,
                HorizontalAlignment = HorizontalAlignment.Left
            });
            titleStack.Children.Add(new TextBlock
            {
                Text = "ئۇيغۇرچە، ئەرەبچە ۋە ئىنگلىزچە كەسپىي تەقدىمات سىستېمىسى (نەشرى 1.0.0)",
                FontSize = 12,
                Foreground = new SolidColorBrush(TextMuted),
                Margin = new Thickness(0, 4, 0, 0),
                TextWrapping = TextWrapping.Wrap
            });
            Grid.SetColumn(titleStack, 1);

            var stepBadge = new Border
            {
                Background = new SolidColorBrush(PrimaryBlue),
                CornerRadius = new CornerRadius(3),
                Padding = new Thickness(26, 7, 26, 7),
                VerticalAlignment = VerticalAlignment.Center,
                Margin = new Thickness(12, 0, 0, 0)
            };
            stepBadgeText = new TextBlock
            {
                Text = "قەدەم 1 / 4",
                FontSize = 13,
                FontWeight = FontWeights.Bold,
                Foreground = Brushes.White
            };
            stepBadge.Child = stepBadgeText;
            Grid.SetColumn(stepBadge, 2);

            headerGrid.Children.Add(appIcon);
            headerGrid.Children.Add(titleStack);
            headerGrid.Children.Add(stepBadge);
            headerBorder.Child = headerGrid;
            root.Children.Add(headerBorder);

            // 2. BOTTOM FOOTER (Dark Slate)
            var footerBorder = new Border
            {
                Background = new SolidColorBrush(HeaderFooterBg),
                BorderBrush = new SolidColorBrush(BorderDark),
                BorderThickness = new Thickness(0, 1, 0, 0),
                Padding = new Thickness(20, 13, 20, 13)
            };
            DockPanel.SetDock(footerBorder, Dock.Bottom);

            var footerGrid = new Grid();
            footerGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto }); // Primary & Back (right)
            footerGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) }); // Center credit
            footerGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto }); // Cancel (left)

            var actionPanel = new StackPanel
            {
                Orientation = Orientation.Horizontal,
                VerticalAlignment = VerticalAlignment.Center
            };

            btnNext = MakeButton("كېيىنكى قەدەم", true);
            btnNext.Margin = new Thickness(0, 0, 10, 0);
            btnNext.IsDefault = true;
            btnNext.Click += OnNextClick;

            btnBack = MakeButton("ئالدىنقى قەدەم", false);
            btnBack.Click += (s, e) =>
            {
                if (!isInstalling && step > 0)
                {
                    step--;
                    RenderStep();
                }
            };

            actionPanel.Children.Add(btnNext);
            actionPanel.Children.Add(btnBack);
            Grid.SetColumn(actionPanel, 0);

            footerCreditText = new TextBlock
            {
                Text = "تەييارلىغۇچى : يۈكسەل تېخنىكا گۇرۇپپىسى",
                FontSize = 11.5,
                Foreground = new SolidColorBrush(TextCreditMuted),
                VerticalAlignment = VerticalAlignment.Center,
                HorizontalAlignment = HorizontalAlignment.Center,
                Margin = new Thickness(8, 0, 8, 0)
            };
            Grid.SetColumn(footerCreditText, 1);

            btnCancel = MakeButton("بىكار قىلىش", false);
            btnCancel.IsCancel = true;
            btnCancel.Click += (s, e) => { if (!isInstalling) Close(); };
            Grid.SetColumn(btnCancel, 2);

            footerGrid.Children.Add(actionPanel);
            footerGrid.Children.Add(footerCreditText);
            footerGrid.Children.Add(btnCancel);
            footerBorder.Child = footerGrid;
            root.Children.Add(footerBorder);

            // 3. CONTENT HOST
            contentHost = new Border
            {
                Padding = new Thickness(26, 22, 26, 18),
                Background = new SolidColorBrush(BodyBg)
            };
            root.Children.Add(contentHost);

            Content = root;
        }

        private Button MakeButton(string text, bool primary)
        {
            var bgNormal = primary ? PrimaryBlue : SecondaryBtnBg;
            var bgHover = primary ? PrimaryBlueHover : SecondaryBtnHover;

            var btn = new Button
            {
                Content = text,
                MinWidth = primary ? 132 : 114,
                Height = 36,
                Padding = new Thickness(16, 4, 16, 4),
                FontSize = 13.5,
                FontWeight = FontWeights.Bold,
                Cursor = System.Windows.Input.Cursors.Hand,
                Foreground = Brushes.White,
                Background = new SolidColorBrush(bgNormal),
                BorderThickness = new Thickness(0)
            };

            var template = new ControlTemplate(typeof(Button));
            var borderFactory = new FrameworkElementFactory(typeof(Border));
            borderFactory.Name = "bd";
            borderFactory.SetValue(Border.BackgroundProperty, new SolidColorBrush(bgNormal));
            borderFactory.SetValue(Border.CornerRadiusProperty, new CornerRadius(3));
            borderFactory.SetValue(Border.PaddingProperty, new Thickness(14, 4, 14, 4));

            var cpFactory = new FrameworkElementFactory(typeof(ContentPresenter));
            cpFactory.SetValue(ContentPresenter.HorizontalAlignmentProperty, HorizontalAlignment.Center);
            cpFactory.SetValue(ContentPresenter.VerticalAlignmentProperty, VerticalAlignment.Center);
            borderFactory.AppendChild(cpFactory);
            template.VisualTree = borderFactory;

            var hoverTrigger = new Trigger { Property = UIElement.IsMouseOverProperty, Value = true };
            hoverTrigger.Setters.Add(new Setter(Border.BackgroundProperty, new SolidColorBrush(bgHover), "bd"));
            template.Triggers.Add(hoverTrigger);

            var disabledTrigger = new Trigger { Property = UIElement.IsEnabledProperty, Value = false };
            disabledTrigger.Setters.Add(new Setter(UIElement.OpacityProperty, 0.55));
            template.Triggers.Add(disabledTrigger);

            btn.Template = template;
            return btn;
        }

        private CheckBox MakeCheckBox(string text, bool isChecked)
        {
            var cb = new CheckBox
            {
                IsChecked = isChecked,
                Margin = new Thickness(0, 0, 0, 14),
                VerticalContentAlignment = VerticalAlignment.Center,
                Cursor = System.Windows.Input.Cursors.Hand,
                Content = new TextBlock
                {
                    Text = text,
                    FontSize = 13.5,
                    Foreground = new SolidColorBrush(TextPrimary),
                    Margin = new Thickness(10, 0, 0, 0)
                }
            };

            // Custom Dark Blue CheckBox Template (box on the right in RTL)
            var tpl = new ControlTemplate(typeof(CheckBox));
            var sp = new FrameworkElementFactory(typeof(StackPanel));
            sp.SetValue(StackPanel.OrientationProperty, Orientation.Horizontal);
            sp.SetValue(StackPanel.VerticalAlignmentProperty, VerticalAlignment.Center);

            var box = new FrameworkElementFactory(typeof(Border));
            box.Name = "checkBox";
            box.SetValue(Border.WidthProperty, 16.0);
            box.SetValue(Border.HeightProperty, 16.0);
            box.SetValue(Border.CornerRadiusProperty, new CornerRadius(3));
            box.SetValue(Border.BackgroundProperty, new SolidColorBrush(ControlBg));
            box.SetValue(Border.BorderBrushProperty, new SolidColorBrush(BorderDark));
            box.SetValue(Border.BorderThicknessProperty, new Thickness(1));
            box.SetValue(Border.VerticalAlignmentProperty, VerticalAlignment.Center);

            var mark = new FrameworkElementFactory(typeof(TextBlock));
            mark.Name = "checkMark";
            mark.SetValue(TextBlock.TextProperty, "✓");
            mark.SetValue(TextBlock.FontSizeProperty, 11.5);
            mark.SetValue(TextBlock.FontWeightProperty, FontWeights.Bold);
            mark.SetValue(TextBlock.ForegroundProperty, Brushes.White);
            mark.SetValue(TextBlock.HorizontalAlignmentProperty, HorizontalAlignment.Center);
            mark.SetValue(TextBlock.VerticalAlignmentProperty, VerticalAlignment.Center);
            mark.SetValue(UIElement.VisibilityProperty, Visibility.Collapsed);
            box.AppendChild(mark);

            var cp = new FrameworkElementFactory(typeof(ContentPresenter));
            cp.SetValue(ContentPresenter.VerticalAlignmentProperty, VerticalAlignment.Center);

            sp.AppendChild(box);
            sp.AppendChild(cp);
            tpl.VisualTree = sp;

            var checkedTrigger = new Trigger { Property = CheckBox.IsCheckedProperty, Value = true };
            checkedTrigger.Setters.Add(new Setter(Border.BackgroundProperty, new SolidColorBrush(PrimaryBlue), "checkBox"));
            checkedTrigger.Setters.Add(new Setter(Border.BorderBrushProperty, new SolidColorBrush(PrimaryBlue), "checkBox"));
            checkedTrigger.Setters.Add(new Setter(UIElement.VisibilityProperty, Visibility.Visible, "checkMark"));
            tpl.Triggers.Add(checkedTrigger);

            cb.Template = tpl;
            return cb;
        }

        private void RenderStep()
        {
            stepBadgeText.Text = string.Format("قەدەم {0} / 4", step + 1);
            footerCreditText.Visibility = step == 0 ? Visibility.Collapsed : Visibility.Visible;

            if (step == 0) BuildWelcomeStep();
            else if (step == 1) BuildPathAndOptionsStep();
            else if (step == 2) BuildProgressStep();
            else BuildFinishStep();
        }

        // STEP 1 / 4: Welcome, Large Yuksel Logo, Gold Credit, Language Selector
        private void BuildWelcomeStep()
        {
            var stack = new StackPanel
            {
                HorizontalAlignment = HorizontalAlignment.Center,
                VerticalAlignment = VerticalAlignment.Center
            };

            var yukselImg = new Image
            {
                Source = LoadEmbeddedBitmap("YUKSEL_LOGO.png"),
                Width = 215,
                Height = 142,
                HorizontalAlignment = HorizontalAlignment.Center,
                Margin = new Thickness(0, 0, 0, 8)
            };
            RenderOptions.SetBitmapScalingMode(yukselImg, BitmapScalingMode.HighQuality);
            stack.Children.Add(yukselImg);

            stack.Children.Add(new TextBlock
            {
                Text = "تەييارلىغۇچى : يۈكسەل تېخنىكا گۇرۇپپىسى",
                FontSize = 14.5,
                FontWeight = FontWeights.Bold,
                Foreground = new SolidColorBrush(GoldCredit),
                HorizontalAlignment = HorizontalAlignment.Center,
                Margin = new Thickness(0, 0, 0, 20)
            });

            stack.Children.Add(new TextBlock
            {
                Text = "قاچىلاش تىلىنى تاللاڭ:",
                FontSize = 12.5,
                Foreground = new SolidColorBrush(TextMuted),
                HorizontalAlignment = HorizontalAlignment.Center,
                Margin = new Thickness(0, 0, 0, 8)
            });

            cmbLanguage = new ComboBox
            {
                Width = 240,
                Height = 32,
                FontSize = 13.5,
                HorizontalAlignment = HorizontalAlignment.Center,
                VerticalContentAlignment = VerticalAlignment.Center,
                Padding = new Thickness(8, 2, 8, 2)
            };
            cmbLanguage.Items.Add("ئۇيغۇرچە (Uyghur)");
            cmbLanguage.SelectedIndex = 0;
            stack.Children.Add(cmbLanguage);

            contentHost.Child = stack;

            btnBack.Visibility = Visibility.Collapsed;
            btnCancel.Visibility = Visibility.Visible;
            btnNext.Visibility = Visibility.Visible;
            btnNext.Content = "كېيىنكى قەدەم";
        }

        // STEP 2 / 4: Install Folder + CheckBox Options (matching reference Step 2/4)
        private void BuildPathAndOptionsStep()
        {
            var stack = new StackPanel { VerticalAlignment = VerticalAlignment.Top };

            stack.Children.Add(new TextBlock
            {
                Text = "قاچىلاش قىسقۇچىنى تاللاڭ:",
                FontSize = 14,
                FontWeight = FontWeights.Bold,
                Foreground = new SolidColorBrush(TextPrimary),
                Margin = new Thickness(0, 4, 0, 12)
            });

            var pathGrid = new Grid { Margin = new Thickness(0, 0, 0, 10) };
            pathGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            pathGrid.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });

            txtPath = new TextBox
            {
                Text = selectedInstallPath,
                Height = 36,
                FontSize = 13,
                Padding = new Thickness(10, 6, 10, 6),
                FlowDirection = FlowDirection.LeftToRight,
                TextAlignment = TextAlignment.Right,
                VerticalContentAlignment = VerticalAlignment.Center,
                Foreground = new SolidColorBrush(TextPrimary),
                Background = new SolidColorBrush(ControlBg),
                BorderBrush = new SolidColorBrush(BorderDark),
                BorderThickness = new Thickness(1),
                CaretBrush = Brushes.White
            };
            txtPath.TextChanged += (s, e) =>
            {
                selectedInstallPath = txtPath.Text.Trim();
                UpdateSpaceInfo();
            };
            Grid.SetColumn(txtPath, 0);

            var btnBrowse = MakeButton("تەكشۈرۈش...", false);
            btnBrowse.MinWidth = 108;
            btnBrowse.Height = 36;
            btnBrowse.Margin = new Thickness(10, 0, 0, 0);
            btnBrowse.Click += (s, e) =>
            {
                using (var dlg = new System.Windows.Forms.FolderBrowserDialog())
                {
                    dlg.Description = "PPT Editor قاچىلاش قىسقۇچىنى تاللاڭ";
                    dlg.SelectedPath = selectedInstallPath;
                    if (dlg.ShowDialog() == System.Windows.Forms.DialogResult.OK)
                    {
                        string sel = dlg.SelectedPath;
                        if (!sel.EndsWith("PPT Editor", StringComparison.OrdinalIgnoreCase))
                        {
                            sel = Path.Combine(sel, "PPT Editor");
                        }
                        txtPath.Text = sel;
                    }
                }
            };
            Grid.SetColumn(btnBrowse, 1);

            pathGrid.Children.Add(txtPath);
            pathGrid.Children.Add(btnBrowse);
            stack.Children.Add(pathGrid);

            txtSpaceInfo = new TextBlock
            {
                FontSize = 12,
                Foreground = new SolidColorBrush(TextCreditMuted),
                Margin = new Thickness(0, 0, 0, 22)
            };
            stack.Children.Add(txtSpaceInfo);
            UpdateSpaceInfo();

            bool desktopChecked = chkDesktop == null || chkDesktop.IsChecked == true;
            bool startChecked = chkStartMenu == null || chkStartMenu.IsChecked == true;
            bool assocChecked = chkFileAssoc == null || chkFileAssoc.IsChecked == true;

            chkDesktop = MakeCheckBox("ئۈستەل يۈزىگە تېز بەلگە قۇرۇش (Desktop Shortcut)", desktopChecked);
            chkStartMenu = MakeCheckBox("باشلاش تىزىملىكىگە قوشۇش (Start Menu)", startChecked);
            chkFileAssoc = MakeCheckBox("ھۆججەت تىپلىرىنى باغلاش (.pptx, .deckcraft)", assocChecked);

            stack.Children.Add(chkDesktop);
            stack.Children.Add(chkStartMenu);
            stack.Children.Add(chkFileAssoc);

            contentHost.Child = stack;

            btnBack.Visibility = Visibility.Visible;
            btnCancel.Visibility = Visibility.Visible;
            btnNext.Visibility = Visibility.Visible;
            btnNext.Content = "قاچىلاش";
        }

        private void UpdateSpaceInfo()
        {
            if (txtSpaceInfo == null) return;
            try
            {
                string root = Path.GetPathRoot(string.IsNullOrWhiteSpace(selectedInstallPath) ? DefaultInstallPath() : selectedInstallPath);
                if (!string.IsNullOrEmpty(root))
                {
                    var di = new DriveInfo(root);
                    double freeGb = di.AvailableFreeSpace / (1024.0 * 1024.0 * 1024.0);
                    txtSpaceInfo.Text = string.Format("تەلەپ قىلىنىدىغان بوشلۇق: تەخمىنەن 115 MB   |   مەۋجۇت بوش ئورۇن ({0}): {1:0.0} GB", root.TrimEnd('\\'), freeGb);
                    return;
                }
            }
            catch { }
            txtSpaceInfo.Text = "تەلەپ قىلىنىدىغان بوشلۇق: تەخمىنەن 115 MB";
        }

        // STEP 3 / 4: Progress
        private void BuildProgressStep()
        {
            var stack = new StackPanel { VerticalAlignment = VerticalAlignment.Center };

            stack.Children.Add(new TextBlock
            {
                Text = "PPT Editor قاچىلىنىۋاتىدۇ…",
                FontSize = 18,
                FontWeight = FontWeights.Bold,
                Foreground = new SolidColorBrush(TextPrimary),
                Margin = new Thickness(0, 0, 0, 14)
            });

            txtProgressStatus = new TextBlock
            {
                Text = "ھۆججەتلەر يېشىلىپ قاچىلىنىۋاتىدۇ، سەل ساقلاڭ…",
                FontSize = 13.5,
                Foreground = new SolidColorBrush(TextMuted),
                Margin = new Thickness(0, 0, 0, 14)
            };
            stack.Children.Add(txtProgressStatus);

            progressBar = new ProgressBar
            {
                Height = 20,
                Minimum = 0,
                Maximum = 100,
                Value = 0,
                Foreground = new SolidColorBrush(PrimaryBlue),
                Background = new SolidColorBrush(ControlBg),
                BorderBrush = new SolidColorBrush(BorderDark),
                BorderThickness = new Thickness(1),
                Margin = new Thickness(0, 0, 0, 10)
            };
            stack.Children.Add(progressBar);

            txtProgressPct = new TextBlock
            {
                Text = "%0",
                FontSize = 14,
                FontWeight = FontWeights.Bold,
                Foreground = new SolidColorBrush(PrimaryBlue)
            };
            stack.Children.Add(txtProgressPct);

            contentHost.Child = stack;

            btnBack.Visibility = Visibility.Collapsed;
            btnNext.Visibility = Visibility.Collapsed;
            btnCancel.Visibility = Visibility.Collapsed;

            StartInstallAsync();
        }

        // STEP 4 / 4: Finish
        private void BuildFinishStep()
        {
            var stack = new StackPanel { VerticalAlignment = VerticalAlignment.Center };

            stack.Children.Add(new TextBlock
            {
                Text = "✓  PPT Editor مۇۋەپپەقىيەتلىك قاچىلاندى!",
                FontSize = 18.5,
                FontWeight = FontWeights.Bold,
                Foreground = new SolidColorBrush(SuccessGreen),
                Margin = new Thickness(0, 0, 0, 14)
            });

            stack.Children.Add(new TextBlock
            {
                Text = "PPT Editor پروگراممىسى كومپيۇتېرىڭىزغا پۈتۈنلەي قاچىلاندى ۋە ئىشلىتىشكە تەييار.",
                FontSize = 13.5,
                Foreground = new SolidColorBrush(TextMuted),
                Margin = new Thickness(0, 0, 0, 14)
            });

            stack.Children.Add(new TextBlock
            {
                Text = "قاچىلانغان ئورنى:",
                FontSize = 12.5,
                Foreground = new SolidColorBrush(TextCreditMuted),
                Margin = new Thickness(0, 0, 0, 4)
            });

            stack.Children.Add(new TextBlock
            {
                Text = selectedInstallPath,
                FontSize = 13,
                FontWeight = FontWeights.SemiBold,
                Foreground = new SolidColorBrush(TextPrimary),
                FlowDirection = FlowDirection.LeftToRight,
                HorizontalAlignment = HorizontalAlignment.Left,
                Margin = new Thickness(0, 0, 0, 22)
            });

            chkLaunchNow = MakeCheckBox("PPT Editor نى ھازىرلا ئېچىش", true);
            stack.Children.Add(chkLaunchNow);

            contentHost.Child = stack;

            btnBack.Visibility = Visibility.Collapsed;
            btnCancel.Visibility = Visibility.Collapsed;
            btnNext.Visibility = Visibility.Visible;
            btnNext.Content = "تامام";
        }

        private void OnNextClick(object sender, RoutedEventArgs e)
        {
            if (isInstalling) return;

            if (step == 1 && string.IsNullOrWhiteSpace(selectedInstallPath))
            {
                System.Windows.Forms.MessageBox.Show("ئىناۋەتلىك قاچىلاش ئورنىنى تاللاڭ.", "ئاگاھلاندۇرۇش");
                return;
            }

            if (step < 3)
            {
                step++;
                RenderStep();
                return;
            }

            if (chkLaunchNow != null && chkLaunchNow.IsChecked == true)
            {
                string exe = Path.Combine(selectedInstallPath, "PPT Editor.exe");
                if (File.Exists(exe))
                {
                    Process.Start(new ProcessStartInfo(exe) { WorkingDirectory = selectedInstallPath, UseShellExecute = true });
                }
            }
            Close();
        }

        private void StartInstallAsync()
        {
            isInstalling = true;
            string targetDir = selectedInstallPath;
            bool mkDesktop = chkDesktop == null || chkDesktop.IsChecked == true;
            bool mkStart = chkStartMenu == null || chkStartMenu.IsChecked == true;
            bool regAssoc = chkFileAssoc == null || chkFileAssoc.IsChecked == true;

            Task.Run(() =>
            {
                try
                {
                    // Wait briefly or close any running PPT Editor instances before overwriting binaries
                    try
                    {
                        for (int w = 0; w < 10; w++)
                        {
                            if (Process.GetProcessesByName("PPT Editor").Length == 0) break;
                            Thread.Sleep(300);
                        }
                        foreach (var proc in Process.GetProcessesByName("PPT Editor"))
                        {
                            try { proc.Kill(); proc.WaitForExit(3000); } catch { }
                        }
                    }
                    catch { }

                    Directory.CreateDirectory(targetDir);
                    string fullTargetRoot = Path.GetFullPath(targetDir).TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar) + Path.DirectorySeparatorChar;
                    var asm = Assembly.GetExecutingAssembly();

                    using (var payloadStream = asm.GetManifestResourceStream("PPT_EDITOR_PAYLOAD.zip"))
                    {
                        if (payloadStream == null) throw new InvalidOperationException("Payload resource not found.");
                        using (var archive = new ZipArchive(payloadStream, ZipArchiveMode.Read))
                        {
                            int total = archive.Entries.Count;
                            int done = 0;
                            foreach (var entry in archive.Entries)
                            {
                                string destPath = Path.GetFullPath(Path.Combine(targetDir, entry.FullName));
                                if (!destPath.StartsWith(fullTargetRoot, StringComparison.OrdinalIgnoreCase))
                                    continue;

                                if (string.IsNullOrEmpty(entry.Name))
                                {
                                    Directory.CreateDirectory(destPath);
                                }
                                else
                                {
                                    Directory.CreateDirectory(Path.GetDirectoryName(destPath));
                                    entry.ExtractToFile(destPath, true);
                                }

                                done++;
                                int pct = total > 0 ? (int)((done * 90.0) / total) : 90;
                                UpdateProgress(pct, "يېشىلىۋاتىدۇ: " + entry.Name);
                            }
                        }
                    }

                    UpdateProgress(93, "تېزلەتمىلەر قۇرۇلۇۋاتىدۇ…");
                    string mainExe = Path.Combine(targetDir, "PPT Editor.exe");
                    string iconPath = Path.Combine(targetDir, "PPT Editor.ico");
                    if (!File.Exists(iconPath)) iconPath = mainExe;

                    if (mkDesktop)
                    {
                        string desktopDir = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
                        if (!string.IsNullOrEmpty(desktopDir))
                        {
                            Directory.CreateDirectory(desktopDir);
                            string desktopLnk = Path.Combine(desktopDir, "PPT Editor.lnk");
                            TryCreateShortcut(desktopLnk, mainExe, targetDir, iconPath, "PPT Editor");
                        }
                    }

                    if (mkStart)
                    {
                        string startDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "PPT Editor");
                        Directory.CreateDirectory(startDir);
                        TryCreateShortcut(Path.Combine(startDir, "PPT Editor.lnk"), mainExe, targetDir, iconPath, "PPT Editor");
                    }

                    UpdateProgress(96, "Windows سىستېمىسىغا تىزىملىنىۋاتىدۇ…");
                    string uninstallerPath = Path.Combine(targetDir, "Uninstall-PPT-Editor.exe");
                    string selfPath = Process.GetCurrentProcess().MainModule.FileName;
                    if (!string.Equals(Path.GetFullPath(selfPath), Path.GetFullPath(uninstallerPath), StringComparison.OrdinalIgnoreCase))
                    {
                        File.Copy(selfPath, uninstallerPath, true);
                    }

                    if (mkStart)
                    {
                        string startDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "PPT Editor");
                        Directory.CreateDirectory(startDir);
                        TryCreateShortcut(Path.Combine(startDir, "PPT Editor نى ئۆچۈرۈش.lnk"), uninstallerPath, targetDir, iconPath, "Uninstall PPT Editor", "--uninstall");
                    }

                    RegisterApp(targetDir, mainExe, uninstallerPath, regAssoc);
                    UpdateProgress(100, "قاچىلاش تاماملاندى!");

                    Dispatcher.Invoke(() =>
                    {
                        isInstalling = false;
                        if (autoUpdateMode)
                        {
                            if (File.Exists(mainExe))
                            {
                                Process.Start(new ProcessStartInfo(mainExe) { WorkingDirectory = targetDir, UseShellExecute = true });
                            }
                            Close();
                            return;
                        }
                        step = 3; // Step 4 / 4
                        RenderStep();
                    });
                }
                catch (Exception ex)
                {
                    Exception rootEx = ex;
                    while (rootEx.InnerException != null) rootEx = rootEx.InnerException;
                    string errDetail = rootEx.Message;

                    Dispatcher.Invoke(() =>
                    {
                        isInstalling = false;
                        System.Windows.Forms.MessageBox.Show(
                            "\u200Fقاچىلاش جەريانىدا خاتالىق يۈز بەردى:\n" + errDetail,
                            "قاچىلاش خاتالىقى"
                        );
                        btnBack.Visibility = Visibility.Visible;
                        btnCancel.Visibility = Visibility.Visible;
                    });
                }
            });
        }

        private void UpdateProgress(int pct, string msg)
        {
            try
            {
                Dispatcher.BeginInvoke((Action)(() =>
                {
                    if (progressBar != null) progressBar.Value = Math.Max(0, Math.Min(100, pct));
                    if (txtProgressPct != null) txtProgressPct.Text = "%" + pct;
                    if (txtProgressStatus != null) txtProgressStatus.Text = msg;
                }));
            }
            catch { }
        }

        [ComImport]
        [Guid("00021401-0000-0000-C000-000000000046")]
        private class ShellLinkCoClass { }

        [ComImport]
        [InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
        [Guid("000214F9-0000-0000-C000-000000000046")]
        private interface IShellLinkW
        {
            void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszFile, int cchMaxPath, IntPtr pfd, int fFlags);
            void GetIDList(out IntPtr ppidl);
            void SetIDList(IntPtr pidl);
            void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszName, int cchMaxName);
            void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string pszName);
            void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszDir, int cchMaxPath);
            void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string pszDir);
            void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszArgs, int cchMaxPath);
            void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string pszArgs);
            void GetHotkey(out short pwHotkey);
            void SetHotkey(short wHotkey);
            void GetShowCmd(out int piShowCmd);
            void SetShowCmd(int iShowCmd);
            void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder pszIconPath, int cchIconPath, out int piIcon);
            void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string pszIconPath, int iIcon);
            void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string pszPathRel, int dwReserved);
            void Resolve(IntPtr hwnd, int fFlags);
            void SetPath([MarshalAs(UnmanagedType.LPWStr)] string pszFile);
        }

        private static void TryCreateShortcut(string shortcutPath, string targetExe, string workingDir, string iconPath, string desc, string args = "")
        {
            try
            {
                Exception staEx = null;
                var t = new Thread(() =>
                {
                    try
                    {
                        var link = (IShellLinkW)new ShellLinkCoClass();
                        link.SetPath(targetExe);
                        link.SetWorkingDirectory(workingDir);
                        link.SetIconLocation(iconPath, 0);
                        link.SetDescription(desc);
                        if (!string.IsNullOrEmpty(args))
                        {
                            link.SetArguments(args);
                        }
                        var file = (IPersistFile)link;
                        file.Save(shortcutPath, false);
                    }
                    catch (Exception ex)
                    {
                        staEx = ex;
                    }
                });
                t.SetApartmentState(ApartmentState.STA);
                t.Start();
                t.Join();
                if (staEx != null)
                {
                    // Non-fatal: do not abort installation if a security policy blocks a single .lnk file
                    Debug.WriteLine("Shortcut warning: " + staEx.Message);
                }
            }
            catch { }
        }

        private static void RegisterApp(string installDir, string mainExe, string uninstallerPath, bool regAssoc)
        {
            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\PPTEditorUyghur"))
            {
                k.SetValue("InstallDir", installDir);
            }

            using (var u = Registry.CurrentUser.CreateSubKey(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\PPTEditorUyghur"))
            {
                u.SetValue("DisplayName", "PPT Editor");
                u.SetValue("DisplayVersion", "1.0.0");
                u.SetValue("Publisher", "يۈكسەل تېخنىكا گۇرۇپپىسى");
                u.SetValue("DisplayIcon", mainExe + ",0");
                u.SetValue("InstallLocation", installDir);
                u.SetValue("UninstallString", "\"" + uninstallerPath + "\" --uninstall");
                u.SetValue("NoModify", 1, RegistryValueKind.DWord);
                u.SetValue("NoRepair", 1, RegistryValueKind.DWord);
            }

            if (regAssoc)
            {
                using (var appKey = Registry.CurrentUser.CreateSubKey(@"Software\Classes\Applications\PPT Editor.exe"))
                {
                    appKey.SetValue("FriendlyAppName", "PPT Editor");
                    using (var cmd = appKey.CreateSubKey(@"shell\open\command"))
                    {
                        cmd.SetValue("", "\"" + mainExe + "\" \"%1\"");
                    }
                    using (var st = appKey.CreateSubKey("SupportedTypes"))
                    {
                        st.SetValue(".deckcraft", "");
                        st.SetValue(".pptx", "");
                        st.SetValue(".ppsx", "");
                        st.SetValue(".potx", "");
                    }
                }
            }
        }

        private async Task RunVerifyCaptureAsync()
        {
            try
            {
                Directory.CreateDirectory(verifyOutDir);
                await Task.Delay(250);
                SaveVisualPng(Path.Combine(verifyOutDir, "Verified_Dark_Step1_Welcome.png"));

                step = 1;
                RenderStep();
                await Task.Delay(150);
                SaveVisualPng(Path.Combine(verifyOutDir, "Verified_Dark_Step2_Options.png"));

                step = 2;
                RenderStep();
                await Task.Delay(450);
                SaveVisualPng(Path.Combine(verifyOutDir, "Verified_Dark_Step3_Progress.png"));

                for (int i = 0; i < 60 && step != 3; i++)
                {
                    await Task.Delay(250);
                }
                await Task.Delay(200);
                SaveVisualPng(Path.Combine(verifyOutDir, "Verified_Dark_Step4_Finish.png"));
            }
            finally
            {
                Close();
            }
        }

        private void SaveVisualPng(string path)
        {
            var visual = Content as FrameworkElement;
            if (visual == null) return;
            visual.UpdateLayout();
            int w = Math.Max(1, (int)Math.Ceiling(visual.ActualWidth));
            int h = Math.Max(1, (int)Math.Ceiling(visual.ActualHeight));
            var rtb = new RenderTargetBitmap(w, h, 96, 96, PixelFormats.Pbgra32);
            rtb.Render(visual);
            var enc = new PngBitmapEncoder();
            enc.Frames.Add(BitmapFrame.Create(rtb));
            using (var fs = new FileStream(path, FileMode.Create, FileAccess.Write))
            {
                enc.Save(fs);
            }
        }
    }
}
