using System.Text.Json;

namespace Holokai.Admin;

internal sealed class DashboardForm : Form
{
    private readonly ApiClient _api;
    private readonly DataGridView _grid = new() { Dock = DockStyle.Fill, ReadOnly = true, AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.Fill, BackgroundColor = Color.FromArgb(24, 25, 35), ForeColor = Color.White, AllowUserToAddRows = false };
    private string _resource = "products";

    public DashboardForm(ApiClient api)
    {
        _api = api; Text = "HOLOKAI · Panel de administración"; WindowState = FormWindowState.Maximized; BackColor = Color.FromArgb(18, 19, 27); ForeColor = Color.White;
        var layout = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 2 }; layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 56)); layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        var nav = new FlowLayoutPanel { Dock = DockStyle.Fill, BackColor = Color.FromArgb(28, 29, 42) };
        foreach (var (title, path) in new[] { ("Productos", "products"), ("Categorías", "categories"), ("Pedidos", "orders"), ("Usuarios", "users"), ("Eventos", "events"), ("Cupones", "coupons") })
        {
            var button = new Button { Text = title, AutoSize = true, Height = 40, FlatStyle = FlatStyle.Flat, ForeColor = Color.White, BackColor = Color.FromArgb(45, 39, 67) };
            button.Click += async (_, _) => { _resource = path; await LoadDataAsync(); }; nav.Controls.Add(button);
        }
        var refresh = new Button { Text = "Actualizar", AutoSize = true, Height = 40, FlatStyle = FlatStyle.Flat, ForeColor = Color.White };
        refresh.Click += async (_, _) => await LoadDataAsync(); nav.Controls.Add(refresh);
        var manage = new Button { Text = "Gestión por módulos…", AutoSize = true, Height = 40, FlatStyle = FlatStyle.Flat, ForeColor = Color.White, BackColor = Color.FromArgb(95, 55, 140) };
        manage.Click += (_, _) => new ManagementForm(_api).ShowDialog(this); nav.Controls.Add(manage);
        layout.Controls.Add(nav, 0, 0); layout.Controls.Add(_grid, 0, 1); Controls.Add(layout);
        Shown += async (_, _) => await LoadDataAsync();
    }

    private async Task LoadDataAsync()
    {
        try
        {
            var data = await _api.GetAsync($"api/v1/{_resource}/");
            var rows = new List<Dictionary<string, string>>();
            if (data.ValueKind == JsonValueKind.Array)
                foreach (var item in data.EnumerateArray())
                    rows.Add(item.EnumerateObject().ToDictionary(p => p.Name, p => p.Value.ValueKind is JsonValueKind.Object or JsonValueKind.Array ? p.Value.ToString() : p.Value.ToString()));
            _grid.DataSource = rows;
        }
        catch (Exception ex) { MessageBox.Show(this, ex.Message, "Error de API", MessageBoxButtons.OK, MessageBoxIcon.Error); }
    }
}
