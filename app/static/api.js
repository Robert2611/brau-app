// Requests to the backend.

const TIMEOUT_MS = 10 * 1000;

// An answer of the backend that says no: {code, params}, see messages.js.
export class ApiError extends Error {
  constructor(status, code, params = {}) {
    super(code);
    this.status = status;
    this.code = code;
    this.params = params;
  }

  // Trying the same request again can help: no connection (status 0) or a
  // problem of the server, not of the input.
  get temporary() {
    return this.status === 0 || this.status === 401 || this.status >= 500;
  }
}

export async function request(method, path, body) {
  let response;
  try {
    response = await fetch(path, {
      method,
      cache: "no-store",
      headers: body === undefined ? {} : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    if (response.ok) return await response.json();
  } catch {
    throw new ApiError(0, "no_connection");
  }
  const error = await response.json().catch(() => ({}));
  throw new ApiError(response.status, error.code ?? "http_error", error.params);
}
