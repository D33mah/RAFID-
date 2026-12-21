#include <Arduino.h>
#include "esp_timer.h"
#include "driver/adc.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include <string.h>

constexpr adc1_channel_t SENSOR_A_CH = ADC1_CHANNEL_4; // GPIO 32
constexpr adc1_channel_t SENSOR_B_CH = ADC1_CHANNEL_6; // GPIO 34

constexpr uint32_t SAMPLE_PERIOD_US = 350;      // ~2.857 kHz ثابت
constexpr size_t   PRE_SAMPLES      = 24;       // عينات قبل التريغر
constexpr size_t   WINDOW_SAMPLES   = 256;      // حجم النافذة الكاملة في RAM
constexpr int      TRIGGER_THRESH   = 120;      // عتبة بدء الالتقاط
constexpr uint32_t COOLDOWN_US      = 150000;   // 150 ms لمنع إعادة التريغر على نفس الذيل

struct Sample {
  uint32_t t_us;
  uint16_t a;
  uint16_t b;
};

Sample ringBuf[PRE_SAMPLES];
size_t ringIdx = 0;

Sample captureBuf[WINDOW_SAMPLES];
Sample dumpBuf[WINDOW_SAMPLES];

volatile bool capturing = false;
volatile bool readyToDump = false;
volatile bool dumpBusy = false;
size_t capIdx = 0;
size_t dumpCount = 0;
uint32_t lastTriggerUs = 0;

SemaphoreHandle_t sampleSem = nullptr;
portMUX_TYPE stateMux = portMUX_INITIALIZER_UNLOCKED;
esp_timer_handle_t sampleTimer = nullptr;

void IRAM_ATTR onSampleTimer(void* arg) {
  (void)arg;
  BaseType_t higherPriorityTaskWoken = pdFALSE;
  if (sampleSem != nullptr) {
    xSemaphoreGiveFromISR(sampleSem, &higherPriorityTaskWoken);
    if (higherPriorityTaskWoken == pdTRUE) {
      portYIELD_FROM_ISR();
    }
  }
}

void computeAndDumpBurst(const Sample* buf, size_t count) {
  uint64_t energyA = 0;
  uint64_t energyB = 0;
  uint32_t firstA = 0, firstB = 0;
  bool gotA = false, gotB = false;
  uint32_t maxGapUs = 0;

  for (size_t i = 0; i < count; i++) {
    uint32_t a = buf[i].a;
    uint32_t b = buf[i].b;
    energyA += (uint64_t)a * a;
    energyB += (uint64_t)b * b;

    if (!gotA && a > TRIGGER_THRESH) { firstA = buf[i].t_us; gotA = true; }
    if (!gotB && b > TRIGGER_THRESH) { firstB = buf[i].t_us; gotB = true; }

    if (i > 0) {
      uint32_t gap = buf[i].t_us - buf[i - 1].t_us;
      if (gap > maxGapUs) maxGapUs = gap;
    }
  }

  double ratio = (energyB > 0) ? ((double)energyA / (double)energyB) : 0.0;
  int32_t dtFirstUs = (gotA && gotB) ? (int32_t)(firstA - firstB) : 0;

  Serial.printf("STATS,energyA=%llu,energyB=%llu,ratio=%.4f,dt_first_us=%ld,max_gap_us=%u\n",
                energyA, energyB, ratio, (long)dtFirstUs, maxGapUs);

  for (size_t i = 0; i < count; i++) {
    Serial.printf("%u,%u,%u\n", buf[i].t_us, buf[i].a, buf[i].b);
  }
  Serial.println("END_BURST");
}

void samplerTask(void* pvParameters) {
  (void)pvParameters;
  for (;;) {
    if (xSemaphoreTake(sampleSem, portMAX_DELAY) == pdTRUE) {
      uint32_t now = (uint32_t)esp_timer_get_time();

      int rawA = adc1_get_raw(SENSOR_A_CH);
      int rawB = adc1_get_raw(SENSOR_B_CH);
      uint16_t a = (rawA > 0) ? (uint16_t)rawA : 0;
      uint16_t b = (rawB > 0) ? (uint16_t)rawB : 0;

      if (!capturing) {
        ringBuf[ringIdx] = {now, a, b};
        ringIdx = (ringIdx + 1) % PRE_SAMPLES;

        bool busy = false;
        portENTER_CRITICAL(&stateMux);
        busy = readyToDump || dumpBusy;
        portEXIT_CRITICAL(&stateMux);

        if (!busy &&
            (now - lastTriggerUs > COOLDOWN_US) &&
            (a > TRIGGER_THRESH || b > TRIGGER_THRESH)) {
          lastTriggerUs = now;

          for (size_t i = 0; i < PRE_SAMPLES; i++) {
            captureBuf[i] = ringBuf[(ringIdx + i) % PRE_SAMPLES];
          }
          capIdx = PRE_SAMPLES;
          capturing = true;
        }
      } else {
        if (capIdx < WINDOW_SAMPLES) {
          captureBuf[capIdx++] = {now, a, b};
        }

        if (capIdx >= WINDOW_SAMPLES) {
          capturing = false;

          bool canCopy = false;
          portENTER_CRITICAL(&stateMux);
          canCopy = (!readyToDump && !dumpBusy);
          portEXIT_CRITICAL(&stateMux);

          if (canCopy) {
            memcpy(dumpBuf, captureBuf, sizeof(captureBuf));
            portENTER_CRITICAL(&stateMux);
            dumpCount = WINDOW_SAMPLES;
            readyToDump = true;
            portEXIT_CRITICAL(&stateMux);
          }
        }
      }
    }
  }
}

void setup() {
  Serial.begin(921600);
  delay(200);

  adc1_config_width(ADC_WIDTH_BIT_12);
  adc1_config_channel_atten(SENSOR_A_CH, ADC_ATTEN_DB_11);
  adc1_config_channel_atten(SENSOR_B_CH, ADC_ATTEN_DB_11);

  sampleSem = xSemaphoreCreateCounting(16, 0);

  xTaskCreatePinnedToCore(
      samplerTask,
      "adc_sampler_task",
      4096,
      nullptr,
      configMAX_PRIORITIES - 2,
      nullptr,
      1
  );

  esp_timer_create_args_t args = {};
  args.callback = &onSampleTimer;
  args.name = "adc_tick";
  esp_timer_create(&args, &sampleTimer);
  esp_timer_start_periodic(sampleTimer, SAMPLE_PERIOD_US);
}

void loop() {
  bool hasDump = false;
  size_t count = 0;

  portENTER_CRITICAL(&stateMux);
  if (readyToDump && !dumpBusy) {
    dumpBusy = true;
    hasDump = true;
    count = dumpCount;
  }
  portEXIT_CRITICAL(&stateMux);

  if (hasDump) {
    computeAndDumpBurst(dumpBuf, count);

    portENTER_CRITICAL(&stateMux);
    readyToDump = false;
    dumpBusy = false;
    portEXIT_CRITICAL(&stateMux);
  }

  vTaskDelay(pdMS_TO_TICKS(1));
}