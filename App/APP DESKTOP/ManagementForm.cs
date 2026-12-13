using System.Globalization;
using System.Text.Json;
using System.Data;

namespace Holokai.Admin;

internal sealed class ManagementForm : Form
{
    private readonly ApiClient _api;
    private readonly TabControl _tabs = new() { Dock = DockStyle.Fill };

    public ManagementForm(ApiClient api, string initialTab = "Productos")
    {
        _api = api; Text = "HOLOKAI · Gestión administrativa"; Width = 1280; Height = 820; MinimumSize = new Size(980,650); StartPosition = FormStartPosition.CenterParent;
        BackColor = AdminTheme.Background; ForeColor = AdminTheme.Text;
        _tabs.Appearance = TabAppearance.Buttons; _tabs.SizeMode = TabSizeMode.Fixed; _tabs.ItemSize = new Size(132,38); _tabs.Font = new Font("Segoe UI",9,FontStyle.Bold); _tabs.DrawMode = TabDrawMode.OwnerDrawFixed;
        _tabs.DrawItem += (_,e)=>{var tab=_tabs.TabPages[e.Index];using var brush=new SolidBrush(e.Index==_tabs.SelectedIndex?AdminTheme.Accent:AdminTheme.Surface);e.Graphics.FillRectangle(brush,e.Bounds);TextRenderer.DrawText(e.Graphics,tab.Text,_tabs.Font,e.Bounds,AdminTheme.Text,TextFormatFlags.HorizontalCenter|TextFormatFlags.VerticalCenter|TextFormatFlags.EndEllipsis);};
        BuildProducts(); BuildCategories(); BuildImages(); BuildOrders(); BuildStock(); BuildEvents(); BuildEventResults(); BuildCoupons(); BuildUsers();
        _tabs.SelectedTab = _tabs.TabPages.Cast<TabPage>().FirstOrDefault(page => page.Text == initialTab) ?? _tabs.TabPages[0];
        Controls.Add(_tabs);
    }

    private (TabPage Page, FlowLayoutPanel Form) NewTab(string title)
    {
        var page = new TabPage(title) { BackColor = AdminTheme.Background, ForeColor = AdminTheme.Text, Padding = new Padding(6) };
        var form = new FlowLayoutPanel { Dock = DockStyle.Fill, AutoScroll = true, FlowDirection = FlowDirection.TopDown, WrapContents = false, Padding = new Padding(16), BackColor = AdminTheme.Background };
        var route = title switch { "Productos"=>"api/v1/products/?limit=100", "Categorías"=>"api/v1/categories/", "Pedidos"=>"api/v1/orders/?limit=100", "Eventos"=>"api/v1/events/?limit=100", "Cupones"=>"api/v1/coupons/?limit=100", "Usuarios"=>"api/v1/users/?limit=100", _=>null };
        if(route is null) page.Controls.Add(form);
        else
        {
            var split=new TableLayoutPanel{Dock=DockStyle.Fill,RowCount=2,BackColor=AdminTheme.Background,Padding=new Padding(8)};split.RowStyles.Add(new RowStyle(SizeType.Percent,46));split.RowStyles.Add(new RowStyle(SizeType.Percent,54));
            var listing=new TableLayoutPanel{Dock=DockStyle.Fill,RowCount=2,BackColor=AdminTheme.Surface,Padding=new Padding(10),Margin=new Padding(0,0,0,8)};listing.RowStyles.Add(new RowStyle(SizeType.Absolute,42));listing.RowStyles.Add(new RowStyle(SizeType.Percent,100));
            var load=new Button{Text="Actualizar listado",Width=156,Height=32,Margin=new Padding(6,4,0,4)}; AdminTheme.StyleButton(load, primary: true);
            var info=new Label{Text=title,ForeColor=AdminTheme.Muted,TextAlign=ContentAlignment.MiddleLeft,AutoSize=true,Margin=new Padding(2,8,2,2),Font=new Font("Segoe UI",9)};var bar=new FlowLayoutPanel{Dock=DockStyle.Fill,BackColor=AdminTheme.Surface};bar.Controls.Add(info);bar.Controls.Add(load);
            var grid=new DataGridView{Dock=DockStyle.Fill,AutoSizeColumnsMode=DataGridViewAutoSizeColumnsMode.Fill}; AdminTheme.StyleGrid(grid);
            load.Click+=async(_,_)=>{load.Enabled=false;try{var json=await _api.GetAsync(route);var rows=new List<Dictionary<string,string>>();if(json.ValueKind==JsonValueKind.Array)foreach(var row in json.EnumerateArray())rows.Add(row.EnumerateObject().ToDictionary(p=>p.Name,p=>p.Value.ValueKind is JsonValueKind.Object or JsonValueKind.Array?p.Value.ToString():p.Value.ToString()));grid.DataSource=ToTable(rows);info.Text=$"{title} · {rows.Count} registros";}catch(Exception ex){MessageBox.Show(this,ex.Message,"Error de API",MessageBoxButtons.OK,MessageBoxIcon.Error);}finally{load.Enabled=true;}};
            listing.Controls.Add(bar,0,0);listing.Controls.Add(grid,0,1);split.Controls.Add(listing,0,0);split.Controls.Add(form,0,1);page.Controls.Add(split);
        }
        _tabs.TabPages.Add(page); return (page, form);
    }

