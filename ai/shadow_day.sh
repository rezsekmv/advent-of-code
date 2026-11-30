#!/bin/bash
# Shadow run: a Claude Code orchestrator with two subagents solves the same puzzle in parallel with the
# main pipeline, but never submits; it records its answers and times in YEAR/dayDD/shadow.jsonl.
# Started by start_day.sh when AOC_SHADOW=1.
set -uo pipefail
AI_DIR="$(cd "$(dirname "$0")" && pwd)"
[ -f "$AI_DIR/local.env" ] && . "$AI_DIR/local.env"
YEAR="${AOC_YEAR:-$(date +%Y)}"
DAY="${AOC_DAY:-$(date +%-d)}"
DIR="$AI_DIR/$(printf "%s/day%02d" "$YEAR" "$DAY")"
mkdir -p "$DIR"
PROMPT=$(sed -e "s|{YEAR}|$YEAR|g" -e "s|{DAY}|$DAY|g" -e "s|{DIR}|$DIR|g" -e "s|{AI}|$AI_DIR|g" \
  "$AI_DIR/prompts/shadow_orchestrator.md")
cd "$DIR"
echo "{\"t\": $(date +%s), \"iso\": \"$(date +%Y-%m-%dT%H:%M:%S)\", \"event\": \"start\"}" >> "$DIR/shadow.jsonl"
${AOC_RUNNER:-} claude -p "$PROMPT" --model "${AOC_SHADOW_MODEL:-sonnet}" --output-format json \
  --allowedTools "Agent,Task,Read,Write,Edit,Bash(python3:*),Bash(ls:*),Bash(head:*)" \
  < /dev/null > "$DIR/shadow_result.json" 2> "$DIR/shadow_stderr.txt"
echo "{\"t\": $(date +%s), \"iso\": \"$(date +%Y-%m-%dT%H:%M:%S)\", \"event\": \"finish\", \"rc\": $?}" >> "$DIR/shadow.jsonl"
