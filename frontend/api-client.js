(function (root, factory) {
  const api = factory(root);
  root.UdyamAPI = api;
  if (typeof module === "object" && module.exports) {
    module.exports = api;
  }
})(typeof globalThis !== "undefined" ? globalThis : this, function (root) {
  "use strict";

  const initialConfig = root.UDYAM_API_CONFIG || {};
  const hostname = root.location && typeof root.location.hostname === "string"
    ? root.location.hostname.toLowerCase()
    : null;
  const isLoopback = hostname === null || hostname === "localhost" || hostname === "127.0.0.1" || hostname === "::1";
  const port = root.location && typeof root.location.port === "string" ? root.location.port : "";
  const localBackendPort = ["3001", "3002"].includes(port) ? "8001" : "8000";
  const sameOriginApi = root.location && /^https?:\/\//i.test(root.location.origin || "")
    ? `${root.location.origin}/api/v1`
    : null;
  const config = {
    baseUrl: initialConfig.baseUrl || (isLoopback && (hostname === null || ["3000", "3001", "3002"].includes(port))
      ? `http://127.0.0.1:${localBackendPort}/api/v1`
      : sameOriginApi),
    timeoutMs: Number(initialConfig.timeoutMs) || 10000,
  };
  let tokenProvider = null;
  let unauthorizedHandler = null;
  let refreshHandler = null;

  class APIError extends Error {
    constructor(message, options) {
      super(message);
      this.name = "APIError";
      this.status = options.status ?? null;
      this.code = options.code || "API_ERROR";
      this.category = options.category || "http";
      this.details = options.details ?? null;
      if (options.cause !== undefined) this.cause = options.cause;
    }
  }

  function configure(options) {
    const next = options || {};
    if (next.baseUrl !== undefined) {
      if (typeof next.baseUrl !== "string" || !/^https?:\/\//i.test(next.baseUrl)) {
        throw new TypeError("baseUrl must be an absolute HTTP or HTTPS URL");
      }
      config.baseUrl = next.baseUrl.replace(/\/+$/, "");
    }
    if (next.timeoutMs !== undefined) {
      const timeoutMs = Number(next.timeoutMs);
      if (!Number.isFinite(timeoutMs) || timeoutMs <= 0) {
        throw new TypeError("timeoutMs must be a positive number");
      }
      config.timeoutMs = timeoutMs;
    }
    return getConfig();
  }

  function getConfig() {
    return Object.freeze({ baseUrl: config.baseUrl, timeoutMs: config.timeoutMs });
  }

  function setAuthTokenProvider(provider) {
    if (provider !== null && typeof provider !== "function") {
      throw new TypeError("The token provider must be a function or null");
    }
    tokenProvider = provider;
  }

  function setUnauthorizedHandler(handler) {
    if (handler !== null && typeof handler !== "function") {
      throw new TypeError("The unauthorized handler must be a function or null");
    }
    unauthorizedHandler = handler;
  }

  function setRefreshHandler(handler) {
    if (handler !== null && typeof handler !== "function") {
      throw new TypeError("The refresh handler must be a function or null");
    }
    refreshHandler = handler;
  }

  function errorFromResponse(response, payload) {
    const backendError = payload && payload.error ? payload.error : {};
    let category = "http";
    let fallbackMessage = `The request failed with HTTP ${response.status}.`;

    if (response.status === 401) {
      category = "unauthorized";
      fallbackMessage = "Authentication is required or the token is invalid.";
    } else if (response.status === 403) {
      category = "forbidden";
      fallbackMessage = "You do not have permission to perform this action.";
    } else if (response.status === 422) {
      category = "validation";
      fallbackMessage = "The request could not be validated.";
    } else if (response.status >= 500) {
      category = "server";
      fallbackMessage = "The backend could not complete the request.";
    }

    return new APIError(
      typeof backendError.message === "string" ? backendError.message : fallbackMessage,
      {
        status: response.status,
        code: typeof backendError.code === "string" ? backendError.code : `HTTP_${response.status}`,
        category,
        details: backendError.details ?? payload?.detail ?? null,
      },
    );
  }

  async function request(method, path, options) {
    const requestOptions = options || {};
    const normalizedPath = String(path || "").replace(/^\/+/, "");
    if (!config.baseUrl) {
      throw new APIError("The backend URL is not configured for this site.", {
        code: "API_BASE_URL_NOT_CONFIGURED",
        category: "configuration",
      });
    }
    const url = `${config.baseUrl}/${normalizedPath}`;
    const headers = new Headers(requestOptions.headers || {});
    headers.set("Accept", "application/json");

    const authExcluded = /^(?:auth\/(?:login|register|refresh|logout))$/.test(normalizedPath);
    let token;
    if (Object.prototype.hasOwnProperty.call(requestOptions, "token")) {
      token = requestOptions.token;
    } else if (tokenProvider && !authExcluded) {
      token = await tokenProvider();
    }
    if (token) headers.set("Authorization", `Bearer ${token}`);

    const fetchOptions = { method, headers, credentials: "include" };
    if (requestOptions.body !== undefined) {
      headers.set("Content-Type", requestOptions.contentType || "application/json");
      fetchOptions.body = requestOptions.rawBody
        ? requestOptions.body
        : JSON.stringify(requestOptions.body);
    }

    const requestTimeoutMs = requestOptions.timeoutMs === undefined
      ? config.timeoutMs
      : Number(requestOptions.timeoutMs);
    if (!Number.isFinite(requestTimeoutMs) || requestTimeoutMs <= 0) {
      throw new TypeError("request timeoutMs must be a positive number");
    }
    const controller = new AbortController();
    let timedOut = false;
    let externallyAborted = false;
    const timeout = setTimeout(() => {
      timedOut = true;
      controller.abort();
    }, requestTimeoutMs);
    const externalSignal = requestOptions.signal;
    const abortFromCaller = () => {
      externallyAborted = true;
      controller.abort();
    };
    if (externalSignal) {
      if (externalSignal.aborted) abortFromCaller();
      else externalSignal.addEventListener("abort", abortFromCaller, { once: true });
    }
    fetchOptions.signal = controller.signal;

    try {
      const response = await root.fetch(url, fetchOptions);
      const rawBody = await response.text();
      let payload = null;
      if (rawBody) {
        try {
          payload = JSON.parse(rawBody);
        } catch (cause) {
          if (response.ok) {
            throw new APIError("The backend returned an invalid JSON response.", {
              status: response.status,
              code: "INVALID_JSON_RESPONSE",
              category: "invalid_response",
              cause,
            });
          }
        }
      }

      if (!response.ok) {
        const error = errorFromResponse(response, payload);
        const refreshable = response.status === 401 && token && refreshHandler &&
          !requestOptions.skipRefresh && normalizedPath !== "assistant/chat" && !authExcluded;
        if (refreshable) {
          try {
            const replacementToken = await refreshHandler();
            if (replacementToken) {
              return await request(method, normalizedPath, {
                ...requestOptions,
                token: replacementToken,
                skipRefresh: true,
              });
            }
          } catch (_) {
            // Preserve the original 401 and clear the local session below.
          }
        }
        if (response.status === 401 && token && unauthorizedHandler) {
          try { unauthorizedHandler(error); } catch (_) {}
        }
        throw error;
      }
      if (payload && payload.success === false) throw errorFromResponse(response, payload);
      const savedBusinessRoute = normalizedPath === "businesses/saved" || normalizedPath.startsWith("businesses/saved/");
      if (savedBusinessRoute && (method === "POST" || method === "DELETE") && typeof root.dispatchEvent === "function" && typeof root.Event === "function") {
        root.dispatchEvent(new root.Event("udyam:saved-businesses-changed"));
      }
      return payload;
    } catch (error) {
      if (error instanceof APIError) throw error;
      if (timedOut) {
        throw new APIError("The backend request timed out.", {
          code: "API_TIMEOUT",
          category: "timeout",
          cause: error,
        });
      }
      if (externallyAborted) {
        throw new APIError("The request was cancelled.", {
          code: "API_CANCELLED",
          category: "cancelled",
          cause: error,
        });
      }
      throw new APIError("The backend is unavailable or the network request failed.", {
        code: "API_NETWORK_ERROR",
        category: "network",
        cause: error,
      });
    } finally {
      clearTimeout(timeout);
      if (externalSignal) externalSignal.removeEventListener("abort", abortFromCaller);
    }
  }

  const api = {
    APIError,
    configure,
    getConfig,
    setAuthTokenProvider,
    setUnauthorizedHandler,
    setRefreshHandler,
    request,
    get(path, options) {
      return request("GET", path, options);
    },
    post(path, body, options) {
      return request("POST", path, { ...options, body });
    },
    postForm(path, fields, options) {
      const form = new URLSearchParams();
      for (const [key, value] of Object.entries(fields || {})) {
        if (value !== undefined && value !== null) form.set(key, String(value));
      }
      return request("POST", path, {
        ...options,
        body: form.toString(),
        contentType: "application/x-www-form-urlencoded",
        rawBody: true,
      });
    },
    put(path, body, options) {
      return request("PUT", path, { ...options, body });
    },
    patch(path, body, options) {
      return request("PATCH", path, { ...options, body });
    },
    delete(path, options) {
      return request("DELETE", path, options);
    },
    async checkHealth() {
      try {
        const response = await request("GET", "/health");
        if (response?.success !== true || response?.data?.status !== "ok") {
          throw new APIError("The backend returned an unexpected health response.", {
            code: "INVALID_HEALTH_RESPONSE",
            category: "invalid_response",
          });
        }
        return { reachable: true, response };
      } catch (error) {
        return {
          reachable: false,
          category: error instanceof APIError ? error.category : "network",
          error: error instanceof APIError ? error : new APIError("The backend is unavailable.", {
            code: "API_NETWORK_ERROR",
            category: "network",
            cause: error,
          }),
        };
      }
    },
  };

  return Object.freeze(api);
});
