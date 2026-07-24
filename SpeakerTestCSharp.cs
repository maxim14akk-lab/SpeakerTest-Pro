// SpeakerTestCSharp.cs — тест динамиков (частотный диапазон) на C# (NAudio + WinForms)

using System;
using System.Drawing;
using System.Windows.Forms;
using NAudio.Wave;
using NAudio.Wave.SampleProviders;

class SpeakerTestForm : Form
{
    private WaveOutEvent waveOut;
    private SignalGenerator signalGen;
    private VolumeSampleProvider volumeProvider;
    private bool playing = false;
    private double frequency = 440.0;
    private float volume = 0.5f;

    private Label freqLabel, volLabel, statusLabel;
    private TrackBar freqTrack, volTrack;
    private Button playBtn, stopBtn;
    private Panel graphPanel;

    public SpeakerTestForm()
    {
        Text = "🔊 SpeakerTest Pro — C#";
        Size = new Size(700, 500);
        StartPosition = FormStartPosition.CenterScreen;
        CreateUI();
    }

    private void CreateUI()
    {
        // Верхняя панель
        var topPanel = new FlowLayoutPanel { Dock = DockStyle.Top, Height = 100, FlowDirection = FlowDirection.TopDown };

        var freqPanel = new FlowLayoutPanel { AutoSize = true };
        freqPanel.Controls.Add(new Label { Text = "Частота (Гц):", AutoSize = true });
        freqTrack = new TrackBar { Minimum = 20, Maximum = 20000, Value = 440, Width = 300, TickFrequency = 100 };
        freqTrack.ValueChanged += (s, e) => {
            frequency = freqTrack.Value;
            freqLabel.Text = frequency + " Гц";
            if (playing) UpdateSignal();
        };
        freqPanel.Controls.Add(freqTrack);
        freqLabel = new Label { Text = "440 Гц", AutoSize = true };
        freqPanel.Controls.Add(freqLabel);
        topPanel.Controls.Add(freqPanel);

        var volPanel = new FlowLayoutPanel { AutoSize = true };
        volPanel.Controls.Add(new Label { Text = "Громкость:", AutoSize = true });
        volTrack = new TrackBar { Minimum = 0, Maximum = 100, Value = 50, Width = 300 };
        volTrack.ValueChanged += (s, e) => {
            volume = volTrack.Value / 100.0f;
            volLabel.Text = volTrack.Value + "%";
            if (playing && volumeProvider != null) volumeProvider.Volume = volume;
        };
        volPanel.Controls.Add(volTrack);
        volLabel = new Label { Text = "50%", AutoSize = true };
        volPanel.Controls.Add(volLabel);
        topPanel.Controls.Add(volPanel);

        var btnPanel = new FlowLayoutPanel { AutoSize = true };
        playBtn = new Button { Text = "▶ Воспроизвести" };
        playBtn.Click += (s, e) => Play();
        btnPanel.Controls.Add(playBtn);
        stopBtn = new Button { Text = "⏹ Остановить", Enabled = false };
        stopBtn.Click += (s, e) => Stop();
        btnPanel.Controls.Add(stopBtn);
        topPanel.Controls.Add(btnPanel);

        Controls.Add(topPanel);

        // График
        graphPanel = new Panel { Dock = DockStyle.Fill, BackColor = Color.Black };
        graphPanel.Paint += GraphPanel_Paint;
        Controls.Add(graphPanel);

        // Статус
        statusLabel = new Label { Text = "Готов", Dock = DockStyle.Bottom, TextAlign = ContentAlignment.MiddleCenter };
        Controls.Add(statusLabel);

        // Инициализация звука
        waveOut = new WaveOutEvent();
        signalGen = new SignalGenerator();
        signalGen.Frequency = (int)frequency;
        signalGen.Type = SignalGeneratorType.Sin;
        volumeProvider = new VolumeSampleProvider(signalGen) { Volume = volume };
        waveOut.Init(volumeProvider);
    }

    private void UpdateSignal()
    {
        if (signalGen != null)
            signalGen.Frequency = (int)frequency;
        graphPanel.Invalidate();
    }

    private void Play()
    {
        if (playing) return;
        playing = true;
        playBtn.Enabled = false;
        stopBtn.Enabled = true;
        statusLabel.Text = "Воспроизведение...";
        waveOut.Play();
        // Таймер для обновления графика
        Timer timer = new Timer { Interval = 50 };
        timer.Tick += (s, e) => graphPanel.Invalidate();
        timer.Start();
        graphPanel.Tag = timer;
    }

    private void Stop()
    {
        if (!playing) return;
        playing = false;
        waveOut.Stop();
        (graphPanel.Tag as Timer)?.Stop();
        playBtn.Enabled = true;
        stopBtn.Enabled = false;
        statusLabel.Text = "Остановлено";
        graphPanel.Invalidate();
    }

    private void GraphPanel_Paint(object sender, PaintEventArgs e)
    {
        if (!playing) return;
        var g = e.Graphics;
        int w = graphPanel.Width;
        int h = graphPanel.Height;
        int centerY = h / 2;
        g.Clear(Color.Black);
        using (Pen pen = new Pen(Color.Cyan, 1))
        {
            for (int i = 0; i < w; i++)
            {
                double t = (double)i / w;
                double val = Math.Sin(2 * Math.PI * frequency * t / 100) * volume * centerY * 0.9;
                int x1 = i;
                int y1 = centerY - (int)val;
                int x2 = i + 1;
                double t2 = (i + 1.0) / w;
                double val2 = Math.Sin(2 * Math.PI * frequency * t2 / 100) * volume * centerY * 0.9;
                int y2 = centerY - (int)val2;
                g.DrawLine(pen, x1, y1, x2, y2);
            }
        }
        using (Pen pen = new Pen(Color.Gray, 1))
            g.DrawLine(pen, 0, centerY, w, centerY);
    }

    protected override void OnFormClosing(FormClosingEventArgs e)
    {
        waveOut?.Dispose();
        base.OnFormClosing(e);
    }

    [STAThread]
    public static void Main()
    {
        Application.EnableVisualStyles();
        Application.Run(new SpeakerTestForm());
    }
}
