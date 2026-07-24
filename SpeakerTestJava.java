// SpeakerTestJava.java — тест динамиков (частотный диапазон) на Java (JavaSound + Swing)

import javax.swing.*;
import javax.sound.sampled.*;
import java.awt.*;
import java.awt.event.*;

public class SpeakerTestJava extends JFrame {
    private static final int SAMPLE_RATE = 44100;
    private static final int CHUNK_SIZE = 1024;
    private SourceDataLine line;
    private boolean playing = false;
    private double frequency = 440.0;
    private double volume = 0.5;

    private JLabel freqLabel, volLabel, statusLabel;
    private JSlider freqSlider, volSlider;
    private JButton playBtn, stopBtn;
    private JPanel graphPanel;

    public SpeakerTestJava() {
        setTitle("🔊 SpeakerTest Pro — Java");
        setSize(700, 500);
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        setLayout(new BorderLayout(10, 10));

        createUI();
        setupAudio();
    }

    private void createUI() {
        JPanel controlPanel = new JPanel(new GridBagLayout());
        GridBagConstraints gbc = new GridBagConstraints();
        gbc.insets = new Insets(5, 5, 5, 5);
        gbc.anchor = GridBagConstraints.WEST;

        // Частота
        gbc.gridx = 0; gbc.gridy = 0;
        controlPanel.add(new JLabel("Частота (Гц):"), gbc);
        freqSlider = new JSlider(20, 20000, 440);
        freqSlider.addChangeListener(e -> {
            frequency = freqSlider.getValue();
            freqLabel.setText(String.format("%d Hz", (int)frequency));
        });
        gbc.gridx = 1;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        controlPanel.add(freqSlider, gbc);
        freqLabel = new JLabel("440 Hz");
        gbc.gridx = 2;
        gbc.fill = GridBagConstraints.NONE;
        controlPanel.add(freqLabel, gbc);

        // Громкость
        gbc.gridx = 0; gbc.gridy = 1;
        controlPanel.add(new JLabel("Громкость:"), gbc);
        volSlider = new JSlider(0, 100, 50);
        volSlider.addChangeListener(e -> {
            volume = volSlider.getValue() / 100.0;
            volLabel.setText(volSlider.getValue() + "%");
        });
        gbc.gridx = 1;
        gbc.fill = GridBagConstraints.HORIZONTAL;
        controlPanel.add(volSlider, gbc);
        volLabel = new JLabel("50%");
        gbc.gridx = 2;
        gbc.fill = GridBagConstraints.NONE;
        controlPanel.add(volLabel, gbc);

        // Кнопки
        JPanel btnPanel = new JPanel(new FlowLayout());
        playBtn = new JButton("▶ Воспроизвести");
        playBtn.addActionListener(e -> play());
        btnPanel.add(playBtn);
        stopBtn = new JButton("⏹ Остановить");
        stopBtn.setEnabled(false);
        stopBtn.addActionListener(e -> stop());
        btnPanel.add(stopBtn);
        gbc.gridx = 0; gbc.gridy = 2;
        gbc.gridwidth = 3;
        controlPanel.add(btnPanel, gbc);

        add(controlPanel, BorderLayout.NORTH);

        // График (панель для осциллограммы)
        graphPanel = new JPanel() {
            @Override
            protected void paintComponent(Graphics g) {
                super.paintComponent(g);
                if (!playing) return;
                Graphics2D g2 = (Graphics2D) g;
                g2.setColor(Color.CYAN);
                int w = getWidth();
                int h = getHeight();
                int centerY = h / 2;
                for (int i = 0; i < w; i++) {
                    double t = (double)i / w;
                    double val = Math.sin(2 * Math.PI * frequency * t / 100) * volume * centerY * 0.9;
                    g2.drawLine(i, centerY - (int)val, i+1, centerY - (int)(Math.sin(2 * Math.PI * frequency * (t+1.0/w) / 100) * volume * centerY * 0.9));
                }
                // Центральная линия
                g2.setColor(Color.GRAY);
                g2.drawLine(0, centerY, w, centerY);
            }
        };
        graphPanel.setBackground(Color.BLACK);
        graphPanel.setPreferredSize(new Dimension(600, 200));
        add(graphPanel, BorderLayout.CENTER);

        // Статус
        statusLabel = new JLabel("Готов", SwingConstants.CENTER);
        add(statusLabel, BorderLayout.SOUTH);
    }

    private void setupAudio() {
        try {
            AudioFormat format = new AudioFormat(SAMPLE_RATE, 16, 1, true, true);
            DataLine.Info info = new DataLine.Info(SourceDataLine.class, format);
            line = (SourceDataLine) AudioSystem.getLine(info);
            line.open(format);
        } catch (Exception e) {
            JOptionPane.showMessageDialog(this, "Ошибка аудио: " + e.getMessage());
        }
    }

    private void play() {
        if (playing) return;
        playing = true;
        playBtn.setEnabled(false);
        stopBtn.setEnabled(true);
        statusLabel.setText("Воспроизведение...");
        line.start();

        new Thread(() -> {
            byte[] buffer = new byte[CHUNK_SIZE * 2];
            while (playing) {
                for (int i = 0; i < CHUNK_SIZE; i++) {
                    double t = (double)i / SAMPLE_RATE;
                    double val = Math.sin(2 * Math.PI * frequency * t) * volume * 32767;
                    short sample = (short)val;
                    buffer[i*2] = (byte)(sample & 0xff);
                    buffer[i*2+1] = (byte)((sample >> 8) & 0xff);
                }
                line.write(buffer, 0, buffer.length);
                // Обновление графика
                SwingUtilities.invokeLater(graphPanel::repaint);
                try { Thread.sleep(20); } catch (InterruptedException e) {}
            }
        }).start();
    }

    private void stop() {
        if (!playing) return;
        playing = false;
        if (line != null) {
            line.stop();
            line.flush();
        }
        playBtn.setEnabled(true);
        stopBtn.setEnabled(false);
        statusLabel.setText("Остановлено");
        graphPanel.repaint();
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new SpeakerTestJava().setVisible(true));
    }
}
