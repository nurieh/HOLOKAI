using System.Text.Json;
using System.Data;

namespace Holokai.Admin;

internal sealed class DashboardForm : Form
{
    private readonly ApiClient _api;
    private readonly Panel _contentHost = new() { Dock = DockStyle.Fill, BackColor = AdminTheme.Background, Padding = new Padding(10) };
    private readonly DataGridView _grid = new() { Dock = DockStyle.Fill, AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.Fill };
    private readonly Label _heading = new() { Text = "HOLOKAI  /  Dashboard", Font = new Font("Segoe UI", 9), ForeColor = AdminTheme.Muted, Dock = DockStyle.Fill, TextAlign = ContentAlignment.MiddleLeft };
    private readonly TextBox _search = new() { Width = 300, PlaceholderText = "Buscar en esta vista…", Margin = new Padding(4, 12, 8, 4) };
    private readonly Label _emptyState = new() { Dock = DockStyle.Fill, TextAlign = ContentAlignment.MiddleCenter, ForeColor = AdminTheme.Muted, Font = new Font("Segoe UI", 11), Visible = false };
    private readonly Button _pageAction = new() { Text = "", Width = 180, Height = 36, Visible = false, Margin = new Padding(8, 12, 0, 4) };
    private readonly List<(Button Button, string Path)> _navigation = [];
    private string _resource = "@dashboard";
    private List<Dictionary<string, string>> _rows = [];

