// speakertest_go.go — тест динамиков (частотный диапазон) на Go (PortAudio + консоль)

package main

import (
	"fmt"
	"math"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/gordonklaus/portaudio"
)

const SAMPLE_RATE = 44100
const CHUNK_SIZE = 1024

var frequency = 440.0
var volume = 0.5
var running = false

func generateSine(freq float64, vol float64, samples int) []float32 {
	buffer := make([]float32, samples)
	for i := 0; i < samples; i++ {
		t := float64(i) / SAMPLE_RATE
		buffer[i] = float32(math.Sin(2*math.Pi*freq*t) * vol)
	}
	return buffer
}

func main() {
	err := portaudio.Initialize()
	if err != nil {
		fmt.Println("Ошибка инициализации:", err)
		return
	}
	defer portaudio.Terminate()

	stream, err := portaudio.OpenDefaultStream(0, 1, SAMPLE_RATE, CHUNK_SIZE, func(out []float32) {
		if running {
			buf := generateSine(frequency, volume, len(out))
			copy(out, buf)
		} else {
			for i := range out {
				out[i] = 0
			}
		}
	})
	if err != nil {
		fmt.Println("Ошибка открытия потока:", err)
		return
	}
	defer stream.Close()

	err = stream.Start()
	if err != nil {
		fmt.Println("Ошибка запуска:", err)
		return
	}
	defer stream.Stop()

	fmt.Println("🔊 SpeakerTest Pro — Go Edition")
	fmt.Println("Управление: + - частота, [ ] громкость, Space - пуск/стоп, q - выход")
	fmt.Println("Текущая частота: 440 Гц, Громкость: 50%")

	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, syscall.SIGINT, syscall.SIGTERM)

	// Отдельный поток для ввода
	go func() {
		var cmd string
		for {
			fmt.Scanln(&cmd)
			if cmd == "+" || cmd == "=" {
				frequency += 10
				if frequency > 20000 {
					frequency = 20000
				}
			} else if cmd == "-" {
				frequency -= 10
				if frequency < 20 {
					frequency = 20
				}
			} else if cmd == "[" {
				volume -= 0.05
				if volume < 0.0 {
					volume = 0.0
				}
			} else if cmd == "]" {
				volume += 0.05
				if volume > 1.0 {
					volume = 1.0
				}
			} else if cmd == " " || cmd == "space" {
				running = !running
				if running {
					fmt.Println("▶ Воспроизведение запущено")
				} else {
					fmt.Println("⏹ Воспроизведение остановлено")
				}
			} else if cmd == "q" {
				fmt.Println("Выход...")
				os.Exit(0)
			}
			fmt.Printf("\rЧастота: %d Гц, Громкость: %d%%   ", int(frequency), int(volume*100))
		}
	}()

	for {
		select {
		case <-sigChan:
			fmt.Println("\nВыход...")
			return
		default:
			if running {
				time.Sleep(100 * time.Millisecond)
			} else {
				time.Sleep(100 * time.Millisecond)
			}
		}
	}
}
