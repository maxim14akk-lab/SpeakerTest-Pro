// speakertest_rs.rs — тест динамиков (частотный диапазон) на Rust (cpal + rodio)

use cpal::traits::{DeviceTrait, HostTrait, StreamTrait};
use cpal::StreamConfig;
use std::sync::{Arc, Mutex};
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::Duration;
use std::f32::consts::PI;
use std::io::{self, Write};

struct AudioState {
    frequency: f32,
    volume: f32,
    running: bool,
}

fn generate_sine(freq: f32, vol: f32, sample_rate: f32, samples: usize) -> Vec<f32> {
    let mut buffer = vec![0.0; samples];
    for i in 0..samples {
        let t = i as f32 / sample_rate;
        buffer[i] = (2.0 * PI * freq * t).sin() * vol;
    }
    buffer
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let host = cpal::default_host();
    let device = host.default_output_device().expect("Не найдено устройство вывода");
    let config = device.default_output_config().unwrap();
    let sample_rate = config.sample_rate().0 as f32;

    let state = Arc::new(Mutex::new(AudioState {
        frequency: 440.0,
        volume: 0.5,
        running: false,
    }));

    let state_clone = state.clone();
    let stream = device.build_output_stream(
        &config.into(),
        move |data: &mut [f32], _: &cpal::OutputCallbackInfo| {
            let state = state_clone.lock().unwrap();
            if state.running {
                let buf = generate_sine(state.frequency, state.volume, sample_rate, data.len());
                data.copy_from_slice(&buf);
            } else {
                for sample in data.iter_mut() {
                    *sample = 0.0;
                }
            }
        },
        move |err| {
            eprintln!("Ошибка аудио: {}", err);
        },
    )?;
    stream.play()?;

    println!("🔊 SpeakerTest Pro — Rust Edition");
    println!("Управление: + - частота, [ ] громкость, Space - пуск/стоп, q - выход");
    println!("Текущая частота: 440 Гц, Громкость: 50%");

    let running = Arc::new(AtomicBool::new(true));
    let running_clone = running.clone();

    // Поток для ввода
    std::thread::spawn(move || {
        let mut input = String::new();
        while running_clone.load(Ordering::SeqCst) {
            io::stdout().flush().unwrap();
            input.clear();
            if io::stdin().read_line(&mut input).is_err() { break; }
            let cmd = input.trim();
            let mut state = state.lock().unwrap();
            match cmd {
                "+" | "=" => {
                    state.frequency += 10.0;
                    if state.frequency > 20000.0 { state.frequency = 20000.0; }
                }
                "-" => {
                    state.frequency -= 10.0;
                    if state.frequency < 20.0 { state.frequency = 20.0; }
                }
                "[" => {
                    state.volume -= 0.05;
                    if state.volume < 0.0 { state.volume = 0.0; }
                }
                "]" => {
                    state.volume += 0.05;
                    if state.volume > 1.0 { state.volume = 1.0; }
                }
                " " | "space" => {
                    state.running = !state.running;
                    let status = if state.running { "▶ Запущено" } else { "⏹ Остановлено" };
                    println!("{}", status);
                }
                "q" => {
                    running_clone.store(false, Ordering::SeqCst);
                    println!("Выход...");
                }
                _ => {}
            }
            print!("\rЧастота: {:.0} Гц, Громкость: {:.0}%   ", state.frequency, state.volume * 100.0);
        }
    });

    while running.load(Ordering::SeqCst) {
        std::thread::sleep(Duration::from_millis(100));
    }
    Ok(())
}
