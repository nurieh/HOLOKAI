namespace Holokai.Admin;

internal sealed class LoginForm : Form
{
    private readonly TextBox _url = new() { Text = Environment.GetEnvironmentVariable("HOLOKAI_API_URL") ?? "http://127.0.0.1:8000", Width = 320 };
    private readonly TextBox _email = new() { Width = 320, PlaceholderText = "Correo del administrador" };
    private readonly TextBox _password = new() { Width = 320, UseSystemPasswordChar = true, PlaceholderText = "Contraseña" };

    public LoginForm()
    {
        Text = "HOLOKAI · Administración"; BackColor = Color.FromArgb(11, 11, 15); ForeColor = Color.White;
        Width = 900; Height = 700; MinimumSize = new Size(760, 600); StartPosition = FormStartPosition.CenterScreen;
        var layout = new TableLayoutPanel { Dock = DockStyle.Fill, RowCount = 3, BackColor = Color.FromArgb(11,11,15), Padding = new Padding(12) };
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 24)); layout.RowStyles.Add(new RowStyle(SizeType.Percent, 64)); layout.RowStyles.Add(new RowStyle(SizeType.Percent, 12));
        var brand = new Panel { Dock = DockStyle.Fill, BackColor = Color.FromArgb(11,11,15) };
        var logoPath = Path.Combine(AppContext.BaseDirectory, "Assets", "holokai-logo.png");
        if (File.Exists(logoPath)) { var logo = new PictureBox { Image = Image.FromFile(logoPath), SizeMode = PictureBoxSizeMode.Zoom, Size = new Size(132,70), BackColor = Color.Transparent }; brand.Controls.Add(logo); brand.Resize += (_,_) => logo.Location = new Point((brand.ClientSize.Width-logo.Width)/2,(brand.ClientSize.Height-logo.Height)/2); }
        var card = new Panel { Size = new Size(360,370), BackColor = Color.FromArgb(25,24,35), Padding = new Padding(24) };
        var center = new Panel { Dock = DockStyle.Fill, BackColor = Color.FromArgb(11,11,15) }; center.Controls.Add(card); center.Resize += (_,_) => card.Location = new Point((center.ClientSize.Width-card.Width)/2,(center.ClientSize.Height-card.Height)/2);
        card.Controls.Add(new Label { Text = "WELCOME BACK", Location = new Point(24,18), AutoSize = true, ForeColor = Color.FromArgb(171,139,255), Font = new Font("Segoe UI",8,FontStyle.Bold) });
        card.Controls.Add(new Label { Text = "Find your rare", Location = new Point(24,40), AutoSize = true, ForeColor = Color.White, Font = new Font("Segoe UI",16,FontStyle.Bold) });
        card.Controls.Add(new Label { Text = "Administración de tienda y colecciones.", Location = new Point(24,72), AutoSize = true, ForeColor = Color.FromArgb(166,161,178), Font = new Font("Segoe UI",8) });
        AddField(card,"Servidor API",_url,104); AddField(card,"Correo electrónico",_email,162); AddField(card,"Contraseña",_password,220);
        var button = new Button { Text = "Iniciar sesión", Location = new Point(24,290), Size = new Size(280,40), BackColor = Color.FromArgb(160,126,255), ForeColor = Color.White, FlatStyle = FlatStyle.Flat, Font = new Font("Segoe UI",9,FontStyle.Bold) };
        button.FlatAppearance.BorderSize = 0; button.Click += async (_, _) => await LoginAsync(); card.Controls.Add(button);
        brand.Resize += (_,_) => { if(card.Parent==center)card.Location = new Point((center.ClientSize.Width-card.Width)/2,(center.ClientSize.Height-card.Height)/2); };
        layout.Controls.Add(brand,0,0); layout.Controls.Add(center,0,1); layout.Controls.Add(new Label{Text="HOLOKAI  ·  ADMIN",ForeColor=Color.FromArgb(126,120,139),Font=new Font("Segoe UI",8),Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleCenter},0,2); Controls.Add(layout);
    }

    private static void AddField(Control parent,string label,TextBox field,int y)
    {
        parent.Controls.Add(new Label{Text=label,Location=new Point(24,y),AutoSize=true,ForeColor=Color.FromArgb(190,185,201),Font=new Font("Segoe UI",8)});
        field.Location=new Point(24,y+18);field.Size=new Size(280,32);field.BackColor=Color.FromArgb(19,18,28);field.ForeColor=Color.White;field.BorderStyle=BorderStyle.FixedSingle;parent.Controls.Add(field);
    }

    private async Task LoginAsync()
    {
        try
        {
            var api = new ApiClient(_url.Text);
            await api.LoginAsync(_email.Text.Trim(), _password.Text);
            var me = await api.GetAsync("api/v1/users/me");
            if (!me.TryGetProperty("role", out var role) || role.GetString() != "ADMIN") throw new InvalidOperationException("La cuenta no tiene permisos de administrador.");
            Hide(); using var dashboard = new DashboardForm(api); dashboard.ShowDialog(); Close();
        }
        catch (Exception ex) { MessageBox.Show(this, ex.Message, "No se pudo iniciar sesión", MessageBoxButtons.OK, MessageBoxIcon.Error); }
    }
}
