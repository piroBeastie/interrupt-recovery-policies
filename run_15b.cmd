@echo off
REM qwen2.5:1.5b small-model baseline, full grid.
REM Detached via scheduled task so it survives Claude Code closing. Resumable: re-running
REM skips every generation already in the output file.
REM
REM Ollama is PINNED to 0.34.2 to match the qwen2.5:7b and llama3.1:8b runs. Only
REM `ollama serve` is started here, never the tray app ("ollama app") -- the tray app is
REM what auto-updates, and it silently moved to 0.34.3 once already.

cd /d D:\Coding\research
if not exist logs mkdir logs
set OLLAMA_MODELS=D:\ollama-models

echo [%date% %time%] 1.5b baseline starting >> logs\run15b.log

curl -s -o nul http://127.0.0.1:11434/api/version
if errorlevel 1 (
  echo [%date% %time%] starting ollama serve >> logs\run15b.log
  start "" /b "C:\Users\nanak\AppData\Local\Programs\Ollama\ollama.exe" serve
  curl -s --retry 30 --retry-delay 2 --retry-connrefused -o nul http://127.0.0.1:11434/api/version
)

.venv\Scripts\python.exe -m interrupt.run --model qwen2.5:1.5b-instruct-q4_K_M --out results/qwen2.5_1.5b-instruct-q4_K_M_main.jsonl >> logs\qwen15b_main.log 2>&1
set MAIN_RC=%errorlevel%
echo [%date% %time%] main grid exit=%MAIN_RC% >> logs\run15b.log
if not "%MAIN_RC%"=="0" (
  echo [%date% %time%] MAIN GRID FAILED - not starting inline, not writing .done >> logs\run15b.log
  exit /b %MAIN_RC%
)

.venv\Scripts\python.exe -m interrupt.run --model qwen2.5:1.5b-instruct-q4_K_M --policies continue-inline --out results/qwen2.5_1.5b-instruct-q4_K_M_inline.jsonl >> logs\qwen15b_inline.log 2>&1
set INLINE_RC=%errorlevel%
echo [%date% %time%] inline pass exit=%INLINE_RC% >> logs\run15b.log
if not "%INLINE_RC%"=="0" (
  echo [%date% %time%] INLINE FAILED - not writing .done >> logs\run15b.log
  exit /b %INLINE_RC%
)

REM .done is written ONLY when both stages exited 0. Writing it unconditionally is how a
REM previous attempt reported success after dying 56 seconds in -- the second time a .done
REM marker in this project claimed a run had finished when it had not.
echo [%date% %time%] 1.5b baseline finished cleanly >> logs\run15b.log
echo DONE > logs\run15b.done