    private TextBox Field(FlowLayoutPanel form, string label, string value = "")
    {
        form.Controls.Add(new Label { Text = label, AutoSize = true, Margin = new Padding(4, 10, 4, 0), ForeColor = AdminTheme.Muted, Font = new Font("Segoe UI", 8) });
        var field = new TextBox { Width = 560, Text = value, Margin = new Padding(4, 3, 4, 1) }; AdminTheme.StyleInput(field); form.Controls.Add(field); return field;
    }

    private static DataTable ToTable(IReadOnlyCollection<Dictionary<string, string>> rows)
    {
        var table = new DataTable();
        foreach (var column in rows.SelectMany(row => row.Keys).Distinct(StringComparer.Ordinal)) table.Columns.Add(column);
        foreach (var row in rows) table.Rows.Add(table.Columns.Cast<DataColumn>().Select(column => row.GetValueOrDefault(column.ColumnName, string.Empty)).ToArray());
        return table;
    }

    private ComboBox Choice(FlowLayoutPanel form, string label, params string[] choices)
    {
        form.Controls.Add(new Label { Text = label, AutoSize = true, Margin = new Padding(4, 10, 4, 0), ForeColor = AdminTheme.Muted, Font = new Font("Segoe UI", 8) });
        var field = new ComboBox { Width = 560, DropDownStyle = ComboBoxStyle.DropDownList, Margin = new Padding(4, 3, 4, 1) }; AdminTheme.StyleInput(field);
        field.Items.AddRange(choices); field.SelectedIndex = 0; form.Controls.Add(field); return field;
    }

    private void Actions(FlowLayoutPanel form, params (string Caption, Func<Task> Run)[] actions)
    {
        var row = new FlowLayoutPanel { AutoSize = true, Margin = new Padding(0, 18, 0, 10) };
        foreach (var action in actions)
        {
            var danger = action.Caption.Contains("Eliminar", StringComparison.OrdinalIgnoreCase) || action.Caption.Contains("Desactivar", StringComparison.OrdinalIgnoreCase);
            var primary = action.Caption.Contains("Crear", StringComparison.OrdinalIgnoreCase) || action.Caption.Contains("Registrar", StringComparison.OrdinalIgnoreCase) || action.Caption.Contains("Guardar", StringComparison.OrdinalIgnoreCase) || action.Caption.Contains("Actualizar", StringComparison.OrdinalIgnoreCase);
            var button = new Button { Text = action.Caption, AutoSize = true, Height = 36, Margin = new Padding(3) }; AdminTheme.StyleButton(button, primary, danger);
            button.Click += async (_, _) =>
            {
                button.Enabled = false;
                try { await RunActionAsync(action.Run); }
                finally { if (!IsDisposed) button.Enabled = true; }
            };
            row.Controls.Add(button);
        }
        form.Controls.Add(row);
    }

    private async Task RunActionAsync(Func<Task> action)
    {
        try { await action(); }
        catch (Exception ex) { MessageBox.Show(this, ex.Message, "No se pudo completar la operación", MessageBoxButtons.OK, MessageBoxIcon.Error); }
    }

    private static int Int(TextBox field, string name, bool optional = false)
    {
        if (optional && string.IsNullOrWhiteSpace(field.Text)) return 0;
        if (!int.TryParse(field.Text, out var value) || value <= 0) throw new InvalidOperationException($"{name} debe ser un entero positivo.");
        return value;
    }

    private static JsonElement Json(object value) => JsonSerializer.SerializeToElement(value);
    private Task<JsonElement> Send(HttpMethod method, string path, object? body = null) => _api.SendAsync(method, path, body);
    private static string Sku(TextBox field)
    {
        var value = field.Text.Trim().ToUpperInvariant();
        if (value.Length == 0) throw new InvalidOperationException("El SKU es obligatorio.");
        return value;
    }

