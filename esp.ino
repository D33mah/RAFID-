#include <Arduino.h>
#include <math.h>
#include "esp_adc/adc_continuous.h"

static constexpr adc_channel_t CH_A = ADC_CHANNEL_4; // GPIO 32 (يمين)
static constexpr adc_channel_t CH_B = ADC_CHANNEL_7; // GPIO 35 (يسار)

static constexpr uint32_t SAMPLE_RATE_HZ = 20000;
static constexpr size_t BURST_PAIRS = 512;
static constexpr size_t PRE_TRIG_PAIRS = 64;
static constexpr uint16_t TRIG_THRESH = 250;
static constexpr uint16_t DC_CAL_PAIRS = 32;
static constexpr uint32_t QUIET_HOLD_MS = 250;
static constexpr uint32_t DBG_INTERVAL_MS = 1000;

static constexpr bool ENABLE_DBG_PRINT = false;
static constexpr bool ENABLE_DUMP_PRINT = false;

enum BurstFlags : uint8_t {
  FLAG_NONE = 0,
  FLAG_DC_READY = 1 << 0,
};

struct __attribute__((packed)) BurstHeader {
  char     magic[4];     // {'P','I','P','E'}
  uint8_t  loc_cmd;      // '1', '2', '3'
  uint8_t  flags;        // BurstFlags
  uint16_t n_pairs;
  uint32_t sample_rate_hz;
  uint32_t t0_us;
  uint32_t dma_drops;
  uint16_t crc16;
};

struct __attribute__((packed)) SamplePair {
  uint16_t a;
  uint16_t b;
};

static adc_continuous_handle_t adc_handle = nullptr;
static SamplePair ring_buf[BURST_PAIRS];
static size_t ring_idx = 0;
static size_t ring_count = 0;

static char current_loc = '0';
static volatile uint32_t dma_drops = 0;
static uint16_t curA = 0;
static uint16_t curB = 0;
static bool have_a = false;
static bool have_b = false;

static float dc_est_a = 0.0f;
static float dc_est_b = 0.0f;
static float dc_sum_a = 0.0f;
static float dc_sum_b = 0.0f;
static uint16_t dc_n = 0;
static bool dc_ready = false;

static uint16_t win_max_devA = 0;
static uint16_t win_max_devB = 0;
static uint32_t dma_reads = 0;
static uint32_t last_out_len = 0;
static uint32_t last_dbg_ms = 0;
static uint32_t last_dump_ms = 0;

static uint16_t crc16_ccitt(const uint8_t* data, size_t len) {
  uint16_t crc = 0xFFFF;
  for (size_t i = 0; i < len; i++) {
    crc ^= (uint16_t)data[i] << 8;
    for (int b = 0; b < 8; b++) {
      crc = (crc & 0x8000) ? (uint16_t)((crc << 1) ^ 0x1021) : (uint16_t)(crc << 1);
    }
  }
  return crc;
}

static void reset_dc() {
  dc_ready = false;
  dc_n = 0;
  dc_sum_a = 0.0f;
  dc_sum_b = 0.0f;
  dc_est_a = 0.0f;
  dc_est_b = 0.0f;
  have_a = false;
  have_b = false;
}

static void update_dc_pair(uint16_t a, uint16_t b) {
  if (!dc_ready) {
    dc_sum_a += (float)a;
    dc_sum_b += (float)b;
    dc_n++;
    if (dc_n >= DC_CAL_PAIRS) {
      dc_est_a = dc_sum_a / (float)dc_n;
      dc_est_b = dc_sum_b / (float)dc_n;
      dc_ready = true;
    }
    return;
  }

  uint16_t devA = (uint16_t)fabsf((float)a - dc_est_a);
  uint16_t devB = (uint16_t)fabsf((float)b - dc_est_b);
  if (devA < (TRIG_THRESH / 2) && devB < (TRIG_THRESH / 2)) {
    const float alpha = 0.002f;
    dc_est_a = (1.0f - alpha) * dc_est_a + alpha * (float)a;
    dc_est_b = (1.0f - alpha) * dc_est_b + alpha * (float)b;
  }
}

static void push_ring_pair(uint16_t a, uint16_t b) {
  ring_buf[ring_idx] = {a, b};
  ring_idx = (ring_idx + 1) % BURST_PAIRS;
  if (ring_count < BURST_PAIRS) ring_count++;
}

