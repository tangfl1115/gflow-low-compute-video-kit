<!-- Version: 1.0 -->
<!-- Changelog: v1.0 (2026-12-03) - Initial open-source release of gflow-low-compute-video-kit for ［AI 自學筆記］. -->

# gflow-low-compute-video-kit

> **零獨立顯卡（純 CPU 本機）× 低算力 Google Flow（`gflow-cli`）AI 影片製作完整實戰工作流**  
> 本專案為 YouTube 頻道 **《［AI 自學筆記］》** 教學影片配套開源架構包，完整收錄從「360p 省 3 倍點數生成 → 自動下載落檔 → 本機純 CPU 升頻 1080p → 雙軌語音（真人先配音定拍 / 微軟女聲破音字校正）→ 雙色硬字幕合流」的全部核心腳本與標準資料夾範本。

---

## 為什麼需要這套架構？

1. **零顯卡門檻**：本地電腦不需要數萬元獨立顯卡，純 CPU 即可完成後製升頻、語音量測與雙版本 1080p 成片壓製。
2. **免費 50 點/日也能做**：無論你是付費 **Gemini Pro（Google Flow 1,000 點/月）** 或 **免費 Google 帳號（每日自動補血 50 點）**，使用 `360p` 模式（`1 點/秒` vs `720p 3 點/秒`）即可把算力放大 **3 倍**（每天 50 點＝每天可拍 **50 秒**動態素材）。
3. **穩定自動化與防爆扣**：採用開源 [gflow-cli](https://github.com/ffroliva/gflow-cli)（MIT 授權）透過 Chrome DevTools Protocol（CDP）接管本機已登入帳號，搭配 `--resolution 360p --max-credits` 防超扣鎖與雲端任務 ID 自動追蹤下載。
4. **音畫解耦零重燒**：放棄 Flow 原生語音（避免跨鏡聲線飄移、口音跑偏與唸錯字重燒點數），全面改採 **「純靜音出片 ＋ 外部獨立配音」** 雙軌方案。

---

## 標準專案五大資料夾架構

```text
你的影片專案/
├── 01_原始影片/          # gflow-cli 自動下載之 360p 原始鏡頭 (S01.mp4, S02.mp4...)
├── 02_關鍵影格/          # 原地 0 點生成之首幀關鍵影格 (KF_01.png...)
├── 03_字幕與音訊/        # 旁白 WAV、voice_manifest.json、subtitles.ass
├── 04_成片輸出/
│   ├── *_硬字幕版.mp4    # 64pt 微軟正黑體雙色高光硬字幕正式版
│   ├── *_純淨母帶.mp4    # 無字幕純淨母帶（供後續多語系剪輯）
│   └── YouTube專用外掛字幕/  # 隔離外掛 .srt，避免本機播放器雙字幕重疊
└── 05_分鏡與提示詞/      # 腳本版號控管、首幀提示詞與圖生影片提示詞
```

---

## 快速開始（4 步驟）

### Step 1：安裝相依工具
```bash
# 1. 安裝 gflow-cli（開源 Google Flow CLI / MCP 工具）
uv tool install gflow-cli

# 2. 一次性互動登入你的 Google Flow 帳號（本機儲存 Session）
gflow auth login

# 3. 安裝 Python 語音工具與確認系統已裝 FFmpeg
pip install -U "edge-tts>=7.3.1" pillow
ffmpeg -version
```

### Step 2：準備配音與量測每鏡精準秒數（二選一）
- **路線 A（真人先配音定拍）**：錄好分段旁白放入 `03_字幕與音訊/raw/`，執行：
  ```bash
  python scripts/voiceover_first_measure.py --audio-dir 03_字幕與音訊/raw --out shots_timing.json
  ```
  自動以 `ffprobe` 量測每句秒數並向上對齊 Omni 1.2 Flash 合法整數秒數（`3s～15s`）。
- **路線 B（微軟台灣國語女聲＋破音字雙軌校正）**：
  ```bash
  python scripts/tts_polyphone_synth.py --manifest templates/shots_manifest.example.json --out-dir 03_字幕與音訊
  ```
  內建台灣國語破音字與英文縮寫雙軌替換表（畫面字幕保留原字、僅送 TTS 前清洗）。

### Step 3：360p 鎖點批次生成與自動落檔
```bash
python scripts/run_gflow_360p_batch.py \
  --project "<你的 Flow 專案 UUID>" \
  --manifest templates/shots_manifest.example.json \
  --out-dir 01_原始影片
```
- 強制帶入 `--model omni-1.2-flash --resolution 360p --max-credits <N>` 防超扣硬閘門。
- 程式自動追蹤任務 ID 並將產出下載命名至 `01_原始影片/`。

### Step 4：無顯卡純 CPU 升頻 1080p ＋ 雙版本合流
```bash
python scripts/upscale_cpu_360p_to_1080p.py \
  --input-dir 01_原始影片 \
  --audio 03_字幕與音訊/full_voiceover.wav \
  --ass 03_字幕與音訊/subtitles.ass \
  --out-dir 04_成片輸出
```
採用純 CPU **Lanczos 高品質縮放 ＋ CAS（Contrast Adaptive Sharpening）自適應銳化**，0 顯卡即可穩定輸出 1080p 成片。

---

## 合規聲明與授權
- 本工具包採用 **MIT License** 開源釋出，僅為本機開發輔助工作流與 FFmpeg／TTS 後製腳本範本，**不包含任何帳號憑證、Cookie 或付費繞道機制**。
- 使用 Google Flow 與 `gflow-cli` 時，請遵守 Google 官方服務條款，並依 YouTube／各影音平台規範誠實揭露 AI 輔助生成內容。