    public DashboardForm(ApiClient api)
    {
        _api = api; Text = "HOLOKAI · Panel de administración"; WindowState = FormWindowState.Maximized; BackColor = AdminTheme.Background; ForeColor = AdminTheme.Text;
        AdminTheme.StyleGrid(_grid);
        var layout = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 1, BackColor = AdminTheme.Background };
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 218)); layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        var nav = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown, WrapContents = false, Padding = new Padding(14, 16, 12, 12), BackColor = AdminTheme.Sidebar, AutoScroll = true };
        var logoPath = Path.Combine(AppContext.BaseDirectory, "Assets", "holokai-logo.png");
        if (File.Exists(logoPath))
        {
            var logo = new PictureBox { Image = Image.FromFile(logoPath), SizeMode = PictureBoxSizeMode.Zoom, Size = new Size(164, 54), BackColor = Color.Transparent, Margin = new Padding(4, 2, 4, 0) };
            nav.Controls.Add(logo);
            nav.Controls.Add(new Label { Text = "ADMIN", Font = new Font("Segoe UI", 8, FontStyle.Bold), ForeColor = AdminTheme.Muted, AutoSize = true, Margin = new Padding(8, 0, 8, 18) });
        }
        var workspace = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 2, BackColor = AdminTheme.Background, Padding = new Padding(22, 10, 22, 18) };
        workspace.RowStyles.Add(new RowStyle(SizeType.Absolute, 58)); workspace.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        var top = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 5, BackColor = AdminTheme.Background };
        top.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100)); top.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 318)); top.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 190)); top.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 48)); top.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 58));
        AdminTheme.StyleInput(_search);
        var searchHost = new Panel { Dock = DockStyle.Fill }; _search.Location = new Point(2, 12); _search.Anchor = AnchorStyles.Top | AnchorStyles.Right; searchHost.Controls.Add(_search);
        var alerts = new Label { Text = "♧", ForeColor = AdminTheme.Muted, Font = new Font("Segoe UI Symbol", 15), Dock = DockStyle.Fill, TextAlign = ContentAlignment.MiddleCenter };
        var profile = new Label { Text = "AD", ForeColor = Color.White, BackColor = AdminTheme.Accent, Font = new Font("Segoe UI", 8, FontStyle.Bold), Size = new Size(34, 34), TextAlign = ContentAlignment.MiddleCenter, Anchor = AnchorStyles.Right, Margin = new Padding(8, 8, 8, 8) };
        AdminTheme.StyleButton(_pageAction, primary: true); _pageAction.Click += (_, _) => OpenManagement(CurrentManagementTab());
        top.Controls.Add(_heading, 0, 0); top.Controls.Add(searchHost, 1, 0); top.Controls.Add(_pageAction, 2, 0); top.Controls.Add(alerts, 3, 0); top.Controls.Add(profile, 4, 0);
        var tablePanel = new Panel { Dock = DockStyle.Fill, BackColor = AdminTheme.Background, Padding = new Padding(2) };
        _contentHost.Controls.Add(_grid); _contentHost.Controls.Add(_emptyState); _emptyState.BringToFront();
        tablePanel.Controls.Add(_contentHost); workspace.Controls.Add(top, 0, 0); workspace.Controls.Add(tablePanel, 0, 1);
        _search.TextChanged += (_, _) => ApplySearch();
        _pageAction.Click += (_, _) => OpenManagement(CurrentManagementTab());
        foreach (var (icon, title, path) in new[] { ("▦", "Dashboard", "@dashboard"), ("⬡", "Pedidos", "orders"), ("▤", "Productos", "products"), ("▣", "Inventario", "@inventory"), ("♙", "Clientes", "users"), ("◈", "Categorías", "categories"), ("⌁", "Análisis e informes", "@reports"), ("✦", "Promociones", "coupons"), ("◷", "Actividad", "@activity"), ("⚙", "Configuración", "@settings"), ("◉", "Perfil", "@profile") })
        {
            var button = new Button { Text = $"  {icon}    {title}", Width = 190, Height = 38, TextAlign = ContentAlignment.MiddleLeft, Margin = new Padding(0, 2, 0, 2) };
            AdminTheme.StyleButton(button, path == _resource); button.Click += async (_, _) => { _resource = path; _heading.Text = $"HOLOKAI  /  {title}"; ConfigurePageAction(); SelectNavigation(path); await LoadDataAsync(); }; nav.Controls.Add(button); _navigation.Add((button, path));
        }
        var refresh = new Button { Text = "↻  Actualizar", Width = 190, Height = 36, Margin = new Padding(0, 12, 0, 3) };
        AdminTheme.StyleButton(refresh); refresh.Click += async (_, _) => await LoadDataAsync(); nav.Controls.Add(refresh);
        var manage = new Button { Text = "⚙  Gestión avanzada…", Width = 190, Height = 36, Margin = new Padding(0, 3, 0, 3) };
        AdminTheme.StyleButton(manage, primary: true); manage.Click += (_, _) => OpenManagement("Productos"); nav.Controls.Add(manage);
        layout.Controls.Add(nav, 0, 0); layout.Controls.Add(workspace, 1, 0); Controls.Add(layout);
        ConfigurePageAction(); SelectNavigation(_resource);
        Shown += async (_, _) => await LoadDataAsync();
    }

    private async Task LoadDataAsync()
    {
        try
        {
            if (_resource == "@dashboard") { await LoadDashboardAsync(); return; }
            if (_resource == "@reports") { await LoadReportsAsync(); return; }
            if (_resource == "@activity") { await ShowNoticeAsync("Actividad", "La API no publica un registro de auditoría. Los eventos, pedidos y movimientos se consultan desde sus módulos respectivos."); return; }
            if (_resource == "@settings") { await ShowNoticeAsync("Configuración", "La conexión se configura al iniciar sesión. No hay un endpoint de preferencias administrativas en la API."); return; }
            if (_resource == "@profile") { await LoadProfileAsync(); return; }
            if (_resource == "@inventory") { await LoadInventoryAsync(); return; }
            _contentHost.Controls.Clear();
            _contentHost.Controls.Add(new Label { Text = "Cargando datos…", Dock = DockStyle.Fill, ForeColor = AdminTheme.Muted, TextAlign = ContentAlignment.MiddleCenter, Font = new Font("Segoe UI", 11) });
            var data = await _api.GetAsync($"api/v1/{_resource}/");
            _rows = data.ValueKind == JsonValueKind.Array ? data.EnumerateArray().Select(item => DisplayRow(_resource, item)).ToList() : [];
            _contentHost.Controls.Clear(); _contentHost.Controls.Add(_grid); _contentHost.Controls.Add(_emptyState); _emptyState.BringToFront(); ApplySearch();
        }
        catch (Exception ex) { await ShowNoticeAsync("No se pudieron cargar los datos", ex.Message); }
    }

    private void ApplySearch()
    {
        var term = _search.Text.Trim();
        var matches = _rows.Where(row => string.IsNullOrEmpty(term) || row.Values.Any(value => value.Contains(term, StringComparison.OrdinalIgnoreCase))).ToList();
        _grid.DataSource = ToTable(matches);
        _grid.Visible = matches.Count > 0;
        _emptyState.Text = matches.Count == 0
            ? term.Length > 0 ? $"No hay resultados para «{term}»." : "No hay registros en esta sección."
            : string.Empty;
        _emptyState.Visible = matches.Count == 0;
    }

    private async Task LoadInventoryAsync()
    {
        _contentHost.Controls.Clear();
        _contentHost.Controls.Add(new Label { Text = "Cargando inventario…", Dock = DockStyle.Fill, ForeColor = AdminTheme.Muted, TextAlign = ContentAlignment.MiddleCenter, Font = new Font("Segoe UI", 11) });
        try
        {
            var data = await _api.GetAsync("api/v1/products/?limit=100");
            var products = Items(data);
            var lowStock = products.Count(product => Number(product, "stock") is > 0 and <= 5);
            var outOfStock = products.Count(product => Number(product, "stock") <= 0);
            var units = products.Sum(product => Number(product, "stock"));
            var layout = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 1, RowCount = 2, BackColor = AdminTheme.Background };
            layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 112)); layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
            var metrics = new FlowLayoutPanel { Dock = DockStyle.Fill, WrapContents = false, AutoScroll = true, BackColor = AdminTheme.Background, Padding = new Padding(2) };
            metrics.Controls.Add(Metric("Productos", products.Count.ToString(), "En el catálogo"));
            metrics.Controls.Add(Metric("Stock bajo", lowStock.ToString(), "Hasta 5 unidades"));
            metrics.Controls.Add(Metric("Agotados", outOfStock.ToString(), "Sin unidades disponibles"));
            metrics.Controls.Add(Metric("Unidades totales", units.ToString("N0"), "Stock registrado"));
            layout.Controls.Add(metrics, 0, 0);
            _rows = products.Select(product => new Dictionary<string, string>
            {
                ["Producto"] = Value(product, "name"), ["SKU"] = Value(product, "sku"),
                ["Stock"] = Value(product, "stock"), ["Estado"] = Value(product, "status")
            }).ToList();
            _grid.DataSource = ToTable(_rows); _grid.Visible = _rows.Count > 0;
            _emptyState.Text = "No hay productos en el catálogo."; _emptyState.Visible = _rows.Count == 0;
            var listPanel = new Panel { Dock = DockStyle.Fill, BackColor = AdminTheme.Surface, Padding = new Padding(10) };
            var title = new Label { Text = "Stock por producto", Dock = DockStyle.Top, Height = 34, ForeColor = AdminTheme.Text, Font = new Font("Segoe UI", 11, FontStyle.Bold) };
            listPanel.Controls.Add(_grid); listPanel.Controls.Add(title);
            layout.Controls.Add(listPanel, 0, 1);
            _contentHost.Controls.Clear(); _contentHost.Controls.Add(layout); _contentHost.Controls.Add(_emptyState); _emptyState.BringToFront();
        }
        catch (Exception ex) { await ShowNoticeAsync("No se pudo cargar el inventario", ex.Message); }
    }

    private static Dictionary<string, string> DisplayRow(string resource, JsonElement item)
    {
        static string Read(JsonElement row, string property) => row.TryGetProperty(property, out var value) && value.ValueKind != JsonValueKind.Null ? value.ToString() : "—";
        static string Status(string value) => value switch
        {
            "ACTIVE" => "Activo", "INACTIVE" => "Inactivo", "BLOCKED" => "Bloqueado", "PENDING" => "Pendiente",
            "CONFIRMED" => "Confirmado", "PREPARING" => "En preparación", "SHIPPED" => "Enviado", "DELIVERED" => "Entregado",
            "CANCELLED" => "Cancelado", "DRAFT" => "Borrador", "PUBLISHED" => "Publicado", "FULL" => "Completo", "COMPLETED" => "Finalizado",
            _ => value
        };
        static string Price(string value) => decimal.TryParse(value, System.Globalization.NumberStyles.Any, System.Globalization.CultureInfo.InvariantCulture, out var amount) ? amount.ToString("C2", System.Globalization.CultureInfo.GetCultureInfo("es-ES")) : value;

        var fields = resource switch
        {
            "products" => new[] { ("id", "ID"), ("name", "Producto"), ("sku", "SKU"), ("category_id", "ID categoría"), ("price", "Precio"), ("stock", "Stock"), ("status", "Estado") },
            "orders" => new[] { ("order_number", "Pedido"), ("recipient_name", "Cliente"), ("created_at", "Fecha"), ("total", "Total"), ("status", "Estado") },
            "users" => new[] { ("first_name", "Nombre"), ("email", "Correo"), ("phone", "Teléfono"), ("role", "Rol"), ("status", "Estado") },
            "categories" => new[] { ("name", "Categoría"), ("description", "Descripción"), ("parent_id", "ID superior"), ("is_active", "Activa") },
            "coupons" => new[] { ("code", "Código"), ("description", "Descripción"), ("discount_type", "Tipo"), ("discount_value", "Descuento"), ("is_active", "Activo") },
            "events" => new[] { ("title", "Evento"), ("event_type", "Tipo"), ("event_date", "Fecha"), ("location", "Ubicación"), ("status", "Estado") },
            _ => item.EnumerateObject().Select(property => (property.Name, property.Name)).ToArray()
        };

        var result = new Dictionary<string, string>();
        foreach (var (property, label) in fields)
        {
            if (resource == "users" && property == "first_name")
            {
                var name = Read(item, "first_name"); var surname = Read(item, "last_name");
                result[label] = surname == "—" ? name : $"{name} {surname}";
                result["ID"] = Read(item, "id");
                continue;
            }
            var value = Read(item, property);
            if (property is "price" or "total" or "discount_value") value = Price(value);
            else if (property is "status" or "role") value = Status(value);
            else if (property.EndsWith("_at", StringComparison.Ordinal) && DateTime.TryParse(value, out var date)) value = date.ToString("dd/MM/yyyy HH:mm");
            else if (property == "is_active") value = value == "True" ? "Sí" : "No";
            result[label] = value;
        }
        return result;
    }

    private string CurrentManagementTab() => _resource switch
    {
        "orders" => "Pedidos", "@inventory" => "Inventario", "users" => "Usuarios", "categories" => "Categorías", "coupons" => "Cupones", _ => "Productos"
    };

    private void OpenManagement(string tab)
    {
        using var form = new ManagementForm(_api, tab);
        form.ShowDialog(this);
    }

    private void SelectNavigation(string path)
    {
        foreach (var (button, itemPath) in _navigation) AdminTheme.StyleButton(button, itemPath == path);
    }

    private void ConfigurePageAction()
    {
        var page = _resource switch
        {
            "products" => (Text: "Gestionar productos", Tab: "Productos"), "orders" => (Text: "Gestionar pedidos", Tab: "Pedidos"),
            "@inventory" => (Text: "Registrar movimiento", Tab: "Inventario"), "users" => (Text: "Gestionar usuarios", Tab: "Usuarios"),
            "categories" => (Text: "Gestionar categorías", Tab: "Categorías"), "coupons" => (Text: "Gestionar cupones", Tab: "Cupones"),
            _ => (Text: string.Empty, Tab: "Productos")
        };
        _pageAction.Text = page.Text; _pageAction.Visible = page.Text.Length > 0;
    }

    private static DataTable ToTable(IReadOnlyCollection<Dictionary<string, string>> rows)
    {
        var table = new DataTable();
        foreach (var column in rows.SelectMany(row => row.Keys).Distinct(StringComparer.Ordinal)) table.Columns.Add(column);
        foreach (var row in rows) table.Rows.Add(table.Columns.Cast<DataColumn>().Select(column => row.GetValueOrDefault(column.ColumnName, string.Empty)).ToArray());
        return table;
    }

    private static List<JsonElement> Items(JsonElement json) => json.ValueKind == JsonValueKind.Array ? json.EnumerateArray().ToList() : [];
    private static decimal Number(JsonElement item, string name) => item.TryGetProperty(name, out var value) && decimal.TryParse(value.ToString(), System.Globalization.NumberStyles.Any, System.Globalization.CultureInfo.InvariantCulture, out var number) ? number : 0;
    private static string Value(JsonElement item, string name) => item.TryGetProperty(name, out var value) ? value.ToString() : "";
    private static Panel Metric(string title, string value, string note)
    {
        var card = new Panel { Width = 205, Height = 92, BackColor = AdminTheme.Surface, Margin = new Padding(5), Padding = new Padding(11) };
        card.Controls.Add(new Label { Text = title, ForeColor = AdminTheme.Muted, Font = new Font("Segoe UI", 8), Dock = DockStyle.Top, Height = 20 });
        card.Controls.Add(new Label { Text = value, ForeColor = AdminTheme.Text, Font = new Font("Segoe UI", 17, FontStyle.Bold), Dock = DockStyle.Top, Height = 36 });
        card.Controls.Add(new Label { Text = note, ForeColor = AdminTheme.AccentHover, Font = new Font("Segoe UI", 8), Dock = DockStyle.Bottom, Height = 18 });
        return card;
    }

    private async Task LoadDashboardAsync()
    {
        var productTask = _api.GetAsync("api/v1/products/?limit=100");
        var orderTask = _api.GetAsync("api/v1/orders/?limit=100");
        var categoryTask = _api.GetAsync("api/v1/categories/?limit=100");
        var userTask = _api.GetAsync("api/v1/users/?limit=100");
        await Task.WhenAll(productTask, orderTask, categoryTask, userTask);
        var products = Items(await productTask); var orders = Items(await orderTask); var categories = Items(await categoryTask); var users = Items(await userTask);
        var revenue = orders.Sum(order => Number(order, "total")); var lowStock = products.Count(product => Number(product, "stock") is > 0 and <= 5);
        var pending = orders.Count(order => Value(order, "status") == "PENDING");
        var average = orders.Count == 0 ? 0 : revenue / orders.Count;
        var view = new TableLayoutPanel { Dock = DockStyle.Fill, BackColor = AdminTheme.Background, ColumnCount = 1, RowCount = 4, Padding = new Padding(0, 0, 0, 4) };
        view.RowStyles.Add(new RowStyle(SizeType.Absolute, 102)); view.RowStyles.Add(new RowStyle(SizeType.Percent, 39)); view.RowStyles.Add(new RowStyle(SizeType.Percent, 25)); view.RowStyles.Add(new RowStyle(SizeType.Percent, 36));
        var kpis = new FlowLayoutPanel { Dock = DockStyle.Fill, WrapContents = false, AutoScroll = true, BackColor = AdminTheme.Background, Padding = new Padding(2) };
        kpis.Controls.Add(Metric("Ingresos", revenue.ToString("C2"), "Pedidos consultados"));
        kpis.Controls.Add(Metric("Pedidos", orders.Count.ToString(), "Registros de la API"));
        kpis.Controls.Add(Metric("Pendientes", pending.ToString(), "Por confirmar"));
        kpis.Controls.Add(Metric("Ticket medio", average.ToString("C2"), "Sobre pedidos consultados"));
        kpis.Controls.Add(Metric("Clientes", users.Count.ToString(), "Cuentas consultadas"));
        kpis.Controls.Add(Metric("Stock bajo", lowStock.ToString(), "Hasta 5 unidades"));
        view.Controls.Add(kpis, 0, 0);

        var charts = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 3, BackColor = AdminTheme.Background, Padding = new Padding(2) };
        for (var i = 0; i < 3; i++) charts.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 33.333f));
        charts.Controls.Add(TrendChartCard("Evolución de ingresos", DateSeries(orders, true), false), 0, 0);
        charts.Controls.Add(TrendChartCard("Evolución de pedidos", DateSeries(orders, false), true), 1, 0);
        charts.Controls.Add(DonutChartCard("Ventas por categoría", CategoryValues(categories, products)), 2, 0);
        view.Controls.Add(charts, 0, 1);

        var middle = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, BackColor = AdminTheme.Background, Padding = new Padding(2) };
        middle.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 46)); middle.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 54));
        middle.Controls.Add(DonutChartCard("Pedidos por estado", orders.GroupBy(o => Value(o, "status")).Select(g => (StatusLabel(g.Key), (decimal)g.Count())).ToList()), 0, 0);
        middle.Controls.Add(QuickActionsCard(), 1, 0); view.Controls.Add(middle, 0, 2);

        var lower = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, BackColor = AdminTheme.Background, Padding = new Padding(2) };
        lower.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 55)); lower.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 45));
        lower.Controls.Add(RecentGrid("Últimos pedidos", orders.OrderByDescending(o => Value(o, "created_at")).Take(6).Select(o => new Dictionary<string, string> { ["Pedido"] = Value(o, "order_number"), ["Cliente"] = Value(o, "recipient_name"), ["Total"] = Number(o, "total").ToString("C2"), ["Estado"] = StatusLabel(Value(o, "status")) }).ToList()), 0, 0);
        lower.Controls.Add(RecentGrid("Alertas de inventario", products.Where(p => Number(p, "stock") <= 5).Take(8).Select(p => new Dictionary<string, string> { ["Producto"] = Value(p, "name"), ["SKU"] = Value(p, "sku"), ["Stock"] = Value(p, "stock") }).ToList()), 1, 0);
        view.Controls.Add(lower, 0, 3);
        _contentHost.Controls.Clear(); _contentHost.Controls.Add(view);
    }

    private static List<(string,decimal)> CategoryValues(List<JsonElement> categories,List<JsonElement> products) => categories.Select(category => (Value(category,"name"), (decimal)products.Count(product=>Value(product,"category_id")==Value(category,"id")))).ToList();
    private static string StatusLabel(string status) => status switch
    {
        "PENDING" => "Pendiente", "CONFIRMED" => "Confirmado", "PREPARING" => "En preparación", "SHIPPED" => "Enviado",
        "DELIVERED" => "Entregado", "CANCELLED" => "Cancelado", "ACTIVE" => "Activo", "INACTIVE" => "Inactivo", _ => status
    };

    private static List<(string, decimal)> DateSeries(List<JsonElement> orders, bool revenue)
    {
        return orders.Select(order =>
            {
                DateTime.TryParse(Value(order, "created_at"), out var date);
                return (Date: date.Date, Value: revenue ? Number(order, "total") : 1m);
            })
            .Where(item => item.Date != DateTime.MinValue)
            .GroupBy(item => item.Date)
            .OrderBy(group => group.Key)
            .TakeLast(7)
            .Select(group => (group.Key.ToString("dd/MM"), group.Sum(item => item.Value)))
            .ToList();
    }

    private static Panel TrendChartCard(string title, List<(string, decimal)> values, bool columns)
    {
        var card = new Panel { Dock = DockStyle.Fill, BackColor = AdminTheme.Surface, Margin = new Padding(4), Padding = new Padding(10) };
        card.Controls.Add(new Label { Text = title, ForeColor = AdminTheme.Text, Font = new Font("Segoe UI", 9, FontStyle.Bold), Dock = DockStyle.Top, Height = 25 });
        var chart = new Panel { Dock = DockStyle.Fill, BackColor = AdminTheme.Surface };
        chart.Paint += (_, e) =>
        {
            var g = e.Graphics; var w = chart.ClientSize.Width; var h = chart.ClientSize.Height;
            if (values.Count == 0) { g.DrawString("Sin datos disponibles", new Font("Segoe UI", 8), new SolidBrush(AdminTheme.Muted), 8, 12); return; }
            const int left = 34, right = 12, top = 14, bottom = 32;
            var graphWidth = Math.Max(1, w - left - right); var graphHeight = Math.Max(1, h - top - bottom);
            var max = Math.Max(1m, values.Max(value => value.Item2));
            using var gridPen = new Pen(AdminTheme.Border, 1);
            for (var line = 0; line < 4; line++) { var y = top + graphHeight * line / 3; g.DrawLine(gridPen, left, y, w - right, y); }
            var points = new List<PointF>();
            for (var i = 0; i < values.Count; i++)
            {
                var x = values.Count == 1 ? left + graphWidth / 2f : left + graphWidth * i / (values.Count - 1f);
                var y = top + graphHeight - graphHeight * (float)(values[i].Item2 / max);
                points.Add(new PointF(x, y));
                if (columns)
                {
                    var slot = graphWidth / (float)values.Count; var bar = Math.Max(8, slot * .48f);
                    using var brush = new SolidBrush(AdminTheme.Accent);
                    g.FillRectangle(brush, x - bar / 2, y, bar, top + graphHeight - y);
                }
                else if (values.Count == 1)
                {
                    using var brush = new SolidBrush(AdminTheme.Accent); g.FillEllipse(brush, x - 3, y - 3, 6, 6);
                }
                using var labelBrush = new SolidBrush(AdminTheme.Muted);
                var label = values[i].Item1;
                var size = g.MeasureString(label, SystemFonts.DefaultFont);
                g.DrawString(label, SystemFonts.DefaultFont, labelBrush, x - size.Width / 2, h - bottom + 7);
            }
            if (!columns && points.Count > 1)
            {
                using var line = new Pen(AdminTheme.Accent, 2); g.DrawLines(line, points.ToArray());
                using var dot = new SolidBrush(AdminTheme.AccentHover); foreach (var point in points) g.FillEllipse(dot, point.X - 3, point.Y - 3, 6, 6);
            }
        };
        card.Controls.Add(chart); return card;
    }

    private static Panel DonutChartCard(string title, List<(string, decimal)> values)
    {
        var card = new Panel { Dock = DockStyle.Fill, BackColor = AdminTheme.Surface, Margin = new Padding(4), Padding = new Padding(10) };
        card.Controls.Add(new Label { Text = title, ForeColor = AdminTheme.Text, Font = new Font("Segoe UI", 9, FontStyle.Bold), Dock = DockStyle.Top, Height = 25 });
        var chart = new Panel { Dock = DockStyle.Fill, BackColor = AdminTheme.Surface };
        var colors = new[] { AdminTheme.Accent, Color.FromArgb(54, 199, 183), Color.FromArgb(244, 187, 80), Color.FromArgb(94, 151, 235), Color.FromArgb(232, 103, 140), Color.FromArgb(134, 205, 103) };
        chart.Paint += (_, e) =>
        {
            var g = e.Graphics; var w = chart.ClientSize.Width; var h = chart.ClientSize.Height;
            if (values.Count == 0 || values.Sum(value => value.Item2) <= 0) { g.DrawString("Sin datos disponibles", new Font("Segoe UI", 8), new SolidBrush(AdminTheme.Muted), 8, 12); return; }
            var total = values.Sum(value => value.Item2); var size = Math.Min(h - 12, Math.Max(40, w * .42f)); var rect = new RectangleF(w - size - 4, (h - size) / 2f, size, size); var angle = -90f;
            for (var i = 0; i < values.Count; i++)
            {
                var sweep = (float)(360m * values[i].Item2 / total);
                using var brush = new SolidBrush(colors[i % colors.Length]); g.FillPie(brush, rect, angle, sweep); angle += sweep;
                if (i < 5)
                {
                    var y = 8 + i * 22; using var key = new SolidBrush(colors[i % colors.Length]); g.FillRectangle(key, 6, y + 3, 8, 8);
                    var label = values[i].Item1.Length > 20 ? values[i].Item1[..20] + "…" : values[i].Item1;
                    g.DrawString($"{label}  {values[i].Item2:0}", SystemFonts.DefaultFont, new SolidBrush(AdminTheme.Muted), 20, y);
                }
            }
            using var hole = new SolidBrush(AdminTheme.Surface); var inner = RectangleF.Inflate(rect, -size * .35f, -size * .35f); g.FillEllipse(hole, inner);
            using var center = new SolidBrush(AdminTheme.Text); using var format = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center };
            g.DrawString(total.ToString("0"), new Font("Segoe UI", 9, FontStyle.Bold), center, inner, format);
        };
        card.Controls.Add(chart); return card;
    }

    private Panel QuickActionsCard()
    {
        var card = new Panel { Dock = DockStyle.Fill, BackColor = AdminTheme.Surface, Margin = new Padding(4), Padding = new Padding(10) };
        card.Controls.Add(new Label { Text = "Accesos rápidos", ForeColor = AdminTheme.Text, Font = new Font("Segoe UI", 9, FontStyle.Bold), Dock = DockStyle.Top, Height = 25 });
        var actions = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.LeftToRight, WrapContents = true, Padding = new Padding(0, 7, 0, 0), BackColor = AdminTheme.Surface };
        foreach (var (label, tab) in new[] { ("Productos", "Productos"), ("Stock", "Inventario"), ("Promociones", "Cupones") })
        {
            var button = new Button { Text = label, AutoSize = true, Height = 34, Margin = new Padding(3) }; AdminTheme.StyleButton(button, primary: true);
            button.Click += (_, _) => OpenManagement(tab); actions.Controls.Add(button);
        }
        actions.Controls.Add(new Label { Text = "Las operaciones se gestionan desde sus formularios actuales.", AutoSize = true, ForeColor = AdminTheme.Muted, Font = new Font("Segoe UI", 8), Margin = new Padding(6, 12, 4, 4) });
        card.Controls.Add(actions); return card;
    }

    private static Panel ChartCard(string title,List<(string,decimal)> values)
    {
        var card = new Panel { Dock = DockStyle.Fill, BackColor = AdminTheme.Surface, Margin = new Padding(5), Padding = new Padding(12) };
        card.Controls.Add(new Label { Text=title,ForeColor=AdminTheme.Text,Font=new Font("Segoe UI",9,FontStyle.Bold),Dock=DockStyle.Top,Height=28 });
        var chart = new Panel { Dock=DockStyle.Fill,BackColor=AdminTheme.Surface };
        chart.Paint += (_,e)=>{if(values.Count==0){e.Graphics.DrawString("Sin datos disponibles",SystemFonts.DefaultFont,Brushes.Silver,8,12);return;}var max=Math.Max(1,(float)values.Max(v=>v.Item2));var rowHeight=Math.Max(22,chart.Height/Math.Min(values.Count,7));for(int i=0;i<Math.Min(values.Count,7);i++){var y=i*rowHeight+4;var label=values[i].Item1.Length>16?values[i].Item1[..16]:values[i].Item1;e.Graphics.DrawString(label,SystemFonts.DefaultFont,Brushes.Gainsboro,4,y);var barX=145;var barWidth=Math.Max(2,(int)((chart.Width-barX-50)*(float)values[i].Item2/max));using var brush=new SolidBrush(Color.FromArgb(151,115,235));e.Graphics.FillRectangle(brush,barX,y+2,barWidth,14);e.Graphics.DrawString(values[i].Item2.ToString("0.##"),SystemFonts.DefaultFont,Brushes.White,barX+barWidth+5,y);}};
        card.Controls.Add(chart);return card;
    }

    private static Panel RecentGrid(string title,List<Dictionary<string,string>> rows)
    {
        var card=new Panel{Dock=DockStyle.Fill,BackColor=AdminTheme.Surface,Padding=new Padding(10),Margin=new Padding(4)};
        card.Controls.Add(new Label{Text=title,ForeColor=AdminTheme.Text,Font=new Font("Segoe UI",9,FontStyle.Bold),Dock=DockStyle.Top,Height=26});
        var grid=new DataGridView{Dock=DockStyle.Fill,AutoSizeColumnsMode=DataGridViewAutoSizeColumnsMode.Fill,DataSource=ToTable(rows)};AdminTheme.StyleGrid(grid);card.Controls.Add(grid);return card;
    }

    private async Task LoadReportsAsync()
    {
        var productTask=_api.GetAsync("api/v1/products/?limit=100");var orderTask=_api.GetAsync("api/v1/orders/?limit=100");var categoryTask=_api.GetAsync("api/v1/categories/?limit=100");await Task.WhenAll(productTask,orderTask,categoryTask);
        var products=Items(await productTask);var orders=Items(await orderTask);var categories=Items(await categoryTask);
        var rows=categories.Select(category=>new Dictionary<string,string>{{"Categoría",Value(category,"name")},{"Productos",products.Count(p=>Value(p,"category_id")==Value(category,"id")).ToString()},{"Unidades en stock",products.Where(p=>Value(p,"category_id")==Value(category,"id")).Sum(p=>Number(p,"stock")).ToString()}}).ToList();
        _contentHost.Controls.Clear();var panel=new TableLayoutPanel{Dock=DockStyle.Fill,ColumnCount=1,RowCount=2,BackColor=AdminTheme.Background};panel.RowStyles.Add(new RowStyle(SizeType.Absolute,106));panel.RowStyles.Add(new RowStyle(SizeType.Percent,100));var metrics=new FlowLayoutPanel{Dock=DockStyle.Fill,WrapContents=false,BackColor=AdminTheme.Background};metrics.Controls.Add(Metric("Ingresos",orders.Sum(o=>Number(o,"total")).ToString("C2"),"Pedidos consultados"));metrics.Controls.Add(Metric("Pedidos",orders.Count.ToString(),"Registros de la API"));metrics.Controls.Add(Metric("Catálogo",products.Count.ToString(),"Productos consultados"));metrics.Controls.Add(Metric("Categorías",categories.Count.ToString(),"Categorías consultadas"));panel.Controls.Add(metrics,0,0);panel.Controls.Add(RecentGrid("Productos por categoría",rows),0,1);_contentHost.Controls.Add(panel);
    }

    private async Task LoadProfileAsync()
    {
        var user=await _api.GetAsync("api/v1/users/me");_contentHost.Controls.Clear();
        var profile=new Panel{Dock=DockStyle.Fill,BackColor=AdminTheme.Surface,Padding=new Padding(22),Margin=new Padding(4)};
        var initials=(Value(user,"first_name").FirstOrDefault().ToString()+Value(user,"last_name").FirstOrDefault().ToString()).ToUpperInvariant();
        profile.Controls.Add(new Label{Text=initials,ForeColor=Color.White,BackColor=AdminTheme.Accent,Font=new Font("Segoe UI",12,FontStyle.Bold),TextAlign=ContentAlignment.MiddleCenter,Size=new Size(52,52),Location=new Point(22,22)});
        profile.Controls.Add(new Label{Text=Value(user,"first_name")+" "+Value(user,"last_name"),ForeColor=AdminTheme.Text,Font=new Font("Segoe UI",15,FontStyle.Bold),AutoSize=true,Location=new Point(88,22)});
        profile.Controls.Add(new Label{Text=Value(user,"email")+"\nRol: "+Value(user,"role")+"\nEstado: "+Value(user,"status"),ForeColor=AdminTheme.Muted,Font=new Font("Segoe UI",9),AutoSize=true,Location=new Point(90,52)});
        var activity=new Panel{Dock=DockStyle.Fill,BackColor=AdminTheme.Surface,Padding=new Padding(18),Margin=new Padding(4)};
        activity.Controls.Add(new Label{Text="Actividad reciente",ForeColor=AdminTheme.Text,Font=new Font("Segoe UI",10,FontStyle.Bold),Dock=DockStyle.Top,Height=30});
        activity.Controls.Add(new Label{Text="La API no publica un registro de actividad administrativa.",ForeColor=AdminTheme.Muted,Font=new Font("Segoe UI",9),Dock=DockStyle.Top,Height=54});
        var layout=new TableLayoutPanel{Dock=DockStyle.Fill,ColumnCount=2,BackColor=AdminTheme.Background};layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,40));layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,60));layout.Controls.Add(profile,0,0);layout.Controls.Add(activity,1,0);_contentHost.Controls.Add(layout);
    }

    private Task ShowNoticeAsync(string title,string message)
    {
        _contentHost.Controls.Clear();var card=new Panel{Dock=DockStyle.Top,Height=150,BackColor=AdminTheme.Surface,Padding=new Padding(20),Margin=new Padding(4)};card.Controls.Add(new Label{Text=title,ForeColor=AdminTheme.Text,Font=new Font("Segoe UI",13,FontStyle.Bold),Dock=DockStyle.Top,Height=36});card.Controls.Add(new Label{Text=message,ForeColor=AdminTheme.Muted,Font=new Font("Segoe UI",9),Dock=DockStyle.Top,Height=70});_contentHost.Controls.Add(card);return Task.CompletedTask;
    }
}
