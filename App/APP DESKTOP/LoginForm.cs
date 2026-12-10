namespace Holokai.Admin;

internal sealed class LoginForm : Form
{
    private readonly TextBox _url = new() { Text = Environment.GetEnvironmentVariable("HOLOKAI_API_URL") ?? "http://localhost:8000", Width = 320 };
    private readonly TextBox _email = new() { Width = 320, PlaceholderText = "Correo del administrador" };
    private readonly TextBox _password = new() { Width = 320, UseSystemPasswordChar = true, PlaceholderText = "Contraseña" };

    public LoginForm()
    {
        Text = "HOLOKAI · Administración"; BackColor = Color.FromArgb(18, 19, 27); ForeColor = Color.White;
        Width = 430; Height = 350; StartPosition = FormStartPosition.CenterScreen;
        var panel = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown, Padding = new Padding(36), WrapContents = false };
        panel.Controls.Add(new Label { Text = "HOLOKAI", Font = new Font("Segoe UI", 24, FontStyle.Bold), ForeColor = Color.MediumPurple, AutoSize = true });
        panel.Controls.Add(_url); panel.Controls.Add(_email); panel.Controls.Add(_password);
        var button = new Button { Text = "Iniciar sesión", Width = 320, Height = 38, BackColor = Color.MediumPurple, ForeColor = Color.White, FlatStyle = FlatStyle.Flat };
        button.Click += async (_, _) => await LoginAsync(); panel.Controls.Add(button); Controls.Add(panel);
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
