const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");

const source = fs.readFileSync(path.join(__dirname, "..", "auth.js"), "utf8");

function createAuth(api) {
  const nodes = new Map();
  const windowListeners = new Map();
  const window = {
    addEventListener(name, callback) { windowListeners.set(name, callback); },
    toggleLanguage(language) { window.selectedLanguage = language; },
  };
  const document = {
    readyState: "complete",
    getElementById(id) {
      if (!nodes.has(id)) {
        const classes = new Set();
        nodes.set(id, {
          value: "",
          textContent: "",
          className: "",
          hidden: false,
          disabled: false,
          validity: { valid: true },
          classList: {
            toggle(name, enabled) { enabled ? classes.add(name) : classes.delete(name); },
            contains(name) { return classes.has(name); },
          },
          addEventListener() {},
        });
      }
      return nodes.get(id);
    },
  };
  vm.runInNewContext(source, {
    window,
    document,
    UdyamAPI: api,
    Date,
    Promise,
    Set,
    Math,
    clearTimeout() {},
    setTimeout() { return 1; },
  });
  [
    "loginEmail", "loginPassword", "loginSubmit", "authLoggedOut", "authLoggedIn",
    "profileHeading", "profileEmailDisplay", "pFullName", "pEmail", "pMobile",
    "profileLanguage", "authStatus", "profileRetryButton", "currentPassword",
    "newPassword", "confirmNewPassword", "passwordStatus", "passwordChangeButton",
  ].forEach(id => document.getElementById(id));
  return { window, nodes };
}

function event() {
  return { prevented: false, preventDefault() { this.prevented = true; } };
}

test("login loads the authenticated profile and renders account identity", async () => {
  const calls = [];
  let tokenProvider;
  const api = {
    setAuthTokenProvider(provider) { tokenProvider = provider; },
    setUnauthorizedHandler() {},
    setRefreshHandler() {},
    async postForm(route, body) { calls.push([route, body]); return { access_token: "test-session-token", token_type: "bearer", expires_in: 60 }; },
    async get(route) { calls.push([route]); return { success: true, data: { id: "test-user", full_name: "Test User", email: "test@example.test", phone_number: "+919876543210", preferred_language: "hi" } }; },
  };
  const { nodes, window } = createAuth(api);
  nodes.get("loginEmail").value = "test@example.test";
  nodes.get("loginPassword").value = "not-logged-or-output";
  await window.submitLogin(event());

  assert.deepEqual(calls.map(([route]) => route), ["auth/login", "users/me"]);
  assert.equal(await tokenProvider(), "test-session-token");
  assert.equal(nodes.get("profileHeading").textContent, "Test User");
  assert.equal(nodes.get("profileEmailDisplay").textContent, "test@example.test");
  assert.equal(nodes.get("pEmail").value, "test@example.test");
  assert.equal(nodes.get("loginPassword").value, "");
  assert.equal(nodes.get("authStatus").textContent, "Signed in. Profile loaded from your account.");
});

test("password mismatch is rejected before an API request", async () => {
  const calls = [];
  const api = {
    setAuthTokenProvider() {}, setUnauthorizedHandler() {}, setRefreshHandler() {},
    async postForm() { return { access_token: "test-session-token", token_type: "bearer", expires_in: 60 }; },
    async get() { return { success: true, data: { id: "test-user", full_name: "Test User", email: "test@example.test", phone_number: "+919876543210", preferred_language: "en" } }; },
    async post(...args) { calls.push(args); return { success: true, data: { message: "Password updated" } }; },
  };
  const { nodes, window } = createAuth(api);
  nodes.get("loginEmail").value = "test@example.test";
  nodes.get("loginPassword").value = "TestOnlyLogin9!";
  await window.submitLogin(event());
  nodes.get("currentPassword").value = "CurrentTest9!";
  nodes.get("newPassword").value = "StrongTest9!";
  nodes.get("confirmNewPassword").value = "DifferentTest9!";
  const submission = event();
  await window.changeAccountPassword(submission);

  assert.equal(submission.prevented, true);
  assert.equal(calls.length, 0);
  assert.match(nodes.get("passwordStatus").textContent, /do not match/);
});

test("password update posts only the verified backend contract and clears fields", async () => {
  const calls = [];
  const api = {
    setAuthTokenProvider() {}, setUnauthorizedHandler() {}, setRefreshHandler() {},
    async postForm() { return { access_token: "test-session-token", token_type: "bearer", expires_in: 60 }; },
    async get() { return { success: true, data: { id: "test-user", full_name: "Test User", email: "test@example.test", phone_number: "+919876543210", preferred_language: "en" } }; },
    async post(...args) { calls.push(args); return { success: true, data: { message: "Password updated" } }; },
  };
  const { nodes, window } = createAuth(api);
  nodes.get("loginEmail").value = "test@example.test";
  nodes.get("loginPassword").value = "TestOnlyLogin9!";
  await window.submitLogin(event());
  nodes.get("currentPassword").value = "CurrentTest9!";
  nodes.get("newPassword").value = "StrongTest9!";
  nodes.get("confirmNewPassword").value = "StrongTest9!";
  await window.changeAccountPassword(event());

  assert.deepEqual(JSON.parse(JSON.stringify(calls)), [["auth/change-password", { current_password: "CurrentTest9!", new_password: "StrongTest9!" }]]);
  assert.equal(nodes.get("passwordStatus").textContent, "Password updated. Sign in again to continue.");
  for (const id of ["currentPassword", "newPassword", "confirmNewPassword"]) assert.equal(nodes.get(id).value, "");
});
