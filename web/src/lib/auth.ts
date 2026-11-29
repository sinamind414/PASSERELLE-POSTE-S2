export function checkWriteAuthorization(request: Request): {
  ok: boolean;
  status?: number;
  message?: string;
} {
  const configuredToken = (
    process.env.ADMIN_WRITE_TOKEN ??
    process.env.RESERVES_ADMIN_TOKEN ??
    ""
  ).trim();
  const allowUnauth = process.env.ALLOW_UNAUTHENTICATED_WRITES === "true";

  if (configuredToken.length > 0) {
    const authHeader = request.headers.get("authorization") ?? "";
    const bearer = authHeader.toLowerCase().startsWith("bearer ")
      ? authHeader.slice(7).trim()
      : "";
    const customToken = (
      request.headers.get("x-admin-token") ??
      request.headers.get("x-reserves-token") ??
      ""
    ).trim();

    if (bearer === configuredToken || customToken === configuredToken) {
      return { ok: true };
    }
    return {
      ok: false,
      status: 401,
      message:
        "Jeton d'autorisation requis ou invalide pour enregistrer cette modification.",
    };
  }

  if (process.env.NODE_ENV === "production" && !allowUnauth) {
    return {
      ok: false,
      status: 403,
      message:
        "Portail en mode lecture seule (production) : définissez ADMIN_WRITE_TOKEN pour autoriser les écritures.",
    };
  }

  return { ok: true };
}
