import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";

const flow = JSON.parse(fs.readFileSync("scripts/flow_03_n8n.json", "utf8"))[0];
const bridge = fs.readFileSync("scripts/publisher_bridge_service.py", "utf8");

test("Flow 03 sends its report through the server-side bridge", () => {
  const reportNode = flow.nodes.find((node) => node.name === "Gửi Báo Cáo Về Telegram Bố");

  assert.ok(reportNode, "Flow 03 must retain its report node");
  assert.equal(reportNode.parameters.url, "http://172.17.0.1:5005/flow03-report");
  assert.doesNotMatch(reportNode.parameters.url, /bot[A-Za-z0-9:_-]{20,}/);
  assert.match(bridge, /\/flow03-report/);
  assert.match(bridge, /TELEGRAM_BOT_TOKEN/);
});
