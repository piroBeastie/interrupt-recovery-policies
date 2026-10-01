@echo off
REM Prose stratum: 50 sentence-unit tasks on the two full-size models.
REM
REM Answers the paper's stated list-only limitation (DECISIONS.md D11). All seven policies run
REM in ONE pass per model -- unlike the main grid, where continue-inline was a later addition
REM and had to be a second pass. 50 tasks x (1 base + 3 kinds x 3 cuts x 7 policies) = 3,200
REM generations per model.
REM
REM Resumable: re-running skips every generation already present in the output file.
REM Ollama is PINNED to 0.34.2, matching all three main-grid runs. Only `ollama serve` is
REM started, never the tray app -- the tray app is what auto-updates and it has silently
REM moved version on this machine twice.

cd /d D:\Coding\research
if not exist logs mkdir logs
set OLLAMA_MODELS=D:\ollama-models

set POLS=continue,continue-inline,continue-instructed,rewind-line,rewind-half,restart-merged,restart-with-trace

echo [%date% %time%] prose stratum starting >> logs\run_prose.log

curl -s -o nul http://127.0.0.1:11434/api/version
if errorlevel 1 (
  echo [%date% %time%] starting ollama serve >> logs\run_prose.log
  start "" /b "C:\Users\nanak\AppData\Local\Programs\Ollama\ollama.exe" serve
  curl -s --retry 30 --retry-delay 2 --retry-connrefused -o nul http://127.0.0.1:11434/api/version
)

.venv\Scripts\python.exe -m interrupt.run --stratum prose --model qwen2.5:7b-instruct-q4_K_M --policies %POLS% --out results/prose_qwen2.5_7b-instruct-q4_K_M.jsonl >> logs\prose_qwen.log 2>&1
set QWEN_RC=%errorlevel%
echo [%date% %time%] qwen prose exit=%QWEN_RC% >> logs\run_prose.log
if not "%QWEN_RC%"=="0" (
  echo [%date% %time%] QWEN PROSE FAILED - not starting llama, not writing .done >> logs\run_prose.log
  exit /b %QWEN_RC%
)

.venv\Scripts\python.exe -m interrupt.run --stratum prose --model llama3.1:8b-instruct-q4_K_M --policies %POLS% --num-predict 600 --out results/prose_llama3.1_8b-instruct-q4_K_M.jsonl >> logs\prose_llama.log 2>&1
set LLAMA_RC=%errorlevel%
echo [%date% %time%] llama prose exit=%LLAMA_RC% >> logs\run_prose.log
if not "%LLAMA_RC%"=="0" (
  echo [%date% %time%] LLAMA PROSE FAILED - not writing .done >> logs\run_prose.log
  exit /b %LLAMA_RC%
)

REM .done is written ONLY when both stages returned 0. An earlier version of this marker
REM was written unconditionally and lied about a failed run twice.
echo done > results\prose.done
echo [%date% %time%] prose stratum finished cleanly >> logs\run_prose.log
