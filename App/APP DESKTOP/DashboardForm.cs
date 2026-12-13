using System.Text.Json;
using System.Data;

namespace Holokai.Admin;

internal sealed class DashboardForm : Form
{
    private readonly ApiClient _api;
    private readonly Panel _contentHost = new() { Dock = DockStyle.Fill, BackColor = Color.FromArgb(11, 11, 15), Padding = new Padding(12) };
    private readonly DataGridView _grid = new() { Dock = DockStyle.Fill, ReadOnly = true, AutoSizeColumnsMode = DataGridViewAutoSizeColumnsMode.Fill, BackgroundColor = Color.FromArgb(25, 24, 35), ForeColor = Color.White, AllowUserToAddRows = false, BorderStyle = BorderStyle.None, RowHeadersVisible = false, SelectionMode = DataGridViewSelectionMode.FullRowSelect, GridColor = Color.FromArgb(48, 45, 62), EnableHeadersVisualStyles = false };
    private readonly Label _heading = new() { Text = "Panel", Font = new Font("Segoe UI", 19, FontStyle.Bold), ForeColor = Color.White, Dock = DockStyle.Fill, TextAlign = ContentAlignment.MiddleLeft };
    private readonly TextBox _search = new() { Width = 260, PlaceholderText = "Buscar en esta vista…", BackColor = Color.FromArgb(35,33,48), ForeColor = Color.White, BorderStyle = BorderStyle.FixedSingle, Margin = new Padding(4,18,8,4) };
    private string _resource = "@dashboard";
    private List<Dictionary<string, string>> _rows = [];

