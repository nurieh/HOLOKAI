using System.Globalization;
using System.Text.Json;

namespace Holokai.Admin;

internal sealed class ManagementForm : Form
{
    private readonly ApiClient _api;
    private readonly TabControl _tabs = new() { Dock = DockStyle.Fill };

    public ManagementForm(ApiClient api)
    {
        _api = api; Text = "HOLOKAI · Gestión administrativa"; Width = 900; Height = 680; StartPosition = FormStartPosition.CenterParent;
        BackColor = Color.FromArgb(18, 19, 27); ForeColor = Color.White;
        BuildProducts(); BuildCategories(); BuildImages(); BuildOrders(); BuildStock(); BuildEvents(); BuildEventResults(); BuildCoupons(); BuildUsers();
        Controls.Add(_tabs);
    }

    private (TabPage Page, FlowLayoutPanel Form) NewTab(string title)
    {
        var page = new TabPage(title) { BackColor = Color.FromArgb(18, 19, 27), ForeColor = Color.White };
        var form = new FlowLayoutPanel { Dock = DockStyle.Fill, AutoScroll = true, FlowDirection = FlowDirection.TopDown, WrapContents = false, Padding = new Padding(18) };
        page.Controls.Add(form); _tabs.TabPages.Add(page); return (page, form);
    }

    private TextBox Field(FlowLayoutPanel form, string label, string value = "")
    {
        form.Controls.Add(new Label { Text = label, AutoSize = true, Margin = new Padding(4, 10, 4, 0), ForeColor = Color.Gainsboro });
        var field = new TextBox { Width = 560, Text = value }; form.Controls.Add(field); return field;
    }

    private ComboBox Choice(FlowLayoutPanel form, string label, params string[] choices)
    {
        form.Controls.Add(new Label { Text = label, AutoSize = true, Margin = new Padding(4, 10, 4, 0), ForeColor = Color.Gainsboro });
        var field = new ComboBox { Width = 560, DropDownStyle = ComboBoxStyle.DropDownList };
        field.Items.AddRange(choices); field.SelectedIndex = 0; form.Controls.Add(field); return field;
    }

