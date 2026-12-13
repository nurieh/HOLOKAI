namespace Holokai.Admin;

internal static class AdminTheme
{
    public static readonly Color Background = Color.FromArgb(11, 11, 15);
    public static readonly Color Sidebar = Color.FromArgb(18, 17, 26);
    public static readonly Color Surface = Color.FromArgb(25, 24, 35);
    public static readonly Color SurfaceRaised = Color.FromArgb(34, 31, 46);
    public static readonly Color Input = Color.FromArgb(19, 18, 28);
    public static readonly Color Accent = Color.FromArgb(145, 112, 244);
    public static readonly Color AccentHover = Color.FromArgb(160, 126, 255);
    public static readonly Color Text = Color.FromArgb(241, 239, 248);
    public static readonly Color Muted = Color.FromArgb(165, 160, 178);
    public static readonly Color Border = Color.FromArgb(48, 45, 62);
    public static readonly Color Danger = Color.FromArgb(112, 43, 58);

    public static void StyleButton(Button button, bool primary = false, bool danger = false)
    {
        button.FlatStyle = FlatStyle.Flat;
        button.FlatAppearance.BorderSize = 0;
        button.BackColor = danger ? Danger : primary ? Accent : SurfaceRaised;
        button.ForeColor = Text;
        button.Cursor = Cursors.Hand;
        button.Font = new Font("Segoe UI", 9, primary ? FontStyle.Bold : FontStyle.Regular);
        button.Height = Math.Max(button.Height, 34);
    }

    public static void StyleInput(TextBox input)
    {
        input.BackColor = Input;
        input.ForeColor = Text;
        input.BorderStyle = BorderStyle.FixedSingle;
        input.Font = new Font("Segoe UI", 9);
    }

    public static void StyleInput(ComboBox input)
    {
        input.BackColor = Input;
        input.ForeColor = Text;
        input.FlatStyle = FlatStyle.Flat;
        input.Font = new Font("Segoe UI", 9);
    }

    public static void StyleGrid(DataGridView grid)
    {
        grid.BackgroundColor = Surface;
        grid.ForeColor = Text;
        grid.BorderStyle = BorderStyle.None;
        grid.GridColor = Border;
        grid.RowHeadersVisible = false;
        grid.AllowUserToAddRows = false;
        grid.ReadOnly = true;
        grid.SelectionMode = DataGridViewSelectionMode.FullRowSelect;
        grid.MultiSelect = false;
        grid.EnableHeadersVisualStyles = false;
        grid.ColumnHeadersBorderStyle = DataGridViewHeaderBorderStyle.None;
        grid.ColumnHeadersHeight = 38;
        grid.ColumnHeadersDefaultCellStyle.BackColor = SurfaceRaised;
        grid.ColumnHeadersDefaultCellStyle.ForeColor = Text;
        grid.ColumnHeadersDefaultCellStyle.Font = new Font("Segoe UI", 9, FontStyle.Bold);
        grid.DefaultCellStyle.BackColor = Surface;
        grid.DefaultCellStyle.ForeColor = Text;
        grid.DefaultCellStyle.SelectionBackColor = Color.FromArgb(67, 53, 96);
        grid.DefaultCellStyle.SelectionForeColor = Color.White;
        grid.DefaultCellStyle.Padding = new Padding(6, 2, 6, 2);
        grid.AlternatingRowsDefaultCellStyle.BackColor = Color.FromArgb(29, 28, 40);
        grid.RowTemplate.Height = 32;
    }
}