    public DashboardForm(ApiClient api)
    {
        _api = api; Text = "HOLOKAI · Panel de administración"; WindowState = FormWindowState.Maximized; BackColor = Color.FromArgb(11, 11, 15); ForeColor = Color.White;
        _grid.ColumnHeadersDefaultCellStyle.BackColor = Color.FromArgb(34, 31, 46); _grid.ColumnHeadersDefaultCellStyle.ForeColor = Color.White; _grid.ColumnHeadersHeight = 42; _grid.DefaultCellStyle.BackColor = Color.FromArgb(25, 24, 35); _grid.DefaultCellStyle.ForeColor = Color.White; _grid.DefaultCellStyle.SelectionBackColor = Color.FromArgb(67, 53, 96); _grid.DefaultCellStyle.SelectionForeColor = Color.White;
        var layout = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 1, BackColor = Color.FromArgb(11,11,15) }; layout.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 230)); layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
        var nav = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown, WrapContents = false, Padding = new Padding(14, 20, 12, 12), BackColor = Color.FromArgb(19, 18, 27) };
        nav.Controls.Add(new Label { Text = "HOLOKAI", Font = new Font("Segoe UI", 20, FontStyle.Bold), ForeColor = Color.FromArgb(166, 135, 255), AutoSize = true, Margin = new Padding(8, 4, 8, 28) });
        var workspace = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 2, BackColor = Color.FromArgb(11,11,15), Padding = new Padding(24,18,24,18) }; workspace.RowStyles.Add(new RowStyle(SizeType.Absolute, 82)); workspace.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        var top = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2 }; top.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100)); top.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute, 290)); var topSearch = new Panel { Dock = DockStyle.Fill }; topSearch.Controls.Add(_search); top.Controls.Add(_heading,0,0); top.Controls.Add(topSearch,1,0);
        var tablePanel = new Panel { Dock = DockStyle.Fill, BackColor = Color.FromArgb(25,24,35), Padding = new Padding(14) }; tablePanel.Controls.Add(_contentHost); workspace.Controls.Add(top,0,0); workspace.Controls.Add(tablePanel,0,1);
        _search.TextChanged += (_, _) => ApplySearch();
        foreach (var (title, path) in new[] { ("Panel", "@dashboard"), ("Pedidos", "orders"), ("Productos", "products"), ("Inventario", "@inventory"), ("Clientes", "users"), ("Categorías", "categories"), ("Análisis e informes", "@reports"), ("Promociones", "coupons"), ("Actividad", "@activity"), ("Configuración", "@settings"), ("Perfil", "@profile") })
        {
            var button = new Button { Text = "   " + title, Width = 194, Height = 42, TextAlign = ContentAlignment.MiddleLeft, FlatStyle = FlatStyle.Flat, ForeColor = Color.FromArgb(231,228,240), BackColor = Color.FromArgb(30,28,41), Margin = new Padding(0,2,0,4), Cursor = Cursors.Hand };
            button.FlatAppearance.BorderSize = 0; button.Click += async (_, _) => { if(path=="@inventory"){new ManagementForm(_api).ShowDialog(this);return;} _resource = path; _heading.Text = title; await LoadDataAsync(); }; nav.Controls.Add(button);
        }
        var refresh = new Button { Text = "Actualizar", Width = 194, Height = 40, FlatStyle = FlatStyle.Flat, ForeColor = Color.White, BackColor = Color.FromArgb(67,53,96), Margin = new Padding(0,10,0,5) };
        refresh.Click += async (_, _) => await LoadDataAsync(); nav.Controls.Add(refresh);
        var manage = new Button { Text = "Gestión avanzada…", Width = 194, Height = 40, FlatStyle = FlatStyle.Flat, ForeColor = Color.White, BackColor = Color.FromArgb(100,75,155), Margin = new Padding(0,4,0,5) };
        manage.Click += (_, _) => new ManagementForm(_api).ShowDialog(this); nav.Controls.Add(manage);
        layout.Controls.Add(nav, 0, 0); layout.Controls.Add(workspace, 1, 0); Controls.Add(layout);
        _grid.ColumnHeadersDefaultCellStyle.BackColor = Color.FromArgb(34,31,46); _grid.ColumnHeadersDefaultCellStyle.ForeColor = Color.White; _grid.ColumnHeadersHeight = 38; _grid.DefaultCellStyle.BackColor = Color.FromArgb(25,24,35); _grid.DefaultCellStyle.ForeColor = Color.White; _grid.DefaultCellStyle.SelectionBackColor = Color.FromArgb(67,53,96); _grid.DefaultCellStyle.SelectionForeColor = Color.White;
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
            var data = await _api.GetAsync($"api/v1/{_resource}/");
            _rows = new List<Dictionary<string, string>>();
            if (data.ValueKind == JsonValueKind.Array)
                foreach (var item in data.EnumerateArray())
                    _rows.Add(item.EnumerateObject().ToDictionary(p => p.Name, p => p.Value.ValueKind is JsonValueKind.Object or JsonValueKind.Array ? p.Value.ToString() : p.Value.ToString()));
            _contentHost.Controls.Clear(); _contentHost.Controls.Add(_grid); ApplySearch();
        }
        catch (Exception ex) { MessageBox.Show(this, ex.Message, "Error de API", MessageBoxButtons.OK, MessageBoxIcon.Error); }
    }

    private void ApplySearch()
    {
        var term = _search.Text.Trim();
        _grid.DataSource = ToTable(_rows.Where(row => string.IsNullOrEmpty(term) || row.Values.Any(value => value.Contains(term, StringComparison.OrdinalIgnoreCase))).ToList());
    }

    private static DataTable ToTable(IReadOnlyCollection<Dictionary<string, string>> rows)
    {
        var table = new DataTable();
        foreach (var column in rows.SelectMany(row => row.Keys).Distinct(StringComparer.Ordinal)) table.Columns.Add(column);
        foreach (var row in rows) table.Rows.Add(table.Columns.Cast<DataColumn>().Select(column => row.GetValueOrDefault(column.ColumnName, string.Empty)).ToArray());
        return table;
    }

    private static List<JsonElement> Items(JsonElement json) => json.ValueKind == JsonValueKind.Array ? json.EnumerateArray().ToList() : [];
    private static decimal Number(JsonElement item, string name) => item.TryGetProperty(name, out var value) && decimal.TryParse(value.ToString(), out var number) ? number : 0;
    private static string Value(JsonElement item, string name) => item.TryGetProperty(name, out var value) ? value.ToString() : "";
    private static Panel Metric(string title, string value, string note)
    {
        var card = new Panel { Width = 205, Height = 96, BackColor = Color.FromArgb(25,24,35), Margin = new Padding(6), Padding = new Padding(12) };
        card.Controls.Add(new Label { Text = title, ForeColor = Color.Silver, Font = new Font("Segoe UI", 9), Dock = DockStyle.Top, Height = 22 });
        card.Controls.Add(new Label { Text = value, ForeColor = Color.White, Font = new Font("Segoe UI", 19, FontStyle.Bold), Dock = DockStyle.Top, Height = 38 });
        card.Controls.Add(new Label { Text = note, ForeColor = Color.FromArgb(169,145,221), Font = new Font("Segoe UI", 8), Dock = DockStyle.Bottom, Height = 20 });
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
        var revenue = orders.Sum(order => Number(order, "total")); var lowStock = products.Count(product => Number(product, "stock") <= 5);
        var view = new TableLayoutPanel { Dock = DockStyle.Fill, BackColor = Color.FromArgb(11,11,15), ColumnCount = 1, RowCount = 3 };
        view.RowStyles.Add(new RowStyle(SizeType.Absolute, 112)); view.RowStyles.Add(new RowStyle(SizeType.Percent, 48)); view.RowStyles.Add(new RowStyle(SizeType.Percent, 52));
        var kpis = new FlowLayoutPanel { Dock = DockStyle.Fill, WrapContents = false, AutoScroll = true, BackColor = Color.FromArgb(11,11,15), Padding = new Padding(2) };
        kpis.Controls.Add(Metric("Ingresos registrados", revenue.ToString("C2"), "Importe de pedidos cargados"));
        kpis.Controls.Add(Metric("Pedidos", orders.Count.ToString(), "Pedidos cargados desde API"));
        kpis.Controls.Add(Metric("Productos", products.Count.ToString(), "Productos cargados desde API"));
        kpis.Controls.Add(Metric("Stock bajo", lowStock.ToString(), "Productos con 5 unidades o menos"));
        view.Controls.Add(kpis,0,0);
        var middle = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, BackColor = Color.FromArgb(11,11,15), Padding = new Padding(4) }; middle.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,50)); middle.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,50));
        middle.Controls.Add(ChartCard("Productos por categoría", CategoryValues(categories,products)),0,0);
        middle.Controls.Add(ChartCard("Pedidos por estado", orders.GroupBy(o=>Value(o,"status")).Select(g=>(g.Key,(decimal)g.Count())).ToList()),1,0); view.Controls.Add(middle,0,1);
        var lower = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, BackColor = Color.FromArgb(11,11,15), Padding = new Padding(4) }; lower.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,55)); lower.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,45));
        lower.Controls.Add(RecentGrid("Últimos pedidos", orders.OrderByDescending(o=>Value(o,"created_at")).Take(6).Select(o=>new Dictionary<string,string>{{"Pedido",Value(o,"order_number")},{"Cliente",Value(o,"recipient_name")},{"Total",Number(o,"total").ToString("C2")},{"Estado",Value(o,"status")}}).ToList()),0,0);
        lower.Controls.Add(RecentGrid("Alertas de inventario", products.Where(p=>Number(p,"stock")<=5).Take(8).Select(p=>new Dictionary<string,string>{{"Producto",Value(p,"name")},{"SKU",Value(p,"sku")},{"Stock",Value(p,"stock")}}).ToList()),1,0); view.Controls.Add(lower,0,2);
        _contentHost.Controls.Clear(); _contentHost.Controls.Add(view);
    }

    private static List<(string,decimal)> CategoryValues(List<JsonElement> categories,List<JsonElement> products) => categories.Select(category => (Value(category,"name"), (decimal)products.Count(product=>Value(product,"category_id")==Value(category,"id")))).ToList();
    private static Panel ChartCard(string title,List<(string,decimal)> values)
    {
        var card = new Panel { Dock = DockStyle.Fill, BackColor = Color.FromArgb(25,24,35), Margin = new Padding(5), Padding = new Padding(12) };
        card.Controls.Add(new Label { Text=title,ForeColor=Color.White,Font=new Font("Segoe UI",10,FontStyle.Bold),Dock=DockStyle.Top,Height=28 });
        var chart = new Panel { Dock=DockStyle.Fill,BackColor=Color.FromArgb(25,24,35) };
        chart.Paint += (_,e)=>{if(values.Count==0){e.Graphics.DrawString("Sin datos disponibles",SystemFonts.DefaultFont,Brushes.Silver,8,12);return;}var max=Math.Max(1,(float)values.Max(v=>v.Item2));var rowHeight=Math.Max(22,chart.Height/Math.Min(values.Count,7));for(int i=0;i<Math.Min(values.Count,7);i++){var y=i*rowHeight+4;var label=values[i].Item1.Length>16?values[i].Item1[..16]:values[i].Item1;e.Graphics.DrawString(label,SystemFonts.DefaultFont,Brushes.Gainsboro,4,y);var barX=145;var barWidth=Math.Max(2,(int)((chart.Width-barX-50)*(float)values[i].Item2/max));using var brush=new SolidBrush(Color.FromArgb(151,115,235));e.Graphics.FillRectangle(brush,barX,y+2,barWidth,14);e.Graphics.DrawString(values[i].Item2.ToString("0.##"),SystemFonts.DefaultFont,Brushes.White,barX+barWidth+5,y);}};
        card.Controls.Add(chart);return card;
    }

    private static Panel RecentGrid(string title,List<Dictionary<string,string>> rows)
    {
        var card=new Panel{Dock=DockStyle.Fill,BackColor=Color.FromArgb(25,24,35),Padding=new Padding(10),Margin=new Padding(5)};
        card.Controls.Add(new Label{Text=title,ForeColor=Color.White,Font=new Font("Segoe UI",10,FontStyle.Bold),Dock=DockStyle.Top,Height=28});
        var grid=new DataGridView{Dock=DockStyle.Fill,ReadOnly=true,AutoSizeColumnsMode=DataGridViewAutoSizeColumnsMode.Fill,BackgroundColor=Color.FromArgb(25,24,35),ForeColor=Color.White,BorderStyle=BorderStyle.None,RowHeadersVisible=false,AllowUserToAddRows=false,EnableHeadersVisualStyles=false,GridColor=Color.FromArgb(48,45,62),DataSource=ToTable(rows)};
        grid.ColumnHeadersDefaultCellStyle.BackColor=Color.FromArgb(34,31,46);grid.ColumnHeadersDefaultCellStyle.ForeColor=Color.White;grid.DefaultCellStyle.BackColor=Color.FromArgb(25,24,35);grid.DefaultCellStyle.ForeColor=Color.White;card.Controls.Add(grid);return card;
    }

    private async Task LoadReportsAsync()
    {
        var productTask=_api.GetAsync("api/v1/products/?limit=100");var orderTask=_api.GetAsync("api/v1/orders/?limit=100");var categoryTask=_api.GetAsync("api/v1/categories/?limit=100");await Task.WhenAll(productTask,orderTask,categoryTask);
        var products=Items(await productTask);var orders=Items(await orderTask);var categories=Items(await categoryTask);var rows=CategoryValues(categories,products).Select(pair=>new Dictionary<string,string>{{"Categoría",pair.Item1},{"Productos",pair.Item2.ToString()},{"Ingresos pedidos",orders.Where(o=>Value(o,"status")!="CANCELLED").Sum(o=>Number(o,"total")).ToString("C2")}}).ToList();
        _contentHost.Controls.Clear();var panel=new TableLayoutPanel{Dock=DockStyle.Fill,ColumnCount=1,RowCount=2,BackColor=Color.FromArgb(11,11,15)};panel.RowStyles.Add(new RowStyle(SizeType.Absolute,110));panel.RowStyles.Add(new RowStyle(SizeType.Percent,100));var metrics=new FlowLayoutPanel{Dock=DockStyle.Fill,WrapContents=false};metrics.Controls.Add(Metric("Ingresos cargados",orders.Sum(o=>Number(o,"total")).ToString("C2"),"Suma de pedidos consultados"));metrics.Controls.Add(Metric("Pedidos",orders.Count.ToString(),"Registros consultados"));metrics.Controls.Add(Metric("Catálogo",products.Count.ToString(),"Productos activos consultados"));panel.Controls.Add(metrics,0,0);panel.Controls.Add(RecentGrid("Productos por categoría",rows),0,1);_contentHost.Controls.Add(panel);
    }

    private async Task LoadProfileAsync()
    {
        var user=await _api.GetAsync("api/v1/users/me");_contentHost.Controls.Clear();var card=new Panel{Dock=DockStyle.Top,Height=190,BackColor=Color.FromArgb(25,24,35),Padding=new Padding(24)};
        card.Controls.Add(new Label{Text=Value(user,"first_name")+" "+Value(user,"last_name"),ForeColor=Color.White,Font=new Font("Segoe UI",18,FontStyle.Bold),AutoSize=true,Location=new Point(24,22)});
        card.Controls.Add(new Label{Text=Value(user,"email")+"\nRol: "+Value(user,"role")+"\nEstado: "+Value(user,"status"),ForeColor=Color.Gainsboro,Font=new Font("Segoe UI",10),AutoSize=true,Location=new Point(26,68)});_contentHost.Controls.Add(card);
    }

    private Task ShowNoticeAsync(string title,string message)
    {
        _contentHost.Controls.Clear();var card=new Panel{Dock=DockStyle.Top,Height=150,BackColor=Color.FromArgb(25,24,35),Padding=new Padding(20)};card.Controls.Add(new Label{Text=title,ForeColor=Color.White,Font=new Font("Segoe UI",15,FontStyle.Bold),Dock=DockStyle.Top,Height=36});card.Controls.Add(new Label{Text=message,ForeColor=Color.Gainsboro,Font=new Font("Segoe UI",10),Dock=DockStyle.Top,Height=70});_contentHost.Controls.Add(card);return Task.CompletedTask;
    }
}
