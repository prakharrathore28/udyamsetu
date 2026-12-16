(function () {
  "use strict";

  const session = { accessToken: null, expiresAt: 0, expiryTimer: null, refreshTimer: null, profile: null };
  const supportedLanguages = new Set(["en", "hi", "ur", "mr"]);
  let profileLoadPromise = null;
  let refreshPromise = null;

  function element(id) { return document.getElementById(id); }

  function status(message, kind = "info") {
    const target = element("authStatus");
    if (!target) return;
    target.textContent = message;
    target.className = `mt-4 text-xs ${kind === "error" ? "text-rose-700" : kind === "success" ? "text-emerald-700" : "text-slate-600"}`;
  }

  function setBusy(id, busy) {
    const button = element(id);
    if (button) button.disabled = busy;
  }

  function visibleMessage(error, fallback) {
    if (error?.category === "validation" && Array.isArray(error.details)) {
      const messages = [...new Set(error.details.map(item => item?.msg).filter(Boolean))];
      if (messages.length) return messages.join(" ");
    }
    return error?.message || fallback;
  }

  function csrfCookie() {
    const prefix = "udyam_csrf=";
    const entry = (document.cookie || "").split(";").map(value => value.trim()).find(value => value.startsWith(prefix));
    return entry ? decodeURIComponent(entry.slice(prefix.length)) : "";
  }

  function refreshAccessToken() {
    if (refreshPromise) return refreshPromise;
    const csrf = csrfCookie();
    if (!csrf) return Promise.resolve(null);
    refreshPromise = (async () => {
      const attempt = () => UdyamAPI.post("auth/refresh", {}, {
        headers: { "X-CSRF-Token": csrfCookie() }, timeoutMs: 10000,
      });
      try {
        let token;
        try {
          token = await attempt();
        } catch (error) {
          if (error?.status !== 409) throw error;
          await new Promise(resolve => setTimeout(resolve, 150));
          token = await attempt();
        }
        if (typeof token?.access_token !== "string" || !Number.isFinite(token.expires_in) || token.expires_in !== 600) {
          throw new Error("The backend returned an invalid refreshed session.");
        }
        activateSession(token.access_token, token.expires_in);
        return token.access_token;
      } catch (error) {
        if (error?.status === 401) clearSession("Your session expired or was revoked. Please sign in again.");
        return null;
      } finally {
        refreshPromise = null;
      }
    })();
    return refreshPromise;
  }

  function getAccessToken() {
    if (session.accessToken && Date.now() < session.expiresAt - 30000) return session.accessToken;
    if (session.accessToken || csrfCookie()) return refreshAccessToken();
    return null;
  }

  function initials(profile) {
    const name = profile?.full_name || profile?.email || "";
    return name.trim().split(/\s+/).slice(0, 2).map(part => part[0]).join("").toUpperCase() || "?";
  }

  function renderSession() {
    const signedIn = Boolean(session.accessToken && Date.now() < session.expiresAt);
    const loggedOut = element("authLoggedOut");
    const loggedIn = element("authLoggedIn");
    if (loggedOut) loggedOut.classList.toggle("hidden", signedIn);
    if (loggedIn) loggedIn.classList.toggle("hidden", !signedIn);

    const profile = session.profile;
    const headerName = element("headerProfileName");
    const headerContext = element("headerProfileBlock");
    const headerInitials = element("headerProfileInitials");
    if (headerName) headerName.textContent = signedIn ? (profile?.full_name || profile?.email || "Signed in") : "Sign in";
    if (headerContext) headerContext.textContent = signedIn ? (profile?.email || "Account") : "Account";
    if (headerInitials) headerInitials.textContent = signedIn ? initials(profile) : "?";
    if (!signedIn) return;

    if (profile) {
      if (element("profileHeading")) element("profileHeading").textContent = profile.full_name;
      if (element("profileEmailDisplay")) element("profileEmailDisplay").textContent = profile.email;
      if (element("pFullName")) element("pFullName").value = profile.full_name || "";
      if (element("pEmail")) element("pEmail").value = profile.email || "";
      if (element("pMobile")) element("pMobile").value = profile.phone_number || "";
      if (element("profileLanguage")) element("profileLanguage").value = profile.preferred_language || "en";
    }
  }

  function clearSession(message) {
    session.accessToken = null;
    session.expiresAt = 0;
    session.profile = null;
    if (session.expiryTimer) clearTimeout(session.expiryTimer);
    if (session.refreshTimer) clearTimeout(session.refreshTimer);
    session.expiryTimer = null;
    session.refreshTimer = null;
    ["currentPassword", "newPassword", "confirmNewPassword"].forEach(id => {
      const input = element(id);
      if (input) input.value = "";
    });
    renderSession();
    if (typeof window.dispatchEvent === "function" && typeof Event === "function") {
      window.dispatchEvent(new Event("udyam:auth-changed"));
    }
    if (message) status(message, "error");
  }

  function activateSession(token, expiresIn) {
    session.accessToken = token;
    session.expiresAt = Date.now() + expiresIn * 1000;
    if (session.expiryTimer) clearTimeout(session.expiryTimer);
    if (session.refreshTimer) clearTimeout(session.refreshTimer);
    const maxTimeout = 2147483000;
    session.expiryTimer = setTimeout(() => clearSession("Your session expired. Please sign in again."), Math.min(expiresIn * 1000, maxTimeout));
    session.refreshTimer = setTimeout(() => {
      void refreshAccessToken().then(token => {
        if (!token && session.accessToken) clearSession("Your session expired. Please sign in again.");
      });
    }, Math.max(1000, Math.min(expiresIn * 1000 - 30000, maxTimeout)));
    if (typeof window.dispatchEvent === "function" && typeof Event === "function") {
      window.dispatchEvent(new Event("udyam:auth-changed"));
    }
  }

  function setAuthMode(mode) {
    const registering = mode === "register";
    element("authLoginForm")?.classList.toggle("hidden", registering);
    element("authRegisterForm")?.classList.toggle("hidden", !registering);
    const loginTab = element("authLoginTab");
    const registerTab = element("authRegisterTab");
    if (loginTab) loginTab.className = registering
      ? "px-3 py-2 text-xs font-semibold text-slate-500"
      : "px-3 py-2 text-xs font-bold text-[#14532D] border-b-2 border-[#228B45]";
    if (registerTab) registerTab.className = registering
      ? "px-3 py-2 text-xs font-bold text-[#14532D] border-b-2 border-[#228B45]"
      : "px-3 py-2 text-xs font-semibold text-slate-500";
    status("");
  }

  function validIndianPhone(value) {
    const compact = value.trim().replace(/[\s()-]/g, "");
    return /^(?:\+91)?[6-9]\d{9}$/.test(compact);
  }

  function validPassword(value) {
    if (value.length < 8 || value.length > 128) return false;
    const groups = [/[a-z]/.test(value), /[A-Z]/.test(value), /\d/.test(value), /[^A-Za-z0-9]/.test(value)];
    return groups.filter(Boolean).length >= 3;
  }

  async function submitRegistration(event) {
    event.preventDefault();
    const fullName = element("registerFullName").value.trim().replace(/\s+/g, " ");
    const email = element("registerEmail").value.trim();
    const phone = element("registerPhone").value.trim();
    const password = element("registerPassword").value;
    const language = element("registerLanguage").value;
    if (fullName.length < 2) return status("Enter your full name.", "error");
    if (!element("registerEmail").validity.valid) return status("Enter a valid email address.", "error");
    if (!validIndianPhone(phone)) return status("Enter a valid Indian mobile number, with or without the +91 prefix.", "error");
    if (!validPassword(password)) return status("Password must be 8–128 characters and use at least three character types.", "error");
    if (!supportedLanguages.has(language)) return status("Select a supported language.", "error");

    const payload = { full_name: fullName, email, phone_number: phone, password };
    if (language) payload.preferred_language = language;
    setBusy("registerSubmit", true);
    status("Creating your account…");
    try {
      const response = await UdyamAPI.post("auth/register", payload);
      if (response?.success !== true || !response.data?.id) throw new Error("The backend did not confirm account creation.");
      element("registerPassword").value = "";
      element("loginEmail").value = email;
      setAuthMode("login");
      status("Account created successfully. Sign in with your email and password.", "success");
    } catch (error) {
      status(visibleMessage(error, "Registration could not be completed."), "error");
    } finally {
      setBusy("registerSubmit", false);
    }
  }

  async function submitLogin(event) {
    event.preventDefault();
    const email = element("loginEmail").value.trim();
    const password = element("loginPassword").value;
    if (!element("loginEmail").validity.valid || !email) return status("Enter a valid email address.", "error");
    if (!password) return status("Enter your password.", "error");

    setBusy("loginSubmit", true);
    status("Signing in…");
    try {
      const token = await UdyamAPI.postForm("auth/login", { username: email, password });
      if (typeof token?.access_token !== "string" || token.token_type?.toLowerCase() !== "bearer" || !Number.isFinite(token.expires_in) || token.expires_in <= 0) {
        throw new Error("The backend returned an invalid sign-in response.");
      }
      element("loginPassword").value = "";
      activateSession(token.access_token, token.expires_in);
      renderSession();
      status("Signed in. Loading your account profile…");
      await loadProfile();
    } catch (error) {
      if (!session.accessToken) status(visibleMessage(error, "Sign-in could not be completed."), "error");
    } finally {
      setBusy("loginSubmit", false);
    }
  }

  async function loadProfile() {
    if (!getAccessToken()) return null;
    if (profileLoadPromise) return profileLoadPromise;
    const retry = element("profileRetryButton");
    if (retry) retry.hidden = true;
    status("Loading your account profile…");
    profileLoadPromise = (async () => {
      try {
        const response = await UdyamAPI.get("users/me");
        if (response?.success !== true || !response.data?.id) throw new Error("The backend returned an invalid profile response.");
        session.profile = response.data;
        renderSession();
        if (supportedLanguages.has(response.data.preferred_language)) {
          window.toggleLanguage?.(response.data.preferred_language);
        }
        status("Signed in. Profile loaded from your account.", "success");
        return response.data;
      } catch (error) {
        if (error?.category !== "unauthorized") {
          status(visibleMessage(error, "Your profile could not be loaded. Check your connection and retry."), "error");
          if (retry) retry.hidden = false;
        }
        throw error;
      } finally {
        profileLoadPromise = null;
      }
    })();
    return profileLoadPromise;
  }

  async function saveAccountProfile() {
    if (!getAccessToken()) return status("Sign in again to update your profile.", "error");
    const fullName = element("pFullName").value.trim().replace(/\s+/g, " ");
    const phone = element("pMobile").value.trim();
    if (fullName.length < 2) return status("Enter a full name with at least two characters.", "error");
    if (!validIndianPhone(phone)) return status("Enter a valid Indian mobile number, with or without the +91 prefix.", "error");
    setBusy("profileSaveButton", true);
    status("Saving account profile…");
    try {
      const response = await UdyamAPI.put("users/me", { full_name: fullName, phone_number: phone });
      if (response?.success !== true || !response.data?.id) throw new Error("The backend did not confirm the profile update.");
      session.profile = response.data;
      renderSession();
      status("Account profile saved.", "success");
    } catch (error) {
      if (error?.category !== "unauthorized") status(visibleMessage(error, "The profile could not be saved."), "error");
    } finally {
      setBusy("profileSaveButton", false);
    }
  }

  async function saveProfileLanguage(language) {
    if (!supportedLanguages.has(language)) return status("Select a supported language.", "error");
    window.toggleLanguage?.(language);
    if (!getAccessToken()) return status("Language changed in this browser. Sign in to save it to your account.");
    status("Saving language preference…");
    try {
      const response = await UdyamAPI.patch("users/me/language", { preferred_language: language });
      if (response?.success !== true || !response.data?.id) throw new Error("The backend did not confirm the language update.");
      session.profile = response.data;
      renderSession();
      status("Language preference saved to your account.", "success");
    } catch (error) {
      if (error?.category !== "unauthorized") {
        status(`Browser language changed, but the account preference was not saved. ${visibleMessage(error, "Retry after reconnecting.")}`, "error");
      }
    }
  }

  async function changeAccountPassword(event) {
    event.preventDefault();
    if (!getAccessToken()) return passwordStatus("Sign in again to change your password.", "error");
    const currentPassword = element("currentPassword").value;
    const newPassword = element("newPassword").value;
    const confirmation = element("confirmNewPassword").value;
    if (!currentPassword) return passwordStatus("Enter your current password.", "error");
    if (!validPassword(newPassword)) {
      return passwordStatus("New password must be 8–128 characters and use at least three character types.", "error");
    }
    if (newPassword !== confirmation) return passwordStatus("New password and confirmation do not match.", "error");

    setBusy("passwordChangeButton", true);
    passwordStatus("Updating password…");
    try {
      const response = await UdyamAPI.post("auth/change-password", {
        current_password: currentPassword,
        new_password: newPassword,
      });
      if (response?.success !== true || response.data?.message !== "Password updated") {
        throw new Error("The backend did not confirm the password update.");
      }
      clearSession("Password changed. Sign in again on this device and your other devices.");
      passwordStatus("Password updated. Sign in again to continue.", "success");
    } catch (error) {
      if (error?.category === "unauthorized") passwordStatus("Your session expired. Sign in again before changing your password.", "error");
      else passwordStatus(visibleMessage(error, "The password could not be updated."), "error");
    } finally {
      element("currentPassword").value = "";
      element("newPassword").value = "";
      element("confirmNewPassword").value = "";
      setBusy("passwordChangeButton", false);
    }
  }

  function passwordStatus(message, kind = "info") {
    const target = element("passwordStatus");
    if (!target) return;
    target.textContent = message;
    target.className = `text-xs ${kind === "error" ? "text-rose-700" : kind === "success" ? "text-emerald-700" : "text-slate-600"}`;
  }

  async function logoutAuth() {
    const csrf = csrfCookie();
    try {
      await UdyamAPI.post("auth/logout", {}, { headers: csrf ? { "X-CSRF-Token": csrf } : {} });
      clearSession("Signed out. This server session was revoked.");
      element("loginPassword").value = "";
      window.switchView?.("profile");
    } catch (error) {
      status(error?.message || "The server could not confirm sign-out. Retry while connected.", "error");
    }
  }

  function handleUnauthorized() {
    clearSession("Your session is no longer valid. Please sign in again.");
  }

  function initialize() {
    UdyamAPI.setAuthTokenProvider(getAccessToken);
    UdyamAPI.setUnauthorizedHandler(handleUnauthorized);
    UdyamAPI.setRefreshHandler(refreshAccessToken);
    const mainLanguage = element("langSelect");
    const registrationLanguage = element("registerLanguage");
    if (registrationLanguage && mainLanguage && supportedLanguages.has(mainLanguage.value)) {
      registrationLanguage.value = mainLanguage.value;
    }
    mainLanguage?.addEventListener("change", () => {
      if (session.accessToken) void saveProfileLanguage(mainLanguage.value);
    });
    renderSession();
    if (csrfCookie()) {
      status("Restoring your secure session…");
      void refreshAccessToken().then(token => token ? loadProfile().catch(() => {}) : undefined);
    }
    const existingSwitchView = window.switchView;
    if (typeof existingSwitchView === "function" && !existingSwitchView.__profileRefreshWrapped) {
      const wrappedSwitchView = function (viewName, ...args) {
        const result = existingSwitchView.call(this, viewName, ...args);
        if (viewName === "profile" && getAccessToken()) void loadProfile().catch(() => {});
        return result;
      };
      wrappedSwitchView.__profileRefreshWrapped = true;
      window.switchView = wrappedSwitchView;
    }
  }

  window.setAuthMode = setAuthMode;
  window.submitRegistration = submitRegistration;
  window.submitLogin = submitLogin;
  window.saveAccountProfile = saveAccountProfile;
  window.saveProfileLanguage = saveProfileLanguage;
  window.changeAccountPassword = changeAccountPassword;
  window.logoutAuth = logoutAuth;
  window.loadAccountProfile = loadProfile;

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize, { once: true });
  else initialize();
})();