static bool init_adc_dma() {
  adc_continuous_handle_cfg_t h_cfg = {
    .max_store_buf_size = 32768,
    .conv_frame_size = 512,
  };

  esp_err_t err = adc_continuous_new_handle(&h_cfg, &adc_handle);
  if (err != ESP_OK) {
    Serial.printf("ERR_NEW_HANDLE,%s\n", esp_err_to_name(err));
    return false;
  }

  adc_digi_pattern_config_t pat[2] = {};
  pat[0].atten = ADC_ATTEN_DB_11;
  pat[0].channel = CH_A;
  pat[0].unit = ADC_UNIT_1;
  pat[0].bit_width = ADC_BITWIDTH_12;

  pat[1].atten = ADC_ATTEN_DB_11;
  pat[1].channel = CH_B;
  pat[1].unit = ADC_UNIT_1;
  pat[1].bit_width = ADC_BITWIDTH_12;

  adc_continuous_config_t cfg = {
    .pattern_num = 2,
    .adc_pattern = pat,
    .sample_freq_hz = SAMPLE_RATE_HZ * 2,
    .conv_mode = ADC_CONV_SINGLE_UNIT_1,
    .format = ADC_DIGI_OUTPUT_FORMAT_TYPE1,
  };

  err = adc_continuous_config(adc_handle, &cfg);
  if (err != ESP_OK) {
    Serial.printf("ERR_CONFIG,%s\n", esp_err_to_name(err));
    adc_continuous_deinit(adc_handle);
    adc_handle = nullptr;
    return false;
  }

  err = adc_continuous_start(adc_handle);
  if (err != ESP_OK) {
    Serial.printf("ERR_START,%s\n", esp_err_to_name(err));
    adc_continuous_deinit(adc_handle);
    adc_handle = nullptr;
    return false;
  }

  Serial.println("DMA_READY");
  return true;
}

static void send_binary_burst(const SamplePair* pairs, uint32_t t0_us) {
  BurstHeader hdr = {
    .magic = {'P', 'I', 'P', 'E'},
    .loc_cmd = (uint8_t)current_loc,
    .flags = dc_ready ? (uint8_t)FLAG_DC_READY : (uint8_t)FLAG_NONE,
    .n_pairs = (uint16_t)BURST_PAIRS,
    .sample_rate_hz = SAMPLE_RATE_HZ,
    .t0_us = t0_us,
    .dma_drops = dma_drops,
    .crc16 = 0,
  };

  const uint8_t* payload = reinterpret_cast<const uint8_t*>(pairs);
  const size_t payload_len = BURST_PAIRS * sizeof(SamplePair);
  hdr.crc16 = crc16_ccitt(payload, payload_len);

  Serial.write(reinterpret_cast<const uint8_t*>(&hdr), sizeof(hdr));
  Serial.write(payload, payload_len);
  Serial.flush();
}

static void process_dma_chunk(
    const uint8_t* dma_out,
    uint32_t out_len,
    bool update_dc,
    SamplePair* out_pairs,
    size_t* out_idx,
    size_t max_pairs,
    bool* triggered,
    uint32_t* trig_t0_us
) {
  for (uint32_t i = 0; i + sizeof(adc_digi_output_data_t) <= out_len;
       i += sizeof(adc_digi_output_data_t)) {
    auto* p = reinterpret_cast<const adc_digi_output_data_t*>(&dma_out[i]);
    uint16_t ch = p->type1.channel;
    uint16_t val = p->type1.data;

    if (ch == CH_A) {
      curA = val;
      have_a = true;
    } else if (ch == CH_B) {
      curB = val;
      have_b = true;
    } else {
      continue;
    }

    if (have_a && have_b) {
      SamplePair pair{curA, curB};
      push_ring_pair(curA, curB);
      if (update_dc) {
        update_dc_pair(curA, curB);
      }

      if (out_pairs != nullptr && out_idx != nullptr && *out_idx < max_pairs) {
        out_pairs[(*out_idx)++] = pair;
      }

      if (dc_ready && triggered != nullptr && !(*triggered)) {
        uint16_t devA = (uint16_t)fabsf((float)curA - dc_est_a);
        uint16_t devB = (uint16_t)fabsf((float)curB - dc_est_b);
        if (devA > win_max_devA) win_max_devA = devA;
        if (devB > win_max_devB) win_max_devB = devB;
        if (devA >= TRIG_THRESH || devB >= TRIG_THRESH) {
          *triggered = true;
          if (trig_t0_us != nullptr) *trig_t0_us = micros();
        }
      }

      // استهلاك الزوج بعد تسجيله للحفاظ على محاذاة القناتين
      have_a = false;
      have_b = false;
    }
  }
}

