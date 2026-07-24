// speakertest_cpp.cpp — тест динамиков (частотный диапазон) на C++ (SFML)

#include <SFML/Audio.hpp>
#include <SFML/Graphics.hpp>
#include <cmath>
#include <iostream>
#include <vector>
#include <thread>
#include <chrono>

const int SAMPLE_RATE = 44100;
const int CHUNK_SIZE = 1024;

class SineWave : public sf::SoundStream {
private:
    double frequency = 440.0;
    double volume = 0.5;
    int sampleRate = SAMPLE_RATE;

public:
    SineWave() {
        initialize(1, sampleRate);
    }

    void setFrequency(double freq) { frequency = freq; }
    void setVolume(double vol) { volume = vol; }

private:
    bool onGetData(sf::SoundStream::Chunk& data) override {
        static std::vector<sf::Int16> samples(CHUNK_SIZE);
        for (int i = 0; i < CHUNK_SIZE; ++i) {
            double t = (double)i / sampleRate;
            double val = std::sin(2 * M_PI * frequency * t) * volume * 32767;
            samples[i] = (sf::Int16)val;
        }
        data.samples = samples.data();
        data.sampleCount = CHUNK_SIZE;
        return true;
    }

    void onSeek(sf::Time timeOffset) override {}
};

int main() {
    sf::RenderWindow window(sf::VideoMode(800, 600), "🔊 SpeakerTest Pro — C++");
    window.setVerticalSyncEnabled(true);

    SineWave sineWave;
    bool playing = false;
    double frequency = 440.0;
    double volume = 0.5;

    sf::Font font;
    if (!font.loadFromFile("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf")) {
        // fallback
    }

    sf::Text info("Частота: 440 Гц\nГромкость: 50%\nНажмите 'Space' для воспроизведения", font, 20);
    info.setPosition(20, 20);
    info.setFillColor(sf::Color::White);

    sf::RectangleShape freqBar(sf::Vector2f(400, 20));
    freqBar.setPosition(20, 100);
    freqBar.setFillColor(sf::Color::Blue);

    sf::RectangleShape volBar(sf::Vector2f(400, 20));
    volBar.setPosition(20, 140);
    volBar.setFillColor(sf::Color::Green);

    bool running = true;
    while (running) {
        sf::Event event;
        while (window.pollEvent(event)) {
            if (event.type == sf::Event::Closed ||
                (event.type == sf::Event::KeyPressed && event.key.code == sf::Keyboard::Escape)) {
                running = false;
            }
            if (event.type == sf::Event::KeyPressed) {
                if (event.key.code == sf::Keyboard::Space) {
                    if (playing) {
                        sineWave.stop();
                        playing = false;
                    } else {
                        sineWave.play();
                        playing = true;
                    }
                }
                if (event.key.code == sf::Keyboard::Up) {
                    frequency += 10;
                    if (frequency > 20000) frequency = 20000;
                    sineWave.setFrequency(frequency);
                }
                if (event.key.code == sf::Keyboard::Down) {
                    frequency -= 10;
                    if (frequency < 20) frequency = 20;
                    sineWave.setFrequency(frequency);
                }
                if (event.key.code == sf::Keyboard::Right) {
                    volume += 0.05;
                    if (volume > 1.0) volume = 1.0;
                    sineWave.setVolume(volume);
                }
                if (event.key.code == sf::Keyboard::Left) {
                    volume -= 0.05;
                    if (volume < 0.0) volume = 0.0;
                    sineWave.setVolume(volume);
                }
            }
        }

        // Обновление текста
        info.setString("Частота: " + std::to_string((int)frequency) + " Гц\n"
                       "Громкость: " + std::to_string((int)(volume * 100)) + "%\n"
                       "Управление: Стрелки ↑↓ - частота, ←→ - громкость, Space - пуск/стоп");

        // Полосы
        float freqPercent = (frequency - 20) / (20000 - 20);
        freqBar.setSize(sf::Vector2f(400 * freqPercent, 20));
        float volPercent = volume;
        volBar.setSize(sf::Vector2f(400 * volPercent, 20));

        window.clear(sf::Color::Black);
        window.draw(info);
        window.draw(freqBar);
        window.draw(volBar);

        // Маленькая осциллограмма (упрощённо)
        if (playing) {
            sf::VertexArray lines(sf::LineStrip, 100);
            for (int i = 0; i < 100; ++i) {
                double t = (double)i / 100;
                double val = std::sin(2 * M_PI * frequency * t / 100) * volume * 100;
                lines[i] = sf::Vertex(sf::Vector2f(20 + i * 4, 300 - val), sf::Color::Cyan);
            }
            window.draw(lines);
        }

        window.display();
    }
    return 0;
}
