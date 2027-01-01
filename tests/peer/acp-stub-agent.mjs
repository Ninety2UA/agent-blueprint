#!/usr/bin/env node
// A scripted agent for the contract test: newline-delimited JSON-RPC (ACP) over stdio, no dependencies.
// Third-party code under the MIT license, see THIRD_PARTY_NOTICES.md; shortened.
// argv[2] is the mode:
//   end_turn    reply "stub reply" and end the turn
//   permission  ask for permission to edit a file, then reply and end the turn
//   error       answer the prompt with a JSON-RPC error
//   hang        never answer the prompt
//   models      offer stub-model-a and stub-model-b, then behave like end_turn
//   refuse      answer every session option with a JSON-RPC error
import { createInterface } from "node:readline";

const mode = process.argv[2] || "end_turn";
const sessionId = "stub-session-1";
const waiting = new Map();
let nextId = 1000;

const send = (message) => process.stdout.write(`${JSON.stringify({ jsonrpc: "2.0", ...message })}\n`);

function request(method, params) {
  const id = nextId++;
  send({ id, method, params });
  return new Promise((resolve) => waiting.set(id, resolve));
}

async function prompt(id) {
  if (mode === "error") return send({ id, error: { code: -32603, message: "stub agent failure" } });
  if (mode === "hang") return;
  if (mode === "permission") {
    await request("session/request_permission", {
      sessionId,
      toolCall: { toolCallId: "stub-tool-1", title: "Edit stub.txt", kind: "edit", status: "pending" },
      options: [
        { optionId: "allow", name: "Allow", kind: "allow_once" },
        { optionId: "reject", name: "Reject", kind: "reject_once" },
      ],
    });
  }
  const content = { type: "text", text: "stub reply" };
  send({ method: "session/update", params: { sessionId, update: { sessionUpdate: "agent_message_chunk", content } } });
  send({ id, result: { stopReason: "end_turn" } });
}

const models = {
  currentModelId: "stub-model-a",
  availableModels: ["stub-model-a", "stub-model-b"].map((modelId) => ({ modelId, name: modelId })),
};

createInterface({ input: process.stdin }).on("line", (line) => {
  if (!line.trim()) return;
  const message = JSON.parse(line);
  if (message.method === undefined) {
    waiting.get(message.id)?.(message);
    waiting.delete(message.id);
  } else if (message.method === "initialize") {
    send({ id: message.id, result: { protocolVersion: 1, agentCapabilities: { loadSession: false }, authMethods: [] } });
  } else if (message.method === "session/new") {
    send({ id: message.id, result: { sessionId, ...(mode === "models" ? { models } : {}) } });
  } else if (mode === "refuse" && message.method === "session/set_config_option") {
    send({ id: message.id, error: { code: -32602, message: "stub: no such option" } });
  } else if (message.method === "session/set_model" || message.method === "session/set_config_option") {
    send({ id: message.id, result: {} });
  } else if (message.method === "session/prompt") {
    void prompt(message.id);
  } else if (message.id !== undefined) {
    send({ id: message.id, error: { code: -32601, message: `stub: no ${message.method}` } });
  }
});
