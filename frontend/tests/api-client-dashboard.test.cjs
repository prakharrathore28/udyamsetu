const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");

const source = fs.readFileSync(path.join(__dirname, "..", "api-client.js"), "utf8");

function createAPI(fetch, location = null) {
  const events = [];
  const context = {
    fetch,
    dispatchEvent: event => events.push(event.type),
    Event,
    Headers,
    AbortController,
    URLSearchParams,
    Response,
    setTimeout,
    clearTimeout,
  };
  if (location) context.location = location;
  context.globalThis = context;
  vm.runInNewContext(source, context);
  return { api: context.UdyamAPI, events };
}

test("a non-local site defaults to its same-origin versioned API", () => {
  const { api } = createAPI(async () => new Response("{}", { status: 200 }), {
    hostname: "udyam.example", origin: "https://udyam.example",
  });
  assert.equal(api.getConfig().baseUrl, "https://udyam.example/api/v1");
});

test("successful save and remove operations notify dashboard listeners", async () => {
  const { api, events } = createAPI(async () => new Response('{"success":true,"data":{}}', { status: 200 }));

  await api.post("businesses/saved", { business_id: "business-id" });
  await api.request("DELETE", "businesses/saved/business-id");

  assert.deepEqual(events, ["udyam:saved-businesses-changed", "udyam:saved-businesses-changed"]);
});

test("reads and failed saves do not trigger a dashboard refresh", async () => {
  let shouldFail = false;
  const { api, events } = createAPI(async () => new Response(
    shouldFail ? '{"error":{"message":"unavailable"}}' : '{"success":true,"data":{"items":[]}}',
    { status: shouldFail ? 503 : 200 },
  ));

  await api.get("businesses/saved");
  shouldFail = true;
  await assert.rejects(api.post("businesses/saved", { business_id: "business-id" }));

  assert.deepEqual(events, []);
});

test("a 401 refreshes once and retries an authenticated non-assistant request", async () => {
  const seen = [];
  const { api } = createAPI(async (_url, options) => {
    seen.push({ token: options.headers.get("Authorization"), credentials: options.credentials });
    return seen.length === 1
      ? new Response('{"error":{"message":"expired"}}', { status: 401 })
      : new Response('{"success":true,"data":{"ok":true}}', { status: 200 });
  });
  api.setAuthTokenProvider(() => "old-access-token");
  api.setRefreshHandler(async () => "rotated-access-token");
  const result = await api.get("users/me");
  assert.equal(result.data.ok, true);
  assert.deepEqual(seen.map(item => item.token), ["Bearer old-access-token", "Bearer rotated-access-token"]);
  assert.ok(seen.every(item => item.credentials === "include"));
});

test("assistant requests are never automatically replayed after an ambiguous 401", async () => {
  let calls = 0;
  let refreshes = 0;
  const { api } = createAPI(async () => { calls += 1; return new Response("{}", { status: 401 }); });
  api.setAuthTokenProvider(() => "access-token");
  api.setRefreshHandler(async () => { refreshes += 1; return "new-access-token"; });
  await assert.rejects(api.post("assistant/chat", { message: "test" }), error => error.status === 401);
  assert.equal(calls, 1);
  assert.equal(refreshes, 0);
});