    private void Actions(FlowLayoutPanel form, params (string Caption, Func<Task> Run)[] actions)
    {
        var row = new FlowLayoutPanel { AutoSize = true, Margin = new Padding(0, 18, 0, 10) };
        foreach (var action in actions)
        {
            var button = new Button { Text = action.Caption, AutoSize = true, Height = 36, BackColor = Color.FromArgb(66, 52, 94), ForeColor = Color.White, FlatStyle = FlatStyle.Flat };
            button.Click += async (_, _) => await RunActionAsync(action.Run); row.Controls.Add(button);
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

    private void BuildProducts()
    {
        var (_, form) = NewTab("Productos"); var id = Field(form, "ID (para editar/desactivar)"); var category = Field(form, "ID de categoría");
        var name = Field(form, "Nombre"); var sku = Field(form, "SKU"); var description = Field(form, "Descripción");
        var price = Field(form, "Precio (€)"); var stock = Field(form, "Stock inicial");
        object Product(bool create) => create
            ? new { category_id = Int(category, "Categoría"), name = name.Text.Trim(), sku = sku.Text.Trim(), description = description.Text.Trim(), price = Decimal.Parse(price.Text, CultureInfo.InvariantCulture), stock = string.IsNullOrWhiteSpace(stock.Text) ? 0 : int.Parse(stock.Text), status = "ACTIVE", is_featured = false, is_new = false }
            : new { category_id = Int(category, "Categoría"), name = name.Text.Trim(), sku = sku.Text.Trim(), description = description.Text.Trim(), price = Decimal.Parse(price.Text, CultureInfo.InvariantCulture) };
        Actions(form,
            ("Crear producto", () => Send(HttpMethod.Post, "api/v1/products/", Product(true))),
            ("Guardar cambios", () => Send(HttpMethod.Put, $"api/v1/products/{Int(id, "ID de producto")}", Product(false))),
            ("Desactivar", () => Send(HttpMethod.Delete, $"api/v1/products/{Int(id, "ID de producto")}")));
    }

    private void BuildCategories()
    {
        var (_, form) = NewTab("Categorías"); var id = Field(form, "ID (para editar/desactivar)"); var name = Field(form, "Nombre");
        var description = Field(form, "Descripción"); var image = Field(form, "URL de imagen (opcional)"); var parent = Field(form, "ID de categoría superior (opcional)");
        object Category(bool update) => new { name = name.Text.Trim(), description = description.Text.Trim(), image_url = image.Text.Trim().Length == 0 ? null : image.Text.Trim(), parent_id = string.IsNullOrWhiteSpace(parent.Text) ? (int?)null : int.Parse(parent.Text) };
        Actions(form,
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
            ("Añadir imagen", () => Send(HttpMethod.Post, $"api/v1/products/{Int(product, "ID de producto")}/images/", Image())),
            ("Actualizar imagen", () => Send(HttpMethod.Put, $"api/v1/products/{Int(product, "ID de producto")}/images/{Int(id, "ID de imagen")}", Image())),
            ("Eliminar imagen", () => Send(HttpMethod.Delete, $"api/v1/products/{Int(product, "ID de producto")}/images/{Int(id, "ID de imagen")}")));
    }

    private void BuildOrders()
    {
        var (_, form) = NewTab("Pedidos"); var id = Field(form, "ID de pedido");
        var state = Choice(form, "Nuevo estado", "CONFIRMED", "PREPARING", "SHIPPED", "DELIVERED");
        Actions(form, ("Actualizar estado", () => Send(HttpMethod.Put, $"api/v1/orders/{Int(id, "ID de pedido")}", new { status = state.Text })));
    }

    private void BuildStock()
    {
        var (_, form) = NewTab("Inventario"); var product = Field(form, "ID de producto"); var movement = Choice(form, "Tipo de movimiento", "ENTRY", "ADJUSTMENT");
        var quantity = Field(form, "Unidades (en ajuste se calcula desde el stock final)"); var newStock = Field(form, "Stock final (obligatorio en ajuste)"); var reason = Field(form, "Motivo");
        Actions(form, ("Registrar movimiento", () =>
        {
            var body = new Dictionary<string, object?> { ["product_id"] = Int(product, "ID de producto"), ["movement_type"] = movement.Text, ["quantity"] = movement.Text == "ADJUSTMENT" ? 1 : Int(quantity, "Unidades"), ["reason"] = reason.Text.Trim() };
            if (movement.Text == "ADJUSTMENT") body["new_stock"] = int.Parse(newStock.Text);
            return Send(HttpMethod.Post, "api/v1/stock-movements", body);
        }));
    }

    private void BuildEvents()
    {
        var (_, form) = NewTab("Eventos"); var id = Field(form, "ID (vacío para crear)"); var title = Field(form, "Título"); var location = Field(form, "Ubicación");
        var date = Field(form, "Fecha ISO 8601", DateTime.Now.AddDays(1).ToString("yyyy-MM-ddTHH:mm:ss")); var capacity = Field(form, "Aforo");
        var type = Choice(form, "Tipo", "TOURNAMENT", "RELEASE", "CASUAL", "WORKSHOP", "SPECIAL"); var fee = Field(form, "Precio de inscripción (€)", "0");
        var status = Choice(form, "Estado (al editar)", "DRAFT", "PUBLISHED", "FULL", "CANCELLED", "COMPLETED");
        Actions(form,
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
        Actions(form,
            ("Registrar resultado", () => Send(HttpMethod.Post, $"api/v1/events/{Int(eventId, "ID de evento")}/results", Result())),
            ("Actualizar resultado", async () =>
            {
                var result = Result();
                result.Remove("user_id");
                await Send(HttpMethod.Patch, $"api/v1/events/{Int(eventId, "ID de evento")}/results/{Int(userId, "ID de usuario")}", result);
            }));
    }

    private void BuildCoupons()
    {
        var (_, form) = NewTab("Cupones"); var id = Field(form, "ID (para editar/desactivar)"); var code = Field(form, "Código");
        var type = Choice(form, "Tipo de descuento", "PERCENTAGE", "FIXED"); var value = Field(form, "Valor del descuento"); var minimum = Field(form, "Compra mínima (€)", "0");
        var maxUses = Field(form, "Máximo de usos (opcional)");
        object Coupon() => new { code = code.Text.Trim(), discount_type = type.Text, discount_value = Decimal.Parse(value.Text, CultureInfo.InvariantCulture), min_purchase = Decimal.Parse(minimum.Text, CultureInfo.InvariantCulture), max_uses = string.IsNullOrWhiteSpace(maxUses.Text) ? (int?)null : int.Parse(maxUses.Text), is_active = true };
        Actions(form,
            ("Crear cupón", () => Send(HttpMethod.Post, "api/v1/coupons/", Coupon())),
            ("Guardar cambios", () => Send(HttpMethod.Put, $"api/v1/coupons/{Int(id, "ID de cupón")}", Coupon())),
            ("Desactivar", () => Send(HttpMethod.Delete, $"api/v1/coupons/{Int(id, "ID de cupón")}")));
    }

    private void BuildUsers()
    {
        var (_, form) = NewTab("Usuarios"); var id = Field(form, "ID de usuario");
        var status = Choice(form, "Estado", "ACTIVE", "INACTIVE", "BLOCKED"); var role = Choice(form, "Rol", "CUSTOMER", "ADMIN");
        Actions(form,
            ("Guardar rol y estado", () => Send(HttpMethod.Put, $"api/v1/users/{Int(id, "ID de usuario")}", new { status = status.Text, role = role.Text })),
            ("Desactivar cuenta", () => Send(HttpMethod.Delete, $"api/v1/users/{Int(id, "ID de usuario")}")));
    }
}
