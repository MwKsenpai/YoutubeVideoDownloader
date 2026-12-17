using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

class Launcher {
    [STAThread]
    static void Main() {
        try {
            var start = new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, "cmd.exe"),
                                             @"/d /c doc\bootstrap.cmd");
            start.WorkingDirectory = AppDomain.CurrentDomain.BaseDirectory;
            start.UseShellExecute = false;
            start.CreateNoWindow = true;
            using (var child = Process.Start(start)) {
                child.WaitForExit();
                if (child.ExitCode != 0)
                    throw new Exception("Az indítás sikertelen. Ellenőrizd a Python és a Tcl/Tk telepítését, valamint a program fájljait.");
            }
        } catch (Exception ex) {
            MessageBox.Show(ex.Message, "YTCD", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }
}
