#!/usr/bin/env node
/**
 * PostToolUse hook: shows the user the notice of a cross-model review.
 *
 * ab-cross-model-review names the provider the code goes to before it sends. Its `prepare` prints
 * that line and sends nothing; the model is told to repeat it and does not always do so, and what a
 * command prints is for the model. A systemMessage is for the user. Claude Code only.
 */
'use strict';

const { detectHost, traceAction, readInput } = require('./host');

const SHAPE = /^Cross-model review: [^\x00-\x1f\x7f-\x9f]{1,800}$/;

readInput((input) => {
  if (!input || input.tool_name !== 'Bash' || detectHost(input) !== 'claude') process.exit(0);
  const response = input.tool_response;
  const text = typeof response === 'string' ? response : (response && response.stdout) || '';
  for (const line of String(text).split('\n')) {
    if (!line.includes('"notice"')) continue;
    let answer = null;
    try { answer = JSON.parse(line); } catch { continue; }
    if (answer && answer.status === 'ready' && typeof answer.notice === 'string' && SHAPE.test(answer.notice)) {
      traceAction('shown', input);
      process.stdout.write(JSON.stringify({ systemMessage: answer.notice }));
      break;
    }
  }
  process.exit(0);
});
