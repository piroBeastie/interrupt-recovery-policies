@echo off
REM Phase 2 - full grid, both models, back to back.
REM Launched detached so it survives Claude Code closing. Resumable: re-running this
REM script skips every generation already written to results\*.jsonl.

cd /d D:\Coding\research
if not exist logs mkdir logs
if not exist results mkdir results

REM Model store lives on D. C: had 0.7 GB free with the 9.9 GB of weights on it. Set here
REM as well as in the user environment, because a scheduled task does not reliably inherit
REM a variable created after it was registered - and without it Ollama silently rebuilds
REM the store in C:\Users\<user>\.ollama and fills the disk again.
set OLLAMA_MODELS=D:\ollama-models

REM Clear the completion marker at startup. Left stale, it claims the run finished when a
REM previous attempt was killed part-way - which it did once, and it read as a completed run
REM while llama was still at 90%.
if exist logs\phase2.done del logs\phase2.done

echo [%date% %time%] phase 2 starting >> logs\phase2.log

REM Make sure the model server is up before committing to a long run.
set OLLAMA=C:\Users\nanak\AppData\Local\Programs\Ollama\ollama.exe
curl -s -o nul http://127.0.0.1:11434/api/version
if errorlevel 1 (
  echo [%date% %time%] ollama not responding, starting it >> logs\phase2.log
  start "" /b "%OLLAMA%" serve
  curl -s --retry 30 --retry-delay 2 --retry-connrefused -o nul http://127.0.0.1:11434/api/version
)

echo [%date% %time%] === qwen2.5:7b-instruct-q4_K_M === >> logs\phase2.log
.venv\Scripts\python.exe -m interrupt.run --model qwen2.5:7b-instruct-q4_K_M >> logs\qwen7b.log 2>&1
echo [%date% %time%] qwen exit=%errorlevel% >> logs\phase2.log

REM llama3.1 runs at num_predict 600, not 300. At 300 it truncated 4.0% of responses
REM (78/1926), which would confound item_count and ends_with - those constraints can only
REM be judged on a response the model was allowed to finish. qwen stays at 300 because it
REM never reached the cap, so raising it there would change nothing. The abandoned 300-cap
REM partial is preserved as results\*_np300_ABANDONED.jsonl. See DECISIONS.md.
echo [%date% %time%] === llama3.1:8b-instruct-q4_K_M (num_predict 600) === >> logs\phase2.log
.venv\Scripts\python.exe -m interrupt.run --model llama3.1:8b-instruct-q4_K_M --num-predict 600 --out results/llama3.1_8b-instruct-q4_K_M_np600.jsonl >> logs\llama8b.log 2>&1
echo [%date% %time%] llama exit=%errorlevel% >> logs\phase2.log

echo [%date% %time%] phase 2 finished >> logs\phase2.log
echo DONE > logs\phase2.done