static void capture_and_send_burst(uint32_t trig_t0_us) {
  static SamplePair burst_out[BURST_PAIRS];
  size_t pre_avail = (ring_count < PRE_TRIG_PAIRS) ? ring_count : PRE_TRIG_PAIRS;
  size_t idx = 0;

  for (size_t i = 0; i < pre_avail; i++) {
    size_t pos = (ring_idx + BURST_PAIRS - pre_avail + i) % BURST_PAIRS;
    burst_out[idx++] = ring_buf[pos];
  }

  uint8_t dma_out[1024];
  uint32_t out_len = 0;
  uint32_t start_wait = millis();

  while (idx < BURST_PAIRS && (millis() - start_wait) < 1000) {
    esp_err_t err = adc_continuous_read(adc_handle, dma_out, sizeof(dma_out), &out_len, 20);
    if (err == ESP_ERR_TIMEOUT) continue;
    if (err != ESP_OK) {
      dma_drops++;
      continue;
    }
    dma_reads++;
    last_out_len = out_len;

    process_dma_chunk(dma_out, out_len, false, burst_out, &idx, BURST_PAIRS, nullptr, nullptr);
  }

  while (idx < BURST_PAIRS) {
    burst_out[idx++] = {curA, curB};
  }

  send_binary_burst(burst_out, trig_t0_us);

  uint32_t hold_end = millis() + QUIET_HOLD_MS;
  while (millis() < hold_end) {
    uint32_t h_len = 0;
    if (adc_continuous_read(adc_handle, dma_out, sizeof(dma_out), &h_len, 10) == ESP_OK && h_len > 0) {
      dma_reads++;
      last_out_len = h_len;
      process_dma_chunk(dma_out, h_len, true, nullptr, nullptr, 0, nullptr, nullptr);
    }
  }
}

void setup() {
  Serial.setTxBufferSize(32768);
  Serial.begin(921600);
  delay(300);
  Serial.println("BOOT");
  reset_dc();

  if (!init_adc_dma()) {
    Serial.println("DMA_INIT_FAILED");
    while (true) delay(1000);
  }
}

void loop() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '1' || c == '2' || c == '3') {
      current_loc = c;
      Serial.printf("LOC_SET,%c\n", current_loc);
    } else if (c == 'z' || c == 'Z') {
      reset_dc();
      Serial.printf("DC_RESET,target=%u\n", DC_CAL_PAIRS);
    }
  }

  static bool logged_dma_err = false;
  uint8_t dma_out[1024];
  uint32_t out_len = 0;
  esp_err_t err = adc_continuous_read(adc_handle, dma_out, sizeof(dma_out), &out_len, 20);

  if (err == ESP_ERR_TIMEOUT) {
    // لا يوجد إطار جاهز بعد
  } else if (err != ESP_OK) {
    dma_drops++;
    if (!logged_dma_err) {
      logged_dma_err = true;
      Serial.printf("ERR_DMA_READ,%s\n", esp_err_to_name(err));
    }
  } else if (out_len > 0) {
    dma_reads++;
    last_out_len = out_len;

    if (ENABLE_DUMP_PRINT && out_len >= 16 && (millis() - last_dump_ms >= 1000)) {
      last_dump_ms = millis();
      auto* r = reinterpret_cast<const uint32_t*>(dma_out);
      Serial.printf("DUMP,w0=0x%08lX,w1=0x%08lX,w2=0x%08lX,w3=0x%08lX\n",
                    (unsigned long)r[0], (unsigned long)r[1],
                    (unsigned long)r[2], (unsigned long)r[3]);
    }

    bool triggered = false;
    uint32_t trig_t0_us = micros();
    process_dma_chunk(dma_out, out_len, true, nullptr, nullptr, 0, &triggered, &trig_t0_us);

    if (triggered && dc_ready) {
      capture_and_send_burst(trig_t0_us);
    }
  }

  if (ENABLE_DBG_PRINT && (millis() - last_dbg_ms >= DBG_INTERVAL_MS)) {
    last_dbg_ms = millis();
    Serial.printf("DBG,ready=%u,n=%u,reads=%lu,drops=%lu,out=%lu,maxDevA=%u,maxDevB=%u,dcA=%.1f,dcB=%.1f\n",
                  dc_ready ? 1u : 0u, dc_n,
                  (unsigned long)dma_reads, (unsigned long)dma_drops,
                  (unsigned long)last_out_len, win_max_devA, win_max_devB,
                  dc_est_a, dc_est_b);
    win_max_devA = 0;
    win_max_devB = 0;
  }
}