    private void BuildProducts()
    {
        var (_, form) = NewTab("Productos"); var id = Field(form, "ID (para editar/desactivar)"); var category = Field(form, "ID de categoría");
        var name = Field(form, "Nombre"); var sku = Field(form, "SKU"); var description = Field(form, "Descripción");
        var price = Field(form, "Precio (€)"); var stock = Field(form, "Stock inicial");
        object Product(bool create) => create
            ? new { category_id = Int(category, "Categoría"), name = name.Text.Trim(), sku = Sku(sku), description = description.Text.Trim(), price = Decimal.Parse(price.Text, CultureInfo.InvariantCulture), stock = string.IsNullOrWhiteSpace(stock.Text) ? 0 : int.Parse(stock.Text), status = "ACTIVE", is_featured = false, is_new = false }
            : new { category_id = Int(category, "Categoría"), name = name.Text.Trim(), sku = Sku(sku), description = description.Text.Trim(), price = Decimal.Parse(price.Text, CultureInfo.InvariantCulture) };
        async Task LoadProductAsync()
        {
            var product = await _api.GetAsync($"api/v1/products/{Int(id, "ID de producto")}");
            category.Text = product.GetProperty("category_id").ToString();
            name.Text = product.GetProperty("name").GetString() ?? string.Empty;
            sku.Text = product.GetProperty("sku").GetString() ?? string.Empty;
            description.Text = product.TryGetProperty("description", out var descriptionValue) && descriptionValue.ValueKind == JsonValueKind.String
                ? descriptionValue.GetString() ?? string.Empty
                : string.Empty;
            price.Text = product.GetProperty("price").ToString();
            stock.Text = product.GetProperty("stock").ToString();
        }
        Actions(form,
            ("Cargar producto por ID", LoadProductAsync),
            ("Crear producto", async () =>
            {
                var created = await Send(HttpMethod.Post, "api/v1/products/", Product(true));
                var createdId = created.TryGetProperty("id", out var idValue) ? idValue.ToString() : "?";
                var createdSku = created.TryGetProperty("sku", out var skuValue) ? skuValue.GetString() : Sku(sku);
                MessageBox.Show(this, $"Producto creado.\nID: {createdId}\nSKU: {createdSku}", "Alta completada", MessageBoxButtons.OK, MessageBoxIcon.Information);
                name.Clear(); sku.Clear(); description.Clear(); price.Clear(); stock.Clear();
            }),
            ("Guardar cambios", async () =>
            {
                var productId = Int(id, "ID de producto");
                await Send(HttpMethod.Put, $"api/v1/products/{productId}", Product(false));
                MessageBox.Show(this, $"Se guardaron los cambios del producto {productId}.", "Producto actualizado", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }),
            ("Desactivar", () => Send(HttpMethod.Delete, $"api/v1/products/{Int(id, "ID de producto")}")));
    }

    private void BuildCategories()
    {
        var (_, form) = NewTab("Categorías"); var id = Field(form, "ID (para editar/desactivar)"); var name = Field(form, "Nombre");
        var description = Field(form, "Descripción"); var image = Field(form, "URL de imagen (opcional)"); var parent = Field(form, "ID de categoría superior (opcional)");
        object Category(bool update) => new { name = name.Text.Trim(), description = description.Text.Trim(), image_url = image.Text.Trim().Length == 0 ? null : image.Text.Trim(), parent_id = string.IsNullOrWhiteSpace(parent.Text) ? (int?)null : int.Parse(parent.Text) };
        async Task LoadCategoryAsync()
        {
            var category = await _api.GetAsync($"api/v1/categories/{Int(id, "ID de categoría")}");
            name.Text = category.GetProperty("name").GetString() ?? string.Empty;
            description.Text = category.TryGetProperty("description", out var descriptionValue) && descriptionValue.ValueKind == JsonValueKind.String ? descriptionValue.GetString() ?? string.Empty : string.Empty;
            image.Text = category.TryGetProperty("image_url", out var imageValue) && imageValue.ValueKind == JsonValueKind.String ? imageValue.GetString() ?? string.Empty : string.Empty;
            parent.Text = category.TryGetProperty("parent_id", out var parentValue) && parentValue.ValueKind != JsonValueKind.Null ? parentValue.ToString() : string.Empty;
        }
        Actions(form,
            ("Cargar categoría por ID", LoadCategoryAsync),
            ("Crear categoría", () => Send(HttpMethod.Post, "api/v1/categories/", Category(false))),
            ("Guardar cambios", () => Send(HttpMethod.Put, $"api/v1/categories/{Int(id, "ID de categoría")}", Category(true))),
            ("Desactivar", () => Send(HttpMethod.Delete, $"api/v1/categories/{Int(id, "ID de categoría")}")));
    }

    private void BuildImages()
    {
        var (_, form) = NewTab("Imágenes"); var product = Field(form, "ID de producto"); var id = Field(form, "ID de imagen (para editar/eliminar)");
        var url = Field(form, "URL de imagen"); var position = Field(form, "Posición (0 o superior)"); var main = new CheckBox { Text = "Imagen principal", AutoSize = true, ForeColor = Color.White }; form.Controls.Add(main);
        object Image() => new { image_url = url.Text.Trim(), is_main = main.Checked, position = string.IsNullOrWhiteSpace(position.Text) ? 0 : int.Parse(position.Text) };
        Actions(form,
            ("Consultar imágenes del producto", async () =>
            {
                var images = await _api.GetAsync($"api/v1/products/{Int(product, "ID de producto")}/images/");
                MessageBox.Show(this, images.ToString(), "Imágenes del producto", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }),
            ("Cargar imagen por ID", async () =>
            {
                var image = await _api.GetAsync($"api/v1/products/{Int(product, "ID de producto")}/images/{Int(id, "ID de imagen")}");
                url.Text = image.GetProperty("image_url").GetString() ?? string.Empty;
                position.Text = image.GetProperty("position").ToString();
                main.Checked = image.GetProperty("is_main").GetBoolean();
            }),
            ("Añadir imagen", () => Send(HttpMethod.Post, $"api/v1/products/{Int(product, "ID de producto")}/images/", Image())),
            ("Actualizar imagen", () => Send(HttpMethod.Put, $"api/v1/products/{Int(product, "ID de producto")}/images/{Int(id, "ID de imagen")}", Image())),
            ("Eliminar imagen", () => Send(HttpMethod.Delete, $"api/v1/products/{Int(product, "ID de producto")}/images/{Int(id, "ID de imagen")}")));
    }

    private void BuildOrders()
    {
        var (_, form) = NewTab("Pedidos"); var id = Field(form, "ID de pedido");
        var state = Choice(form, "Nuevo estado", "CONFIRMED", "PREPARING", "SHIPPED", "DELIVERED");
        Actions(form,
            ("Consultar pedido y detalles", async () =>
            {
                var order = await _api.GetAsync($"api/v1/orders/{Int(id, "ID de pedido")}");
                if (order.TryGetProperty("status", out var statusValue)) state.SelectedItem = statusValue.GetString();
                MessageBox.Show(this, order.ToString(), "Pedido", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }),
            ("Actualizar estado", () => Send(HttpMethod.Put, $"api/v1/orders/{Int(id, "ID de pedido")}", new { status = state.Text })));
    }

    private void BuildStock()
    {
        var (_, form) = NewTab("Inventario"); var product = Field(form, "ID de producto"); var movement = Choice(form, "Tipo de movimiento", "ENTRY", "ADJUSTMENT");
        var quantity = Field(form, "Unidades (en ajuste se calcula desde el stock final)"); var newStock = Field(form, "Stock final (obligatorio en ajuste)"); var reason = Field(form, "Motivo");
        Actions(form,
            ("Consultar movimientos", async () =>
            {
                var rows = await _api.GetAsync($"api/v1/admin/products/{Int(product, "ID de producto")}/stock-movements");
                MessageBox.Show(this, rows.ToString(), "Movimientos de stock", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }),
            ("Registrar movimiento", () =>
        {
            var body = new Dictionary<string, object?> { ["product_id"] = Int(product, "ID de producto"), ["movement_type"] = movement.Text, ["quantity"] = movement.Text == "ADJUSTMENT" ? 1 : Int(quantity, "Unidades"), ["reason"] = reason.Text.Trim() };
            if (movement.Text == "ADJUSTMENT") body["new_stock"] = int.Parse(newStock.Text);
            return Send(HttpMethod.Post, "api/v1/admin/stock-movements", body);
        }));
    }

    private void BuildEvents()
    {
        var (_, form) = NewTab("Eventos"); var id = Field(form, "ID (vacío para crear)"); var title = Field(form, "Título"); var location = Field(form, "Ubicación");
        var date = Field(form, "Fecha ISO 8601", DateTime.Now.AddDays(1).ToString("yyyy-MM-ddTHH:mm:ss")); var capacity = Field(form, "Aforo");
        var type = Choice(form, "Tipo", "TOURNAMENT", "RELEASE", "CASUAL", "WORKSHOP", "SPECIAL"); var fee = Field(form, "Precio de inscripción (€)", "0");
        var status = Choice(form, "Estado (al editar)", "DRAFT", "PUBLISHED", "FULL", "CANCELLED", "COMPLETED");
        async Task LoadEventAsync()
        {
            var eventData = await _api.GetAsync($"api/v1/events/{Int(id, "ID de evento")}");
            title.Text = eventData.GetProperty("title").GetString() ?? string.Empty;
            location.Text = eventData.GetProperty("location").GetString() ?? string.Empty;
            date.Text = eventData.GetProperty("event_date").GetDateTime().ToString("yyyy-MM-ddTHH:mm:ss", CultureInfo.InvariantCulture);
            capacity.Text = eventData.GetProperty("max_participants").ToString();
            fee.Text = eventData.GetProperty("entry_fee").ToString();
            type.SelectedItem = eventData.GetProperty("event_type").GetString();
            status.SelectedItem = eventData.GetProperty("status").GetString();
        }
        Actions(form,
            ("Cargar evento por ID", LoadEventAsync),
            ("Crear borrador", () => Send(HttpMethod.Post, "api/v1/events/", new { title = title.Text.Trim(), location = location.Text.Trim(), event_date = date.Text.Trim(), max_participants = Int(capacity, "Aforo"), entry_fee = Decimal.Parse(fee.Text, CultureInfo.InvariantCulture), event_type = type.Text })),
            ("Actualizar evento", () => Send(HttpMethod.Put, $"api/v1/events/{Int(id, "ID de evento")}", new { title = title.Text.Trim(), location = location.Text.Trim(), event_date = date.Text.Trim(), max_participants = Int(capacity, "Aforo"), entry_fee = Decimal.Parse(fee.Text, CultureInfo.InvariantCulture), event_type = type.Text, status = status.Text })));
        var registrations = new Button { Text = "Consultar inscripciones", AutoSize = true, Height = 36 };
        registrations.Click += async (_, _) => await RunActionAsync(async () =>
        {
            var rows = await Send(HttpMethod.Get, $"api/v1/events/{Int(id, "ID de evento")}/registrations");
            MessageBox.Show(this, rows.ToString(), "Inscripciones", MessageBoxButtons.OK, MessageBoxIcon.Information);
        });
        form.Controls.Add(registrations);
    }

    private void BuildEventResults()
    {
        var (_, form) = NewTab("Resultados de eventos"); var eventId = Field(form, "ID de evento"); var userId = Field(form, "ID de usuario participante");
        var position = Field(form, "Posición"); var points = Field(form, "Puntos", "0"); var prize = Field(form, "Premio (opcional)"); var notes = Field(form, "Observaciones (opcional)");
        Dictionary<string, object?> Result() => new() { ["user_id"] = Int(userId, "ID de usuario"), ["position"] = Int(position, "Posición"), ["points"] = Decimal.Parse(points.Text, CultureInfo.InvariantCulture), ["prize"] = string.IsNullOrWhiteSpace(prize.Text) ? null : prize.Text.Trim(), ["notes"] = string.IsNullOrWhiteSpace(notes.Text) ? null : notes.Text.Trim() };
        var resultId = Field(form, "ID de resultado (para actualizar)");
        Actions(form,
            ("Registrar resultado", () => Send(HttpMethod.Post, $"api/v1/admin/events/{Int(eventId, "ID de evento")}/results", Result())),
            ("Actualizar resultado", async () =>
            {
                var result = Result();
                result.Remove("user_id");
                await Send(HttpMethod.Patch, $"api/v1/admin/events/{Int(eventId, "ID de evento")}/results/{Int(resultId, "ID de resultado")}", result);
            }));
    }

    private void BuildCoupons()
    {
        var (_, form) = NewTab("Cupones"); var id = Field(form, "ID (para editar/desactivar)"); var code = Field(form, "Código");
        var description = Field(form, "Descripción (opcional)"); var type = Choice(form, "Tipo de descuento", "PERCENTAGE", "FIXED");
        var value = Field(form, "Valor del descuento"); var minimum = Field(form, "Compra mínima (€)", "0"); var maxUses = Field(form, "Máximo de usos (opcional)");
        var startDate = Field(form, "Válido desde (ISO 8601, opcional)"); var endDate = Field(form, "Válido hasta (ISO 8601, opcional)");
        var active = Choice(form, "Activo", "true", "false");
        DateTime? DateValue(TextBox field) => string.IsNullOrWhiteSpace(field.Text) ? null : DateTime.Parse(field.Text, CultureInfo.InvariantCulture, DateTimeStyles.RoundtripKind);
        object Coupon() => new { code = code.Text.Trim(), description = string.IsNullOrWhiteSpace(description.Text) ? null : description.Text.Trim(), discount_type = type.Text, discount_value = Decimal.Parse(value.Text, CultureInfo.InvariantCulture), min_purchase = Decimal.Parse(minimum.Text, CultureInfo.InvariantCulture), max_uses = string.IsNullOrWhiteSpace(maxUses.Text) ? (int?)null : int.Parse(maxUses.Text), start_date = DateValue(startDate), end_date = DateValue(endDate), is_active = active.Text == "true" };
        async Task LoadCouponAsync()
        {
            var coupon = await _api.GetAsync($"api/v1/coupons/{Int(id, "ID de cupón")}");
            code.Text = coupon.GetProperty("code").GetString() ?? string.Empty;
            description.Text = coupon.TryGetProperty("description", out var descriptionValue) && descriptionValue.ValueKind == JsonValueKind.String ? descriptionValue.GetString() ?? string.Empty : string.Empty;
            type.SelectedItem = coupon.GetProperty("discount_type").GetString();
            value.Text = coupon.GetProperty("discount_value").ToString();
            minimum.Text = coupon.GetProperty("min_purchase").ToString();
            maxUses.Text = coupon.TryGetProperty("max_uses", out var maxValue) && maxValue.ValueKind != JsonValueKind.Null ? maxValue.ToString() : string.Empty;
            startDate.Text = coupon.TryGetProperty("start_date", out var startValue) && startValue.ValueKind == JsonValueKind.String ? startValue.GetDateTime().ToString("yyyy-MM-ddTHH:mm:ss", CultureInfo.InvariantCulture) : string.Empty;
            endDate.Text = coupon.TryGetProperty("end_date", out var endValue) && endValue.ValueKind == JsonValueKind.String ? endValue.GetDateTime().ToString("yyyy-MM-ddTHH:mm:ss", CultureInfo.InvariantCulture) : string.Empty;
            active.SelectedItem = coupon.GetProperty("is_active").GetBoolean() ? "true" : "false";
        }
        Actions(form,
            ("Cargar cupón por ID", LoadCouponAsync),
            ("Crear cupón", () => Send(HttpMethod.Post, "api/v1/coupons/", Coupon())),
            ("Guardar cambios", () => Send(HttpMethod.Put, $"api/v1/coupons/{Int(id, "ID de cupón")}", Coupon())),
            ("Desactivar", () => Send(HttpMethod.Delete, $"api/v1/coupons/{Int(id, "ID de cupón")}")));
    }

    private void BuildUsers()
    {
        var (_, form) = NewTab("Usuarios"); var id = Field(form, "ID de usuario");
        var status = Choice(form, "Estado", "ACTIVE", "INACTIVE", "BLOCKED"); var role = Choice(form, "Rol", "CUSTOMER", "ADMIN");
        Actions(form,
            ("Consultar usuario y cargar permisos", async () =>
            {
                var user = await _api.GetAsync($"api/v1/users/{Int(id, "ID de usuario")}");
                status.SelectedItem = user.GetProperty("status").GetString();
                role.SelectedItem = user.GetProperty("role").GetString();
                MessageBox.Show(this,
                    $"{user.GetProperty("first_name").GetString()} · {user.GetProperty("email").GetString()}\n" +
                    $"Teléfono: {(user.TryGetProperty("phone", out var phoneValue) && phoneValue.ValueKind == JsonValueKind.String ? phoneValue.GetString() : "—")}\n" +
                    $"Rol: {role.Text} · Estado: {status.Text}",
                    "Usuario", MessageBoxButtons.OK, MessageBoxIcon.Information);
            }),
            ("Guardar rol y estado", () => Send(HttpMethod.Put, $"api/v1/users/{Int(id, "ID de usuario")}", new { status = status.Text, role = role.Text })),
            ("Desactivar cuenta", () => Send(HttpMethod.Delete, $"api/v1/users/{Int(id, "ID de usuario")}")));
    }
}
